"""Find GitHub repos that depend on CliMA packages, registered or not.

The Julia registry only lists dependents that are registered packages
themselves, which misses most users: research code, course material, and
experiments like valentinaschueller/clima-playground. This searches GitHub
code for each CliMA package's UUID in ``Project.toml`` files, which lists
direct dependencies only and avoids false matches on the name.

Code search covers default branches only, skips forks, returns at most
1,000 results per query, and allows 10 requests a minute, so this runs
weekly. Results also drift a little between runs as GitHub's index
changes, which the first/last-seen log absorbs.

Data layout (everything under ``data/github-code-dependents/``)::

    hits.jsonl    # clima_package, repo, path, first_seen_at, last_seen_at,
                  # declares_uuid
    added.jsonl   # clima_package, repo, path, added_at, added_sha
    repos.jsonl   # metadata for every repo with a hit, refreshed each run
    owners.jsonl  # public profile fields for each repo owner, refreshed
    copies.jsonl  # repos holding a copy of a CliMA package, refreshed

``first_seen_at`` is when this pipeline first found the hit, not when the
dependency was added. ``added.jsonl`` has that instead: for each (package,
repo) outside CliMA, the first commit on the default branch whose copy of
the repo's shallowest matching Project.toml lists the package's UUID, found
by binary search over the commits that touched the file. It's computed once
per pair and kept, so only new pairs cost API calls. A file moved from
elsewhere dates from its move. CliMA org repos are skipped here. CliMA
members' own repos are kept in the hits and tagged internal downstream, but
aren't dated.

A repo can also be a copy of a CliMA package rather than a user of it, e.g.,
someone's ClimaAtmos.jl that isn't a GitHub fork, so code search finds it. Its
Project.toml files list everything the package does, which would make it look
like a user of each. A hit's ``declares_uuid`` says whether the file declares
the package's UUID as its own project's (``uuid = "..."``) rather than
listing it as a dependency (``Name = "..."``), read from the line code search
matched, so it costs no extra requests. A repo with such a file goes in
``copies.jsonl`` with ``own_commit_at``, its newest commit dated more than a
day after the repo was created on GitHub. Copied history keeps its original
dates, so a copy with no such commit has no changes of its own. CliMA
members and affiliated orgs are skipped, like the dating.

Repo metadata and owner profiles come from GitHub's GraphQL API in batches,
so refreshing a few hundred of each costs a handful of requests.
"""

from __future__ import annotations

import base64
import csv
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

from clima_repos import AFFILIATED_ORGS
from period import current_day

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "data" / "github-code-dependents"
PACKAGES = REPO_ROOT / "data" / "julia-downloads" / "packages.csv"
MEMBERS = REPO_ROOT / "data" / "github" / "clima_members.json"

TODAY = current_day().isoformat()

# Code search allows 10 requests a minute
SEARCH_INTERVAL_S = 6.5
MAX_PAGES = 10  # 100 results a page; search stops at 1,000
# Dating stops, to resume next run, when the core API budget gets this low
MIN_CORE_REMAINING = 300
# Repos or owners per GraphQL request
GRAPHQL_BATCH = 50

REPO_FIELDS = [
    "full_name",
    "html_url",
    "description",
    "created_at",
    "pushed_at",
    "stargazers_count",
    "forks_count",
    "archived",
    "fork",
    "language",
    "topics",
]
# Public profile fields that help tell who an owner is; names and emails
# aren't kept.
OWNER_FIELDS = [
    "login",
    "type",
    "company",
    "location",
    "blog",
    "bio",
    "description",
    "created_at",
]


def gh_api(*args: str):
    out = subprocess.run(
        ["gh", "api", *args], check=True, capture_output=True, text=True
    ).stdout
    return json.loads(out)


def search(query: str) -> list[dict]:
    """All code-search hits for ``query``, paced under the rate limit."""
    items: list[dict] = []
    for page in range(1, MAX_PAGES + 1):
        for attempt in range(3):
            time.sleep(SEARCH_INTERVAL_S)
            try:
                res = gh_api(
                    "-X",
                    "GET",
                    "search/code",
                    # Each item then carries the text around its match
                    "-H",
                    "Accept: application/vnd.github.text-match+json",
                    "-f",
                    f"q={query}",
                    "-f",
                    "per_page=100",
                    "-f",
                    f"page={page}",
                )
                break
            except subprocess.CalledProcessError as err:
                msg = (err.stderr or "").strip()
                if "rate limit" in msg.lower() and attempt < 2:
                    print("  rate limited, waiting a minute", file=sys.stderr)
                    time.sleep(60)
                    continue
                raise
        items.extend(res.get("items", []))
        if len(items) >= res.get("total_count", 0) or not res.get("items"):
            break
    return items


