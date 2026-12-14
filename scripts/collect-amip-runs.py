"""Collect every flagship AMIP benchmark run into one table.

Reads the runs Calkit made itself (``runs/amip/<date>/output.log``) and the
nightly Buildkite jobs fetch-buildkite mirrored (``buildkite/*.json``), and
writes one row per run to ``results/amip.csv``: when it ran, its SYPD and
speedup over the first standard-length run, whether it's plotted in
figures/amip-speedup.json and why not if it isn't, links to its Buildkite
build and to the stored log on calkit.io, the revision of each tracked CliMA
package it ran against, and GitHub compare links for the packages that
changed since the previous plotted run.

Which revision a run used
-------------------------

Calkit's own runs log the revision of each package they pinned, so those are
read from the log.

A Buildkite build installs the upstream packages once, in its init step.
Those its nightly pipeline lists (in ``.buildkite/nightly/pipeline.yml`` at
the build's ClimaCoupler commit, or in the build's own ``UPSTREAM_PACKAGES``)
as ``Name`` come from main, ``Name#rev`` from that rev, and ``Name@version``
from that release. A package the list leaves out comes from the registry, at
a version this can't tell, so it gets no revision. The list changed over the
tracked period, e.g., SurfaceFluxes and RRTMGP were held to releases for a
week in July 2026, so it's read per build rather than assumed.

For a package from main, the revision is the newest commit on main's
first-parent history that had landed when the init step started. A commit
lands when its pull request merges, not at its commit date: a squash merge
through a merge queue is dated when it entered the queue, often hours before
it reached main. So each first-parent commit's landing time is its PR's
merge time from fetch-github's PR records, matched on the ``(#123)`` or
``Merge pull request #123`` in its subject, falling back to its commit date
for direct pushes.

When a log's file paths name a package's depot directory
(``packages/<Name>/<slug>/``), the slug is a hash of the exact source tree
the run used, which settles its revision. That's used over the inferred one
whenever a commit matches, and ``revs_from_log`` lists those packages.

The plot is meant to show each package's main as of each run, so a run
gets a speedup only if every tracked package the nightly had started taking
from main by then came from main. That leaves out downstream tests of pull
requests and manual runs against branches, which set ``UPSTREAM_PACKAGES``
to something else, and the nightlies that held a package to a release for a
while, e.g., ClimaLand@1.12.2 in September 2026. ``not_main`` says which
packages a run took from elsewhere, and compare links skip over these runs.
Packages the nightly didn't follow yet, such as CloudMicrophysics before
August 2026, don't count against a run, and neither do pins of packages that
aren't tracked, such as Adapt.
"""

from __future__ import annotations

import glob
import json
import math
import os
import re
import string
import subprocess
import uuid as uuidlib
from datetime import datetime, timedelta, timezone
from functools import cache
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path.cwd()

with open(ROOT / "calkit.yaml") as f:
    _ck = yaml.safe_load(f)
CALKIT_FILES_URL = f"https://calkit.io/{_ck['owner']}/{_ck['name']}/files?path="


class Package:
    """A tracked package: its Julia name, local clone, and GitHub repo."""

    def __init__(self, name: str, clone: str, gh_repo: str):
        self.name = name
        self.path = ROOT / "repos" / clone
        self.gh_repo = gh_repo
        self.prs_dir = ROOT / "data/github/prs" / name.lower()


