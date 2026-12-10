"""Who depends on CliMA packages outside CliMA, and which packages.

An adopter is a GitHub account (a person or an organization) with at least
one repo whose Project.toml lists a CliMA package as a direct dependency,
from the weekly code search, or that publishes a registered package that
does, from the Julia registry. Accounts count once per package however many
repos they have, so one lab with ten experiment repos doesn't outweigh ten
labs.

This measures use of a package for what it does on its own, so a package
listed alongside a higher-level CliMA package that already depends on it,
directly or not, doesn't count: a repo listing ClimaAtmos and ClimaCore
counts for ClimaAtmos only, and one listing ClimaOcean and Oceananigans for
ClimaOcean only. That's judged per Project.toml, so a repo with one
environment using Oceananigans alone and another using ClimaOcean counts for
both, and against what each package's latest registered version depends on
(fetch-registry's clima-deps.json). A registered package is judged by every
CliMA package any of its versions lists.

A repo that's a copy of a CliMA package (its Project.toml declares the
package's own UUID) counts once, for the package it copies, and only if it
has commits of its own since it was copied; one with only the upstream
history doesn't count at all.

A (repo, package) listed in data/excluded-dependents.csv doesn't count
either, e.g., a benchmark suite where a CliMA member added the package, so
it isn't outside use even though the repo's owner is outside CliMA.

Each account gets one segment, from the first rule its public profile
(company, bio, org description, blog, location) matches, unless
data/adopter-labels.csv labels it by hand. Accounts that aren't outside
adoption are set aside rather than counted: CliMA's own org and members
(internal), groups run by CliMA developers (affiliated), and copies of CliMA
repos (copy).

Each (account, package) row has ``added_at``, the earliest date one of the
account's repos started depending on the package (its Project.toml commit
from fetch-code-dependents, or the registry version, falling back to repo
creation until a repo is dated), and ``repo_created_at``, its oldest such
repo's creation date.

An adopter is active if any of its repos using the package was pushed to in
the last 180 days, a rough retention signal.

Writes:

- ``results/external-adopters.csv``: one row per (outside account,
  package), set-aside accounts left out
- ``results/external-dependents.csv``: one row per (outside repo, package)
  counted, which analyze-engagement dates its new dependents from
- ``results/dependent-listings.csv``: every listing found, counted or not,
  with the reason, for auditing
- ``results/adopter-accounts.csv``: one row per account, set-aside ones
  included, with its segment and the profile text that set it
- ``results/adopters-summary.json``: headline counts
- ``figures/external-adopters.json``: adopters per package by segment
"""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "data" / "github-code-dependents"
REGISTRY = ROOT / "data" / "julia-registry" / "dependents.jsonl"
CLIMA_DEPS = ROOT / "data" / "julia-registry" / "clima-deps.json"
MEMBERS = ROOT / "data" / "github" / "clima_members.json"
LABELS = ROOT / "data" / "adopter-labels.csv"
EXCLUSIONS = ROOT / "data" / "excluded-dependents.csv"

ACTIVE_DAYS = 180

# Counted segments in display order, with colors validated as a categorical
# palette; Unknown is a neutral gray, not a categorical slot.
SEGMENTS = {
    "Academic": "#2a78d6",
    "Research lab or government": "#eb6834",
    "Climate tech or carbon removal": "#1baf7a",
    "Industry": "#eda100",
    "Open-source project": "#e87ba4",
    "Unknown": "#a8a7a1",
}
EXCLUDED = ["Internal", "Affiliated", "Copy"]
ESM_COMPONENTS = ["ClimaAtmos", "ClimaLand", "ClimaCoupler"]

