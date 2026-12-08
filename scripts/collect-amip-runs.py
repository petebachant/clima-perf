"""Collect every flagship AMIP benchmark run into one table.

Reads the runs Calkit made itself (``runs/amip/<date>/output.log``) and the
nightly Buildkite jobs fetch-buildkite mirrored (``buildkite/*.json``), and
writes one row per run to ``results/amip.csv``: when it ran, its SYPD and
speedup over the first standard-length run, whether it's plotted in
figures/amip-speedup.json and why not if it isn't, links to its Buildkite
build and to the stored log on calkit.io, the revision of each tracked CliMA
package it ran against, and GitHub compare links for the packages that
changed since the previous plotted run.
"""

from __future__ import annotations

import glob
import json
import math
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path.cwd()

with open(ROOT / "calkit.yaml") as f:
    _ck = yaml.safe_load(f)
CALKIT_FILES_URL = f"https://calkit.io/{_ck['owner']}/{_ck['name']}/files?path="

REPOS = {
    "ClimaAtmos": ROOT / "repos/ClimaAtmos.jl",
    "ClimaCore": ROOT / "repos/ClimaCore.jl",
    "ClimaCoupler": ROOT / "repos/ClimaCoupler.jl",
    "CloudMicrophysics": ROOT / "repos/CloudMicrophysics.jl",
    "ClimaTimesteppers": ROOT / "repos/ClimaTimesteppers.jl",
    "RRTMGP": ROOT / "repos/RRTMGP.jl",
    "Thermodynamics": ROOT / "repos/Thermodynamics.jl",
}

GITHUB_REPOS = {
    "ClimaAtmos": "CliMA/ClimaAtmos.jl",
    "ClimaCore": "CliMA/ClimaCore.jl",
    "ClimaCoupler": "CliMA/ClimaCoupler.jl",
    "CloudMicrophysics": "CliMA/CloudMicrophysics.jl",
    "ClimaTimesteppers": "CliMA/ClimaTimeSteppers.jl",
    "RRTMGP": "CliMA/RRTMGP.jl",
    "Thermodynamics": "CliMA/Thermodynamics.jl",
}

# Packages the coupler pipeline only started installing from main
# partway through the tracked period. Before these dates their commits
# could not affect the benchmark, so we resolve no rev (and therefore
# show no diff link) for earlier runs.
REPO_TRACKING_START = {
    "CloudMicrophysics": datetime(2026, 8, 12, tzinfo=timezone.utc),
}

# The nightly benchmark runs a fixed 40 steps (t_end = 1200 s at dt = 30 s).
# Release builds of the same pipeline run against main but override t_end
# through an environment variable (e.g. to 2 hours, 240 steps), and their
# SYPD isn't comparable: the run's throughput drops sharply partway through
# and never recovers. Only runs of the standard length get a speedup.
STANDARD_T_END = "1200secs"

ANSI = re.compile(r"\x1b\[[0-9;]*m|\x1b[_\]][^\x07]*\x07")

# Every Buildkite log prints its job's URL, which carries the build number,
# so jobs stored before fetch-buildkite kept the number can still link back.
BUILD_URL = re.compile(
    r"https://buildkite\.com/clima/[\w-]+/builds/(\d+)#([0-9a-f-]+)"
)