# Keyed by the column prefix in results/amip.csv. ClimaCoupler isn't in the
# upstream list: each build runs its own commit.
PACKAGES = {
    "ClimaAtmos": Package("ClimaAtmos", "ClimaAtmos.jl", "CliMA/ClimaAtmos.jl"),
    "ClimaCore": Package("ClimaCore", "ClimaCore.jl", "CliMA/ClimaCore.jl"),
    "ClimaCoupler": Package(
        "ClimaCoupler", "ClimaCoupler.jl", "CliMA/ClimaCoupler.jl"
    ),
    "ClimaLand": Package("ClimaLand", "ClimaLand.jl", "CliMA/ClimaLand.jl"),
    "CloudMicrophysics": Package(
        "CloudMicrophysics",
        "CloudMicrophysics.jl",
        "CliMA/CloudMicrophysics.jl",
    ),
    "ClimaTimesteppers": Package(
        "ClimaTimeSteppers",
        "ClimaTimesteppers.jl",
        "CliMA/ClimaTimeSteppers.jl",
    ),
    "RRTMGP": Package("RRTMGP", "RRTMGP.jl", "CliMA/RRTMGP.jl"),
    "SurfaceFluxes": Package(
        "SurfaceFluxes", "SurfaceFluxes.jl", "CliMA/SurfaceFluxes.jl"
    ),
    "Thermodynamics": Package(
        "Thermodynamics", "Thermodynamics.jl", "CliMA/Thermodynamics.jl"
    ),
}
KEY_BY_NAME = {p.name: k for k, p in PACKAGES.items()}
COUPLER = PACKAGES["ClimaCoupler"].path
NIGHTLY_PIPELINE = ".buildkite/nightly/pipeline.yml"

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

# The pipeline's default upstream list, from August 2026 on
DEFAULT_LIST = re.compile(
    r'UPSTREAM_PACKAGES:\s*"\$\{UPSTREAM_PACKAGES:-([^}]*)\}"'
)
# Before then, one uncommented Pkg.add line per package taken from main
PKG_ADD_MAIN = re.compile(
    r'^\s*-\s*".*PackageSpec\(;\s*name=\\"(\w+)\\",\s*rev=\\"main\\"\)',
    re.MULTILINE,
)
PR_IN_SUBJECT = re.compile(r"\(#(\d+)\)\s*$|^Merge pull request #(\d+)")
# A PR merge time is only trusted this long after the commit's own date, in
# case a subject names some other PR
MAX_MERGE_LAG = timedelta(days=7)
# What scripts/run.py pinned for Calkit's own runs
CALKIT_RUN_PACKAGES = [
    "ClimaCoupler",
    "ClimaAtmos",
    "ClimaCore",
    "ClimaTimesteppers",
    "Thermodynamics",
    "RRTMGP",
]
DEPOT_SLUG = re.compile(r"/packages/(\w+)/(\w{5})/")
CALKIT_REV = re.compile(r"-\s+([\w-]+)\.jl: ([0-9a-f]{40})\s*$")


def git(repo: Path, *args: str) -> str | None:
    """Output of a git command in ``repo``, or None if it fails."""
    try:
        out = subprocess.check_output(
            ["git", "-C", str(repo), *args],
            text=True,
            stderr=subprocess.DEVNULL,
        )
    except subprocess.CalledProcessError:
        return None
    return out.strip() or None


def fetch_repo_history(repo_path: Path) -> None:
    # Continue with local history if a fetch is unavailable or fails
    if git(repo_path, "rev-parse", "--is-shallow-repository") == "true":
        git(repo_path, "fetch", "--unshallow", "origin")
    git(repo_path, "fetch", "origin", "--prune")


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


# Buildkite stamps each log line with its time in ms
BK_TIMESTAMP = re.compile(r"_bk;t=(\d+)")
# ClimaCoupler's @timed_log lines for the setup stages that run before the
# coupling loop, one after the other, from 2026-10-05 on (CliMA/ClimaCoupler.jl
# #2144), e.g. ``[ Info: Set up CoupledSimulation (10 min 37.8 s, 112.077 GiB,
# compile 8 min 47.5 s)``
COMPILED_STAGES = ("Set up CoupledSimulation", "First coupling step")
COMPILE_TIME = re.compile(r"\bcompile ([^,)]*)")
JULIA_DURATION = re.compile(r"([\d.]+)\s*(hours?|h|min|ms|s)\b")
DURATION_UNITS = {
    "hours": 3600,
    "hour": 3600,
    "h": 3600,
    "min": 60,
    "s": 1,
    "ms": 1e-3,
}