# First match wins, so the more specific segments come first: a carbon
# removal startup is climate tech, not industry, and a postdoc with a lab
# fellowship, or an institute inside a university, is academic.
RULES = [
    (
        "Climate tech or carbon removal",
        r"carbon (dioxide )?removal|carbon capture|\bcdr\b|alkalinity|\boae\b"
        r"|\bmrv\b|\[c\]worthy",
    ),
    (
        "Industry",
        r"co-?founder|\bceo\b|\bcto\b|\binc\b|\bllc\b|\bltd\b|\bgmbh\b"
        r"|startup|consult",
    ),
    (
        "Academic",
        r"universi|college|\bschool\b|\beth\b|epfl|\bmit\b|caltech|imperial"
        r"|institute of technology|\bnjit\b|\bucl\b|\.edu\b|\.ac\.[a-z]{2}\b"
        r"|ph\.?d|postdoc|professor|lecturer|student|faculty|@uci-",
    ),
    (
        "Research lab or government",
        r"national lab|laborator|argonne|\bnoaa\b|\bnasa\b|\bncar\b|\bllnl\b"
        r"|\blanl\b|\bornl\b|\bpnnl\b|met office|met norway|ecmwf|nansen"
        r"|\bniva\b|institut|\bcnrs\b|\bcsiro\b|max planck|helmholtz"
        r"|\.gov\b|research cent|aircentre|geological survey",
    ),
    (
        "Open-source project",
        r"^julia|julia language|open[- ]source|community of|^luxdl$|^sciml$",
    ),
]
PROFILE_FIELDS = ["company", "bio", "description", "blog", "location"]


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def classify(owner: dict, members: set[str], labels: dict) -> tuple[str, str]:
    """(segment, basis) for an account; basis says what set the segment."""
    login = owner["login"]
    if login in labels:
        return labels[login]["segment"], "labeled: " + labels[login]["note"]
    if login in members or login.lower() == "clima":
        return "Internal", "CliMA org or member"
    fields = {k: (owner.get(k) or "") for k in PROFILE_FIELDS}
    text = " | ".join([login] + list(fields.values()))
    # The login leads the text, so ^-anchored patterns match on it
    for segment, pattern in RULES:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            return segment, f"matched '{m.group(0)}'"
    # An org whose description names a Julia package is that package's home
    desc = fields["description"]
    if owner.get("type") == "Organization" and re.search(r"\w\.jl\b", desc):
        return "Open-source project", "org describes a .jl package"
    if fields["company"]:
        return "Industry", f"company '{fields['company']}'"
    return "Unknown", "no affiliation in profile"


def repo_name_from_url(url: str | None) -> str | None:
    m = re.search(r"github\.com/([^/]+/[^/]+?)(?:\.git)?/?$", url or "")
    return m.group(1) if m else None


def load_closure() -> dict[str, set[str]]:
    """Every CliMA package each one depends on, directly or not."""
    graph = {
        p: set(v["deps"]) for p, v in json.loads(CLIMA_DEPS.read_text()).items()
    }
    closure: dict[str, set[str]] = {}

    def reach(p: str) -> set[str]:
        if p not in closure:
            closure[p] = set()  # in case of a cycle
            closure[p] = set().union(
                *({q} | reach(q) for q in graph.get(p, ()))
            )
        return closure[p]

    for p in graph:
        reach(p)
    return closure


def comes_with(pkg: str, listed: set[str], closure: dict) -> list[str]:
    """The other listed packages that already depend on ``pkg``."""
    return sorted(q for q in listed if q != pkg and pkg in closure.get(q, ()))


def code_listings(closure: dict) -> list[dict]:
    """Each code search hit, with whether it counts and why."""
    hits = read_jsonl(CODE / "hits.jsonl")
    copies = {c["repo"]: c for c in read_jsonl(CODE / "copies.jsonl")}
    listed = defaultdict(set)
    for h in hits:
        listed[(h["repo"], h["path"])].add(h["clima_package"])
    rows = []
    for h in hits:
        pkg, repo, path = h["clima_package"], h["repo"], h["path"]
        copy = copies.get(repo)
        if copy:
            copied = set(copy["copies"])
            top = [
                p for p in sorted(copied) if not comes_with(p, copied, closure)
            ]
            if not copy.get("own_commit_at"):
                counted = False
                why = f"copy of {', '.join(top)} with no commits of its own"
            elif pkg in top and path in copy["copies"][pkg]:
                counted, why = True, f"copy of {pkg} with commits of its own"
            else:
                counted, why = False, f"in a copy of {', '.join(top)}"
        else:
            above = comes_with(pkg, listed[(repo, path)], closure)
            counted = not above
            why = f"comes with {', '.join(above)}" if above else "on its own"
        rows.append(
            {
                "source": "code search",
                "package": pkg,
                "repo": repo,
                "path": path,
                "counted": counted,
                "why": why,
            }
        )
    return rows