def file_lists(repo: str, path: str, sha: str, uuid: str) -> bool:
    """Whether ``path`` at commit ``sha`` contains ``uuid``."""
    try:
        res = gh_api(f"repos/{repo}/contents/{quote(path)}?ref={sha}")
    except subprocess.CalledProcessError:
        return False  # the file didn't exist at that commit
    return uuid in base64.b64decode(res.get("content", "")).decode(
        errors="replace"
    )


def date_added(repo: str, path: str, uuid: str) -> dict | None:
    """The first commit on the default branch where ``path`` lists ``uuid``.

    Assumes the dependency, once added, stayed, which holds for nearly all
    repos; one that dropped and re-added a package dates from one of the
    times it was added.
    """
    out = subprocess.run(
        [
            "gh",
            "api",
            "--paginate",
            f"repos/{repo}/commits?path={quote(path)}&per_page=100",
            "--jq",
            '.[] | "\\(.sha) \\(.commit.committer.date)"',
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    commits = [line.split() for line in out.splitlines() if line.strip()]
    commits.reverse()  # oldest first
    if not commits:
        return None
    lo, hi = 0, len(commits) - 1  # the newest commit lists it
    while lo < hi:
        mid = (lo + hi) // 2
        if file_lists(repo, path, commits[mid][0], uuid):
            hi = mid
        else:
            lo = mid + 1
    return {"added_sha": commits[lo][0], "added_at": commits[lo][1]}


def declares_uuid(item: dict, uuid: str) -> bool | None:
    """Whether a search hit's file declares ``uuid`` as its own project's,
    from the text around the match; None if the hit has no text."""
    fragments = [m.get("fragment", "") for m in item.get("text_matches", [])]
    if not fragments:
        return None
    own = re.compile(rf'^\s*uuid\s*=\s*"{re.escape(uuid)}"', re.MULTILINE)
    return any(own.search(f) for f in fragments)


def gh_graphql(query: str) -> dict:
    """``data`` from a GraphQL query. A field GitHub can't resolve, e.g., a
    deleted repo, comes back None; any other error fails the call."""
    res = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={query}"],
        capture_output=True,
        text=True,
    )
    try:
        out = json.loads(res.stdout)
    except json.JSONDecodeError:
        out = {}
    errors = [e for e in out.get("errors", []) if e.get("type") != "NOT_FOUND"]
    if not out.get("data") or errors:
        raise subprocess.CalledProcessError(
            res.returncode, "gh api graphql", res.stdout, res.stderr
        )
    return out["data"]


def batched_queries(selections: dict[str, str]) -> dict[str, dict | None]:
    """Run each name's GraphQL selection, ``GRAPHQL_BATCH`` to a request, as
    aliased fields. Names whose request failed twice are left out."""
    names = list(selections)
    found: dict[str, dict | None] = {}
    for start in range(0, len(names), GRAPHQL_BATCH):
        chunk = names[start : start + GRAPHQL_BATCH]
        query = (
            "query {\n"
            + "\n".join(f"n{i}: {selections[n]}" for i, n in enumerate(chunk))
            + "\n}"
        )
        data = None
        for _ in range(2):
            try:
                data = gh_graphql(query)
                break
            except subprocess.CalledProcessError as err:
                tail = (err.stderr or "").strip().splitlines()[-1:]
                print(
                    f"  WARN: GraphQL request failed: {tail}", file=sys.stderr
                )
        if data is None:
            continue
        for i, n in enumerate(chunk):
            found[n] = data.get(f"n{i}")
    return found


REPO_QUERY = """repository(owner: {owner}, name: {repo}) {
  url description createdAt pushedAt stargazerCount forkCount isArchived
  isFork primaryLanguage { name }
  repositoryTopics(first: 100) { nodes { topic { name } } }
  owner { login __typename }
}"""
OWNER_QUERY = """repositoryOwner(login: {name}) {
  login __typename
  ... on User { company location websiteUrl bio createdAt }
  ... on Organization { location websiteUrl description createdAt }
}"""


def fetch_repos(names: list[str]) -> tuple[list[dict], int]:
    """Metadata for each repo, keeping the last known row for one that's
    gone; returns the rows and how many couldn't be fetched."""
    old = {r["full_name"]: r for r in read_jsonl(OUT_DIR / "repos.jsonl")}
    found = batched_queries(
        {
            n: REPO_QUERY.replace(
                "{owner}", json.dumps(n.split("/")[0])
            ).replace("{repo}", json.dumps(n.split("/", 1)[1]))
            for n in names
        }
    )
    rows, n_failed = [], 0
    for name in names:
        if name not in found:
            # The request failed; keep what we knew, as it was
            n_failed += 1
            row = old.get(name, {"full_name": name})
            row["owner"] = row.get("owner") or name.split("/")[0]
            rows.append(row)
            continue
        m = found[name]
        if m is None:
            # Deleted or made private; keep what we knew
            row = old.get(name, {"full_name": name})
            row["owner"] = row.get("owner") or name.split("/")[0]
            row["available"] = False
            rows.append(row)
            continue
        rows.append(
            {
                "full_name": name,  # the searched name, even if it moved
                "html_url": m["url"],
                "description": m["description"],
                "created_at": m["createdAt"],
                "pushed_at": m["pushedAt"],
                "stargazers_count": m["stargazerCount"],
                "forks_count": m["forkCount"],
                "archived": m["isArchived"],
                "fork": m["isFork"],
                "language": (m["primaryLanguage"] or {}).get("name"),
                "topics": sorted(
                    t["topic"]["name"] for t in m["repositoryTopics"]["nodes"]
                ),
                "owner": m["owner"]["login"],
                "owner_type": m["owner"]["__typename"],
                "available": True,
            }
        )
    return rows, n_failed


def fetch_owners(logins: list[str]) -> tuple[list[dict], int]:
    """Public profile fields for each owner, keeping the last known row for
    one GitHub can't resolve; returns the rows and how many failed."""
    old = {r["login"]: r for r in read_jsonl(OUT_DIR / "owners.jsonl")}
    found = batched_queries(
        {n: OWNER_QUERY.replace("{name}", json.dumps(n)) for n in logins}
    )
    rows, n_failed = [], 0
    for login in logins:
        p = found.get(login)
        if p is None:
            n_failed += login not in found
            rows.append(old.get(login, {"login": login}))
            continue
        is_org = p["__typename"] == "Organization"
        rows.append(
            {
                "login": p["login"],
                "type": p["__typename"],
                "company": p.get("company"),
                "location": p.get("location"),
                # The REST API gave users an empty string for no website
                "blog": p.get("websiteUrl") or (None if is_org else ""),
                # and an org its description as its bio, and None for no bio
                "bio": (p.get("description") if is_org else p.get("bio"))
                or None,
                "description": p.get("description"),
                "created_at": p["createdAt"],
            }
        )
    return rows, n_failed


def find_copies(
    log: dict, repo_meta: dict[str, dict], skip_owners: set[str]
) -> None:
    """Write ``copies.jsonl``: each repo with a Project.toml declaring a
    CliMA package's UUID as its own, and its newest commit of its own."""
    copied: dict[str, dict[str, list[str]]] = {}
    for (pkg, repo, file), r in sorted(log.items()):
        if r.get("declares_uuid") and repo.split("/")[0] not in skip_owners:
            copied.setdefault(repo, {}).setdefault(pkg, []).append(file)
    rows = []
    print(f"Checking {len(copied)} copies of CliMA packages for changes")
    for repo in sorted(copied):
        created = (repo_meta.get(repo) or {}).get("created_at")
        own = None
        if created:
            since = datetime.fromisoformat(created.replace("Z", "+00:00"))
            since += timedelta(days=1)
            try:
                commits = gh_api(
                    f"repos/{repo}/commits?per_page=1"
                    f"&since={since.strftime('%Y-%m-%dT%H:%M:%SZ')}"
                )
                if commits:
                    own = commits[0]["commit"]["committer"]["date"]
            except subprocess.CalledProcessError:
                pass  # gone or private; no changes we can see
        rows.append(
            {
                "repo": repo,
                "copies": {p: sorted(f) for p, f in copied[repo].items()},
                "created_at": created,
                "own_commit_at": own,
            }
        )
    write_jsonl(OUT_DIR / "copies.jsonl", rows)


def core_remaining() -> int:
    return gh_api("rate_limit")["resources"]["core"]["remaining"]


def date_dependencies(
    log: dict, uuids: dict[str, str], skip_owners: set[str]
) -> int:
    """Fill in ``added.jsonl`` for pairs not dated yet; returns failures."""
    path = OUT_DIR / "added.jsonl"
    added = {(r["clima_package"], r["repo"]): r for r in read_jsonl(path)}
    shallowest: dict[tuple[str, str], str] = {}
    for pkg, repo, file in log:
        if repo.split("/")[0] in skip_owners:
            continue
        key = (pkg, repo)
        best = shallowest.get(key)
        if best is None or (file.count("/"), file) < (best.count("/"), best):
            shallowest[key] = file
    todo = [k for k in sorted(shallowest) if k not in added]
    print(f"Dating {len(todo)} new (package, repo) dependencies")
    n_failed = 0
    for i, (pkg, repo) in enumerate(todo):
        if i % 25 == 0 and core_remaining() < MIN_CORE_REMAINING:
            print(
                f"  WARN: API budget low; {len(todo) - i} left for next run",
                file=sys.stderr,
            )
            break
        file = shallowest[(pkg, repo)]
        try:
            found = date_added(repo, file, uuids[pkg])
        except subprocess.CalledProcessError as err:
            tail = (err.stderr or "").strip().splitlines()[-1:] or [str(err)]
            print(f"  WARN: {repo} {file}: {tail[0]}", file=sys.stderr)
            n_failed += 1
            continue
        if found is None:
            continue
        added[(pkg, repo)] = {
            "clima_package": pkg,
            "repo": repo,
            "path": file,
            **found,
        }
    write_jsonl(path, [added[k] for k in sorted(added)])
    return n_failed


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")


def main() -> int:
    with PACKAGES.open() as f:
        packages = [r for r in csv.DictReader(f) if r["group"] == "clima"]
    hits_path = OUT_DIR / "hits.jsonl"
    log = {
        (r["clima_package"], r["repo"], r["path"]): r
        for r in read_jsonl(hits_path)
    }

    print(f"Searching Project.toml files for {len(packages)} CliMA packages")
    n_found, failed = 0, []
    for pkg in packages:
        query = f'"{pkg["uuid"]}" filename:Project.toml'
        try:
            items = search(query)
        except subprocess.CalledProcessError as err:
            tail = (err.stderr or "").strip().splitlines()[-1:] or [str(err)]
            print(f"  WARN: {pkg['package']}: {tail[0]}", file=sys.stderr)
            failed.append(pkg["package"])
            continue
        n_pkg = 0
        for it in items:
            repo = it["repository"]["full_name"]
            if repo.split("/")[0].lower() == "clima":
                continue
            key = (pkg["package"], repo, it["path"])
            row = log.setdefault(
                key,
                {
                    "clima_package": pkg["package"],
                    "repo": repo,
                    "path": it["path"],
                    "first_seen_at": TODAY,
                },
            )
            row["last_seen_at"] = TODAY
            own = declares_uuid(it, pkg["uuid"])
            if own is not None:
                row["declares_uuid"] = own
            n_pkg += 1
        n_found += n_pkg
        print(f"  {pkg['package']}: {n_pkg} files outside CliMA")
    write_jsonl(hits_path, [log[k] for k in sorted(log)])

    members = set(json.loads(MEMBERS.read_text())["members"])
    uuids = {p["package"]: p["uuid"] for p in packages}
    skip = members | AFFILIATED_ORGS
    n_undated = date_dependencies(log, uuids, skip)

    # Metadata for every repo ever seen, so repos that dropped out of the
    # index still have a row
    repos = sorted({r["repo"] for r in log.values()})
    print(f"Fetching metadata for {len(repos)} repos")
    repo_rows, n_bad_repos = fetch_repos(repos)
    write_jsonl(OUT_DIR / "repos.jsonl", repo_rows)
    find_copies(log, {r["full_name"]: r for r in repo_rows}, skip)

    owners = sorted({r["owner"] for r in repo_rows})
    print(f"Fetching profiles for {len(owners)} owners")
    owner_rows, n_bad_owners = fetch_owners(owners)
    write_jsonl(OUT_DIR / "owners.jsonl", owner_rows)

    # Hits for the packages that worked are kept, but a failed search would
    # otherwise look like a package nobody uses
    if failed:
        print(f"ERROR: search failed for {', '.join(failed)}", file=sys.stderr)
        return 1
    if n_undated:
        print(f"ERROR: dating failed for {n_undated} pairs", file=sys.stderr)
        return 1
    if n_bad_repos or n_bad_owners:
        print(
            f"ERROR: fetching failed for {n_bad_repos} repos and "
            f"{n_bad_owners} owners",
            file=sys.stderr,
        )
        return 1
    print(
        f"✓ {n_found} hits this run, {len(log)} (package, repo, file) "
        f"rows logged, {len(repos)} repos, {len(owners)} owners"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