def parse_julia_duration(s: str) -> float | None:
    """Seconds in a duration as Julia prints it, e.g. ``7 min 3.2 s``."""
    parts = JULIA_DURATION.findall(s)
    if not parts:
        return None
    return sum(float(v) * DURATION_UNITS[u] for v, u in parts)


def parse_startup_times(lines: list[str]) -> tuple[float | None, float | None]:
    """Minutes an AMIP run took to reach its coupling loop, and to compile.

    Time to first step is the wall time from the Buildkite command line that
    launches Julia (``srun julia ...``) to ``Starting coupling loop``, read
    from Buildkite's per-line timestamps. It covers loading packages, setting
    up the simulation, and the two warmup steps that ClimaCoupler runs before
    the loop to compile it, so it includes I/O and other setup as well as
    compilation.

    Compile time is the sum of the compile times logged for setting up the
    coupled simulation and its first step, which only logs since 2026-10-05.
    It leaves out compilation while loading packages, before setup starts.

    Either is None when the log doesn't have what it needs, e.g. a log saved
    without timestamps, or a job that failed before its loop started.
    """
    t_launch = t_loop = None
    stamp = None
    compile_s = {}
    for line in lines:
        m = BK_TIMESTAMP.search(line)
        if m:
            stamp = int(m.group(1))
        text = ANSI.sub("", line)
        if t_launch is None and "srun julia" in text:
            t_launch = stamp
        elif t_launch is not None and t_loop is None:
            if "Starting coupling loop" in text:
                t_loop = stamp
            for stage in COMPILED_STAGES:
                if f"Info: {stage}" in text and stage not in compile_s:
                    c = COMPILE_TIME.search(text)
                    if c:
                        compile_s[stage] = parse_julia_duration(c.group(1))
    ttfs = None
    if t_launch is not None and t_loop is not None:
        ttfs = (t_loop - t_launch) / 60_000
    compile_min = None
    if len(compile_s) == len(COMPILED_STAGES) and all(
        v is not None for v in compile_s.values()
    ):
        compile_min = sum(compile_s.values()) / 60
    return ttfs, compile_min


# ----- When each commit reached main -----------------------------------------


@cache
def main_ref(key: str) -> str:
    path = PACKAGES[key].path
    return "origin/main" if git(path, "rev-parse", "origin/main") else "main"


@cache
def pr_merge_times(key: str) -> dict[int, datetime]:
    times = {}
    for fpath in PACKAGES[key].prs_dir.glob("*.json"):
        for pr in json.loads(fpath.read_text()):
            if pr.get("mergedAt"):
                times[pr["number"]] = parse_iso_datetime(pr["mergedAt"])
    return times


@cache
def main_history(key: str) -> list[tuple[str, datetime]]:
    """main's first-parent commits, newest first, with when each landed."""
    merged = pr_merge_times(key)
    out = git(
        PACKAGES[key].path,
        "log",
        "--first-parent",
        "--format=%H%x00%cI%x00%s",
        main_ref(key),
    )
    history = []
    for line in (out or "").splitlines():
        sha, committed, subject = line.split("\0", 2)
        landed = parse_iso_datetime(committed)
        m = PR_IN_SUBJECT.search(subject)
        if m:
            at = merged.get(int(m.group(1) or m.group(2)))
            if at is not None and landed <= at <= landed + MAX_MERGE_LAG:
                landed = at
        history.append((sha, landed))
    return history


@cache
def first_parents(key: str) -> frozenset[str]:
    return frozenset(sha for sha, _ in main_history(key))


def main_at(key: str, dt: datetime) -> str | None:
    """The commit main pointed to at ``dt``."""
    for sha, landed in main_history(key):
        if landed <= dt:
            return sha
    return None