def registry_listings(closure: dict) -> list[dict]:
    """Each outside registered package's CliMA dependencies, with whether
    each counts and why."""
    deps = [
        d
        for d in read_jsonl(REGISTRY)
        if not d.get("is_clima") and not d.get("is_affiliated")
    ]
    listed = defaultdict(set)
    for d in deps:
        listed[d["dependent_name"]].add(d["clima_package"])
    rows = []
    for d in deps:
        repo = repo_name_from_url(d.get("dependent_repo"))
        if not repo:
            continue
        above = comes_with(
            d["clima_package"], listed[d["dependent_name"]], closure
        )
        rows.append(
            {
                "source": "registry",
                "package": d["clima_package"],
                "repo": repo,
                "path": None,
                "counted": not above,
                "why": f"comes with {', '.join(above)}"
                if above
                else "on its own",
                "added_at": str(d["first_seen_at"])[:10],
            }
        )
    return rows


def apply_exclusions(listings: pd.DataFrame) -> pd.DataFrame:
    """Mark the hand-excluded (repo, package) listings as not counted."""
    with EXCLUSIONS.open(newline="") as f:
        notes = {
            (r["repo"].lower(), r["package"]): r["note"]
            for r in csv.DictReader(f)
        }
    note = pd.Series(
        [
            notes.get(k)
            for k in zip(listings["repo"].str.lower(), listings["package"])
        ],
        index=listings.index,
    )
    hit = note.notna()
    listings.loc[hit, "counted"] = False
    listings.loc[hit, "why"] = "excluded: " + note[hit]
    return listings


def load_uses(listings: pd.DataFrame) -> pd.DataFrame:
    """One row per (package, repo) that counts, with how it was found and
    when it was added: the Project.toml commit that first listed the
    package, or the registry version that first did."""
    added = {
        (a["clima_package"], a["repo"]): a["added_at"][:10]
        for a in read_jsonl(CODE / "added.jsonl")
    }
    df = listings[listings["counted"]].copy()
    code = df["source"] == "code search"
    df.loc[code, "added_at"] = [
        added.get((p, r))
        for p, r in zip(df.loc[code, "package"], df.loc[code, "repo"])
    ]
    df = df[df["repo"].str.split("/").str[0].str.lower() != "clima"]
    df["repo_key"] = df["repo"].str.lower().str.removesuffix(".jl")
    return (
        df.groupby(["package", "repo_key"])
        .agg(
            repo=("repo", "first"),
            sources=("source", lambda s: ", ".join(sorted(set(s)))),
            added_at=("added_at", "min"),
        )
        .reset_index()
    )