def fetch_repo_history(repo_path: Path) -> None:
    try:
        is_shallow = (
            subprocess.check_output(
                [
                    "git",
                    "-C",
                    str(repo_path),
                    "rev-parse",
                    "--is-shallow-repository",
                ],
                text=True,
            ).strip()
            == "true"
        )
        if is_shallow:
            subprocess.run(
                ["git", "-C", str(repo_path), "fetch", "--unshallow", "origin"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        subprocess.run(
            ["git", "-C", str(repo_path), "fetch", "origin", "--prune"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        # Continue with local history if fetch is unavailable/fails
        pass


def parse_iso_datetime(s: str) -> datetime:
    # Handle both YYYY-MM-DDTHH:MM:SS and ...Z forms consistently in UTC
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def parse_sypd(lines: list[str]) -> float | None:
    """Return the simulated years per day (SYPD) achieved by an AMIP run.

    Every ClimaCoupler AMIP run prints a final ``[ Info: SYPD: <value>`` line
    once the fixed-length (40-step) benchmark finishes. That final figure is
    the achieved throughput we track, so we read the *last* such line in the
    log.

    Buildkite logs wrap output in ANSI color codes and terminal escape
    sequences -- sometimes splitting a token, e.g. ``Info: <esc>SYPD:`` -- so
    strip those before matching. This also makes the parser robust to the
    progress-format change on 2026-07-22: older logs reported
    ``estimated_sypd = "..."`` under an ``n_steps_completed = 40`` block,
    while newer logs print ``step = 40 (100.0%)`` with a per-step ``sypd``
    estimate. Both formats still emit the same final ``SYPD:`` line, so
    keying off it keeps the metric consistent across the change.
    """
    sypd = None
    for line in lines:
        match = re.search(r"\bSYPD:\s*([0-9][0-9.eE+-]*)", ANSI.sub("", line))
        if match:
            try:
                value = float(match.group(1))
            except ValueError:
                continue
            if math.isfinite(value):
                sypd = value  # keep the last finite SYPD print in the log
    return sypd


def parse_t_end(lines: list[str]) -> str | None:
    """Return the run length the AMIP run was configured with.

    Read from the ``"t_end" => "<value>"`` entry of the config dict the run
    prints at startup, which reflects any override. Returns the last value
    found, or None if the log never printed its config (e.g. the job failed
    before the simulation was set up).
    """
    t_end = None
    for line in lines:
        match = re.search(r'"t_end" => "([^"]*)"', ANSI.sub("", line))
        if match:
            t_end = match.group(1)
    return t_end


rev_cache: dict[tuple[str, str], str | None] = {}


def git_rev_at_time(repo_path: Path, dt: datetime) -> str | None:
    """Return the commit main pointed to at ``dt``.

    Follow only main's first parents, so a commit made on a branch before
    ``dt`` but merged after it isn't mistaken for what the run used: the
    merge commit's date is when its changes reached main.
    """
    key = (str(repo_path), dt.isoformat())
    if key in rev_cache:
        return rev_cache[key]
    rev = ""
    for ref in ["origin/main", "main"]:
        try:
            rev = subprocess.check_output(
                [
                    "git",
                    "-C",
                    str(repo_path),
                    "rev-list",
                    "-1",
                    "--first-parent",
                    f"--before={dt.isoformat()}",
                    ref,
                ],
                text=True,
            ).strip()
            if rev:
                break
        except subprocess.CalledProcessError:
            rev = ""
    rev_cache[key] = rev or None
    return rev_cache[key]


def repo_revs_for_time(
    dt: datetime, climacoupler_override: str | None = None
) -> dict[str, str | None]:
    revs: dict[str, str | None] = {}
    for repo_name, repo_path in REPOS.items():
        start = REPO_TRACKING_START.get(repo_name)
        if start is not None and dt < start:
            revs[repo_name] = None
            continue
        revs[repo_name] = git_rev_at_time(repo_path, dt)
    if climacoupler_override:
        revs["ClimaCoupler"] = climacoupler_override
    return revs


def calkit_run_rows() -> list[dict]:
    rows = []
    for log in sorted(glob.glob(str(ROOT / "runs/amip/*/output.log"))):
        log_path = Path(log).relative_to(ROOT).as_posix()
        run_date = parse_iso_datetime(Path(log).parent.name)
        with open(log) as f:
            lines = f.readlines()
        row = {
            "date": run_date,
            "run_from": "calkit",
            "sypd": parse_sypd(lines),
            "t_end": parse_t_end(lines),
            "job_state": None,
            "buildkite_build": None,
            "buildkite_url": None,
            "buildkite_job_id": None,
            "buildkite_commit": None,
            "log_path": log_path,
            "has_log": bool(lines),
        }
        row.update(
            {f"{k}_rev": v for k, v in repo_revs_for_time(run_date).items()}
        )
        rows.append(row)
    return rows


def buildkite_rows() -> list[dict]:
    # A job can be stored more than once if its build was retried and the
    # file was named by the build's finish time, so keep only the copy from
    # the latest build finish.
    jobs = {}
    for job_fpath in glob.glob(str(ROOT / "buildkite/*.json")):
        with open(job_fpath) as f:
            job = json.load(f)
        prev = jobs.get(job["id"])
        if prev is None or (job.get("build_finished_at") or "") > (
            prev[1].get("build_finished_at") or ""
        ):
            jobs[job["id"]] = (job_fpath, job)
    rows = []
    for job_fpath, job in sorted(jobs.values()):
        run_date = parse_iso_datetime(job["created_at"])
        log_txt = job.get("raw_log_txt") or ""
        log_lines = log_txt.split("\n")
        commit = job.get("commit")
        if not isinstance(commit, str) or not commit:
            commit = None
        build_number = job.get("build_number")
        job_url = job.get("web_url")
        if build_number is None or not job_url:
            match = BUILD_URL.search(log_txt)
            if match:
                build_number = build_number or int(match.group(1))
                job_url = job_url or match.group(0)
        row = {
            "date": run_date,
            "run_from": "buildkite",
            "sypd": parse_sypd(log_lines),
            "t_end": parse_t_end(log_lines),
            "job_state": job.get("state"),
            "buildkite_build": build_number,
            "buildkite_url": job_url,
            "buildkite_job_id": job.get("id"),
            "buildkite_commit": commit,
            "log_path": Path(job_fpath).relative_to(ROOT).as_posix(),
            "has_log": bool(log_txt),
        }
        row.update(
            {
                f"{k}_rev": v
                for k, v in repo_revs_for_time(
                    run_date, climacoupler_override=commit
                ).items()
            }
        )
        rows.append(row)
    return rows


def exclusion_reason(row: pd.Series) -> str | None:
    if pd.notna(row["speedup"]):
        return None
    if not row["has_log"]:
        return "no log stored"
    if pd.isna(row["sypd"]):
        state = row["job_state"]
        if isinstance(state, str) and state != "passed":
            return f"no SYPD printed (job {state})"
        return "no SYPD printed"
    return f"non-standard t_end ({row['t_end']})"


def main() -> None:
    for repo_path in REPOS.values():
        fetch_repo_history(repo_path)

    df = pd.DataFrame(calkit_run_rows() + buildkite_rows())
    df = df.sort_values("date", kind="stable").reset_index(drop=True)

    # Normalize SYPD by the first one from a standard-length run. Runs of any
    # other length keep their raw SYPD but get no speedup, so they drop out
    # of the plot and summaries.
    standard = df["t_end"] == STANDARD_T_END
    baseline = df.loc[standard, "sypd"].dropna()
    df["speedup"] = None
    if len(baseline):
        df.loc[standard, "speedup"] = (
            df.loc[standard, "sypd"] / baseline.iloc[0]
        )
    df["speedup"] = df["speedup"].astype(float)
    df["included"] = df["speedup"].notna()
    df["excluded_reason"] = df.apply(exclusion_reason, axis=1)

    # Percent change and diff links are relative to the previous plotted run
    plotted = df[df["included"]]
    df["percent_change"] = (
        plotted["speedup"].div(plotted["speedup"].shift(1)).sub(1).mul(100)
    )
    changed_repos: dict[int, list[str]] = {i: [] for i in plotted.index}
    for repo_name, gh_repo in GITHUB_REPOS.items():
        rev = plotted[f"{repo_name}_rev"]
        prev = rev.shift(1)
        changed = rev.notna() & prev.notna() & (rev != prev)
        df[f"{repo_name}_diff_url"] = (
            f"https://github.com/{gh_repo}/compare/"
            + prev[changed]
            + "..."
            + rev[changed]
        )
        for i in rev[changed].index:
            changed_repos[i].append(repo_name)
    df["repos_changed"] = pd.Series(
        {i: ", ".join(names) for i, names in changed_repos.items()},
        dtype=object,
    )

    df["log_url"] = CALKIT_FILES_URL + df["log_path"]
    df["buildkite_build"] = df["buildkite_build"].astype("Int64")

    columns = [
        "date",
        "run_from",
        "included",
        "excluded_reason",
        "sypd",
        "speedup",
        "percent_change",
        "repos_changed",
        "t_end",
        "job_state",
        "buildkite_build",
        "buildkite_url",
        "log_url",
        "log_path",
        "buildkite_job_id",
        "buildkite_commit",
        *[f"{r}_diff_url" for r in GITHUB_REPOS],
        *[f"{r}_rev" for r in GITHUB_REPOS],
    ]
    df = df[columns]
    df["date"] = df["date"].map(lambda d: d.strftime("%Y-%m-%dT%H:%M:%S.%f%z"))

    os.makedirs(ROOT / "results", exist_ok=True)
    df.to_csv(ROOT / "results/amip.csv", index=False)
    print(
        f"{len(df)} runs, {int(df['included'].sum())} plotted; excluded:\n"
        + df["excluded_reason"].value_counts().to_string()
    )
    print("wrote results/amip.csv")


if __name__ == "__main__":
    main()