# ----- Exact revisions from depot paths in a log -----------------------------


def _crc32c_table() -> list[int]:
    table = []
    for n in range(256):
        c = n
        for _ in range(8):
            c = (c >> 1) ^ 0x82F63B78 if c & 1 else c >> 1
        table.append(c)
    return table


CRC32C_TABLE = _crc32c_table()
SLUG_CHARS = string.ascii_uppercase + string.ascii_lowercase + string.digits


def crc32c(data: bytes) -> int:
    crc = 0xFFFFFFFF
    for b in data:
        crc = CRC32C_TABLE[(crc ^ b) & 0xFF] ^ (crc >> 8)
    return crc ^ 0xFFFFFFFF


def version_slug(uuid: uuidlib.UUID, tree: str) -> str:
    """Julia's ``Base.version_slug``: the depot directory name for a
    package's source tree, from its UUID and git tree hash."""
    crc = crc32c(uuid.int.to_bytes(16, "little") + bytes.fromhex(tree))
    slug = ""
    for _ in range(5):
        crc, d = divmod(crc, len(SLUG_CHARS))
        slug += SLUG_CHARS[d]
    return slug


@cache
def commits_by_slug(key: str) -> dict[str, list[str]]:
    """Every commit in the clone, keyed by the depot slug of its tree."""
    path = PACKAGES[key].path
    project = (path / "Project.toml").read_text()
    uuid = uuidlib.UUID(re.search(r'^uuid\s*=\s*"([^"]+)"', project, re.M)[1])
    by_slug: dict[str, list[str]] = {}
    for line in (git(path, "log", "--all", "--format=%H %T") or "").split("\n"):
        if line:
            sha, tree = line.split()
            by_slug.setdefault(version_slug(uuid, tree), []).append(sha)
    return by_slug


def rev_from_slug(key: str, slug: str, inferred: str | None) -> str | None:
    """The commit whose tree a depot slug names, preferring the inferred
    one, then one on main, when several share a tree."""
    candidates = commits_by_slug(key).get(slug, [])
    if not candidates:
        return None
    if inferred in candidates:
        return inferred
    on_main = [c for c in candidates if c in first_parents(key)]
    return (on_main or candidates)[0]


# ----- Which packages a build took from where --------------------------------


def entry_name(entry: str) -> str:
    if "@" in entry and "/" not in entry:
        return entry.split("@", 1)[0]
    repo = entry.split("#", 1)[0]
    return os.path.basename(repo).removesuffix(".git").removesuffix(".jl")


@cache
def nightly_upstream(coupler_commit: str) -> tuple[tuple[str, ...], bool]:
    """The upstream entries the nightly pipeline at a ClimaCoupler commit
    installs by default, and whether a build can override them through
    ``UPSTREAM_PACKAGES``. Empty if the commit or file isn't found."""
    text = git(COUPLER, "show", f"{coupler_commit}:{NIGHTLY_PIPELINE}")
    if text is None:
        return (), False
    m = DEFAULT_LIST.search(text)
    if m:
        return tuple(m.group(1).split()), True
    return tuple(PKG_ADD_MAIN.findall(text)), False


def upstream_entries(job: dict) -> tuple[dict[str, str], set[str]]:
    """Each upstream package's entry for a job, by package name, and the
    packages the pipeline's default takes from main."""
    default, overridable = nightly_upstream(job.get("commit") or "")
    entries = list(default)
    env = job.get("build_env") or {}
    if overridable and "UPSTREAM_PACKAGES" in env:
        entries = env["UPSTREAM_PACKAGES"].split()
    default_main = {e for e in default if entry_name(e) == e}
    return {entry_name(e): e for e in entries}, default_main


def not_main(entries: dict[str, str], followed: set[str]) -> str | None:
    """Where a run got the followed packages it didn't take from main."""
    parts = []
    for name in sorted(followed):
        entry = entries.get(name)
        if entry is None:
            parts.append(f"{name} from the registry")
        elif entry != name:
            parts.append(re.sub(r"([0-9a-f]{8})[0-9a-f]{32}", r"\1", entry))
    return "; ".join(parts) or None