def make_figure(adopters: pd.DataFrame) -> go.Figure:
    counted = adopters[adopters["segment"].isin(SEGMENTS)]
    pivot = (
        counted.groupby(["package", "segment"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=list(SEGMENTS), fill_value=0)
    )
    # The ESM components always get a row, so having no outside users shows
    # as a zero rather than as a missing bar
    for pkg in ESM_COMPONENTS:
        if pkg not in pivot.index:
            pivot.loc[pkg] = 0
    pivot = pivot.loc[pivot.sum(axis=1).sort_values().index]
    totals = pivot.sum(axis=1)
    fig = go.Figure()
    for segment, color in SEGMENTS.items():
        if pivot[segment].sum() == 0:
            continue
        fig.add_bar(
            y=pivot.index,
            x=pivot[segment],
            name=segment,
            orientation="h",
            marker=dict(color=color, line=dict(color="#fcfcfb", width=1)),
            hovertemplate="%{y}: %{x} " + segment.lower() + "<extra></extra>",
        )
    # Totals at the bar ends, in text ink, so the counts don't depend on
    # telling the lighter segment colors apart
    fig.add_scatter(
        y=pivot.index,
        x=totals,
        mode="text",
        text=[f"  {n}" for n in totals],
        textposition="middle right",
        textfont=dict(color="#52514e", size=11),
        hoverinfo="skip",
        showlegend=False,
    )
    n_accounts = counted["login"].nunique()
    fig.update_layout(
        barmode="stack",
        title="Who depends on CliMA packages outside CliMA"
        f"<br><sup>Distinct GitHub accounts ({n_accounts} in all) with a "
        "repo listing the package as a direct dependency,<br>not counting "
        "ones that come with a higher-level CliMA package it also lists"
        "</sup>",
        height=220 + 22 * len(pivot),
        margin=dict(t=110, b=120, l=20, r=40),
        # Below the plot, so it doesn't crowd the two-line title
        legend=dict(
            orientation="h",
            y=-0.12,
            yanchor="top",
            x=0,
            xanchor="left",
            traceorder="normal",
        ),
        bargap=0.25,
    )
    fig.update_xaxes(title_text="Accounts", range=[0, totals.max() * 1.12])
    return fig


def main() -> None:
    members = set(json.loads(MEMBERS.read_text())["members"])
    with LABELS.open(newline="") as f:
        labels = {r["login"]: r for r in csv.DictReader(f)}
    repos = {
        r["full_name"].lower().removesuffix(".jl"): r
        for r in read_jsonl(CODE / "repos.jsonl")
    }
    owners = {o["login"]: o for o in read_jsonl(CODE / "owners.jsonl")}

    closure = load_closure()
    listings = apply_exclusions(
        pd.DataFrame(code_listings(closure) + registry_listings(closure))
    )
    uses = load_uses(listings)
    uses["login"] = [
        (repos.get(k) or {}).get("owner") or r.split("/")[0]
        for k, r in zip(uses["repo_key"], uses["repo"])
    ]
    uses["pushed_at"] = [
        (repos.get(k) or {}).get("pushed_at") for k in uses["repo_key"]
    ]
    uses["repo_created_at"] = [
        ((repos.get(k) or {}).get("created_at") or "")[:10] or None
        for k in uses["repo_key"]
    ]
    # Repos fetch-code-dependents hasn't dated yet fall back to their
    # creation date, a lower bound. A repo with history from before it was
    # created on GitHub (imported, or copied with its commits) got the
    # dependency when it was created, not in that older history
    dates = uses[["added_at", "repo_created_at"]]
    uses["added_at"] = dates.max(axis=1).where(dates.notna().any(axis=1))

    accounts = []
    for login in sorted(set(uses["login"])):
        prof = owners.get(login, {"login": login})
        segment, basis = classify(prof, members, labels)
        accounts.append(
            {
                "login": login,
                "type": prof.get("type"),
                "segment": segment,
                "basis": basis,
                **{k: prof.get(k) for k in PROFILE_FIELDS},
            }
        )
    accounts = pd.DataFrame(accounts)
    seg = dict(zip(accounts["login"], accounts["segment"]))

    cutoff = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=ACTIVE_DAYS)
    uses["active"] = pd.to_datetime(uses["pushed_at"], utc=True) >= cutoff
    adopters = (
        uses.groupby(["login", "package"])
        .agg(
            n_repos=("repo", "size"),
            repos=("repo", lambda s: " ".join(sorted(s))),
            sources=(
                "sources",
                lambda s: ", ".join(sorted(set(", ".join(s).split(", ")))),
            ),
            added_at=("added_at", "min"),
            repo_created_at=("repo_created_at", "min"),
            last_pushed_at=(
                "pushed_at",
                lambda s: s.dropna().max() if s.notna().any() else None,
            ),
            active=("active", "any"),
        )
        .reset_index()
    )
    adopters["segment"] = adopters["login"].map(seg)

    acct_pkgs = adopters.groupby("login")["package"].apply(
        lambda s: " ".join(sorted(s))
    )
    accounts["packages"] = accounts["login"].map(acct_pkgs)
    (ROOT / "results").mkdir(exist_ok=True)
    # Only outside adoption; the set-aside accounts stay in
    # adopter-accounts.csv with their segment, for auditing
    adopters[adopters["segment"].isin(SEGMENTS)].sort_values(
        ["package", "segment", "login"]
    ).to_csv(ROOT / "results" / "external-adopters.csv", index=False)
    accounts.sort_values(["segment", "login"]).to_csv(
        ROOT / "results" / "adopter-accounts.csv", index=False
    )
    uses["segment"] = uses["login"].map(seg)
    uses[uses["segment"].isin(SEGMENTS)][
        ["package", "repo", "login", "segment", "sources", "added_at"]
    ].sort_values(["package", "repo"]).to_csv(
        ROOT / "results" / "external-dependents.csv", index=False
    )
    listings.drop(columns="added_at").sort_values(
        ["repo", "path", "package", "source"], na_position="first"
    ).to_csv(ROOT / "results" / "dependent-listings.csv", index=False)

    counted = adopters[adopters["segment"].isin(SEGMENTS)]
    acct = accounts[accounts["segment"].isin(SEGMENTS)]
    by_pkg = (
        counted.groupby("package")["login"]
        .nunique()
        .sort_values(ascending=False)
    )
    by_seg = acct["segment"].value_counts()
    known = acct[acct["segment"] != "Unknown"]
    active = counted[counted["active"]]["login"].nunique()
    summary = {
        "external_accounts": int(acct["login"].nunique()),
        "excluded_accounts": {
            s: int((accounts["segment"] == s).sum()) for s in EXCLUDED
        },
        "accounts_by_segment": {s: int(by_seg.get(s, 0)) for s in SEGMENTS},
        "academic_pct_of_known": round(
            100 * float((known["segment"] == "Academic").mean())
        ),
        "known_accounts": int(len(known)),
        # Flat keys for citing in calkit.yaml answers
        "academic_accounts": int(by_seg.get("Academic", 0)),
        "lab_accounts": int(by_seg.get("Research lab or government", 0)),
        "climate_tech_accounts": int(
            by_seg.get("Climate tech or carbon removal", 0)
        ),
        "industry_accounts": int(by_seg.get("Industry", 0)),
        "open_source_accounts": int(by_seg.get("Open-source project", 0)),
        "unknown_accounts": int(by_seg.get("Unknown", 0)),
        "active_accounts": int(active),
        "active_share": round(active / max(1, acct["login"].nunique()), 2),
        "top_package": by_pkg.index[0],
        "top_package_accounts": int(by_pkg.iloc[0]),
        "second_package": by_pkg.index[1],
        "second_package_accounts": int(by_pkg.iloc[1]),
        "accounts_by_package": {k: int(v) for k, v in by_pkg.items()},
        # The ESM components, which show up as zero when nobody uses them
        **{
            f"{pkg.lower()}_accounts": int(by_pkg.get(pkg, 0))
            for pkg in ESM_COMPONENTS
        },
        "accounts_without_oceananigans": int(
            counted[counted["package"] != "Oceananigans"]["login"].nunique()
        ),
    }
    (ROOT / "results" / "adopters-summary.json").write_text(
        json.dumps(summary, indent=2) + "\n"
    )
    (ROOT / "figures").mkdir(exist_ok=True)
    make_figure(adopters).write_json(
        ROOT / "figures" / "external-adopters.json"
    )
    print(
        json.dumps(
            {k: v for k, v in summary.items() if k != "accounts_by_package"},
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