def entry_rev(key: str, entry: str, installed_at: datetime) -> str | None:
    path = PACKAGES[key].path
    if "@" in entry and "/" not in entry:
        version = entry.split("@", 1)[1]
        return git(
            path, "rev-parse", "--verify", "-q", f"v{version}^{{commit}}"
        )
    if "#" in entry:
        # A commit can be looked up; a branch's tip at the time can't
        rev = entry.split("#", 1)[1]
        if re.fullmatch(r"[0-9a-f]{7,40}", rev):
            return git(path, "rev-parse", "--verify", "-q", f"{rev}^{{commit}}")
        return None
    return main_at(key, installed_at)


# ----- Rows ------------------------------------------------------------------


def calkit_run_rows() -> list[dict]:
    rows = []
    for log in sorted(glob.glob(str(ROOT / "runs/amip/*/output.log"))):
        log_path = Path(log).relative_to(ROOT).as_posix()
        run_date = parse_iso_datetime(Path(log).parent.name)
        with open(log) as f:
            lines = f.readlines()
        logged = {}
        for line in lines:
            m = CALKIT_REV.search(line)
            if m and m.group(1) in PACKAGES:
                logged[m.group(1)] = m.group(2)
        from_log = list(logged)
        if not logged:
            # What run.py picked: main's newest commit through the next day
            until = (run_date + timedelta(days=1)).isoformat()
            for key in CALKIT_RUN_PACKAGES:
                logged[key] = git(
                    PACKAGES[key].path,
                    "rev-list",
                    "-1",
                    f"--until={until}",
                    main_ref(key),
                )
        row = {
            "date": run_date,
            "run_from": "calkit",
            "sypd": parse_sypd(lines),
            "t_end": parse_t_end(lines),
            # Calkit's logs don't stamp each line, so neither can be timed
            "time_to_first_step_min": None,
            "compile_min": None,
            "job_state": None,
            "buildkite_build": None,
            "buildkite_url": None,
            "buildkite_job_id": None,
            "buildkite_commit": None,
            "log_path": log_path,
            "has_log": bool(lines),
            "not_main": None,
            "revs_from_log": ", ".join(from_log),
        }
        row.update({f"{k}_rev": logged.get(k) for k in PACKAGES})
        rows.append(row)
    return rows


def buildkite_rows() -> tuple[list[dict], dict[str, int]]:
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
    checks = {"checked": 0, "corrected": 0}
    # Tracked packages some earlier nightly took from main by default
    followed: set[str] = set()
    tracked = {p.name for k, p in PACKAGES.items() if k != "ClimaCoupler"}
    for job_fpath, job in sorted(
        jobs.values(), key=lambda fj: fj[1]["created_at"]
    ):
        run_date = parse_iso_datetime(job["created_at"])
        installed_at = parse_iso_datetime(
            job.get("init_started_at")
            or job.get("build_created_at")
            or job["created_at"]
        )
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

        entries, default_main = upstream_entries(job)
        followed |= default_main & tracked
        elsewhere = not_main(entries, followed)
        slugs = dict(DEPOT_SLUG.findall(ANSI.sub("", log_txt)))
        revs = {"ClimaCoupler": commit}
        from_log = []
        for key, pkg in PACKAGES.items():
            if key == "ClimaCoupler":
                continue
            entry = entries.get(pkg.name)
            inferred = entry_rev(key, entry, installed_at) if entry else None
            revs[key] = inferred
            if pkg.name in slugs:
                exact = rev_from_slug(key, slugs[pkg.name], inferred)
                if exact:
                    from_log.append(key)
                    revs[key] = exact
                    if entry and elsewhere is None:
                        checks["checked"] += 1
                        checks["corrected"] += exact != inferred

        ttfs, compile_min = parse_startup_times(log_lines)
        row = {
            "date": run_date,
            "run_from": "buildkite",
            "sypd": parse_sypd(log_lines),
            "t_end": parse_t_end(log_lines),
            "time_to_first_step_min": ttfs,
            "compile_min": compile_min,
            "job_state": job.get("state"),
            "buildkite_build": build_number,
            "buildkite_url": job_url,
            "buildkite_job_id": job.get("id"),
            "buildkite_commit": commit,
            "log_path": Path(job_fpath).relative_to(ROOT).as_posix(),
            "has_log": bool(log_txt),
            "not_main": elsewhere,
            "revs_from_log": ", ".join(from_log),
        }
        row.update({f"{k}_rev": revs.get(k) for k in PACKAGES})
        rows.append(row)
    return rows, checks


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
    if isinstance(row["not_main"], str):
        return f"not main: {row['not_main']}"
    return f"non-standard t_end ({row['t_end']})"


def check_package_repos() -> None:
    """Stop if a package's folder isn't its own git repo.

    In an uninitialized submodule's empty folder, git falls back to this
    project's own repo, so every revision lookup would quietly resolve
    against the wrong history.
    """
    for pkg in PACKAGES.values():
        top = git(pkg.path, "rev-parse", "--show-toplevel")
        if top is None or Path(top).resolve() != pkg.path.resolve():
            raise SystemExit(
                f"{pkg.path.relative_to(ROOT)} is not a git repo of its own;"
                " run `git submodule update --init` first"
            )


def main() -> None:
    check_package_repos()
    for pkg in PACKAGES.values():
        fetch_repo_history(pkg.path)

    bk_rows, checks = buildkite_rows()
    df = pd.DataFrame(calkit_run_rows() + bk_rows)
    df = df.sort_values("date", kind="stable").reset_index(drop=True)

    # Normalize SYPD by the first one from a standard-length run. Runs of any
    # other length, or against anything but main, keep their raw SYPD but get
    # no speedup, so they drop out of the plot and summaries.
    standard = df["t_end"] == STANDARD_T_END
    baseline = df.loc[standard, "sypd"].dropna()
    comparable = standard & df["not_main"].isna()
    df["speedup"] = None
    if len(baseline):
        df.loc[comparable, "speedup"] = (
            df.loc[comparable, "sypd"] / baseline.iloc[0]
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
    for key, pkg in PACKAGES.items():
        rev = plotted[f"{key}_rev"]
        prev = rev.shift(1)
        changed = rev.notna() & prev.notna() & (rev != prev)
        df[f"{key}_diff_url"] = (
            f"https://github.com/{pkg.gh_repo}/compare/"
            + prev[changed]
            + "..."
            + rev[changed]
        )
        for i in rev[changed].index:
            changed_repos[i].append(key)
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
        "time_to_first_step_min",
        "compile_min",
        "t_end",
        "job_state",
        "buildkite_build",
        "buildkite_url",
        "log_url",
        "log_path",
        "buildkite_job_id",
        "buildkite_commit",
        "not_main",
        "revs_from_log",
        *[f"{k}_diff_url" for k in PACKAGES],
        *[f"{k}_rev" for k in PACKAGES],
    ]
    df = df[columns]
    df["date"] = df["date"].map(lambda d: d.strftime("%Y-%m-%dT%H:%M:%S.%f%z"))

    os.makedirs(ROOT / "results", exist_ok=True)
    df.to_csv(ROOT / "results/amip.csv", index=False)
    print(
        f"{len(df)} runs, {int(df['included'].sum())} plotted; excluded:\n"
        + df["excluded_reason"].value_counts().to_string()
    )
    print(
        f"depot paths in logs settled {checks['checked']} revisions inferred"
        f" from main; {checks['corrected']} differed and were corrected"
    )
    print("wrote results/amip.csv")


if __name__ == "__main__":
    main()
