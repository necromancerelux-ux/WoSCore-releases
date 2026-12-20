#!/usr/bin/env python3
"""Prune old releases and stale Actions caches for GITHUB_REPOSITORY.

Unlike the source repo's cleanup script this never passes --cleanup-tag when
deleting releases: tags in the private repo are the source release tags and
must not be removed. Draft and pre-releases are deleted, live releases keep the
2 newest, and only the newest cache per ref is retained.
"""

import json
import os
import subprocess
import sys

KEEP_RELEASES = 2
# GITHUB_REPOSITORY is a reserved default env var and cannot be overridden by
# the workflow, so use a custom variable when targeting a specific repo.
REPO = os.environ.get("CLEANUP_REPO") or os.environ.get("GITHUB_REPOSITORY", "")


def run_gh(args: list[str]) -> str:
    res = subprocess.run(["gh"] + args, capture_output=True, text=True, check=True)
    return res.stdout


def cleanup_releases() -> None:
    if not REPO:
        return
    try:
        out = run_gh([
            "release", "list", "--repo", REPO, "--limit", "100",
            "--json", "tagName,isDraft,isPrerelease,createdAt",
        ])
        releases = json.loads(out)
    except Exception as e:
        print(f"Cleanup release warning (list): {e}", file=sys.stderr)
        return

    live: list[dict] = []
    for r in releases:
        tag = r.get("tagName") or ""
        if tag == "database-backups":
            print(f"Cleanup: Skipping protected release {tag!r}")
            continue
        if r.get("isDraft") or r.get("isPrerelease"):
            print(f"Cleanup: Deleting draft/pre-release {tag!r}")
            subprocess.run(
                ["gh", "release", "delete", tag, "--repo", REPO, "--yes"],
                check=False,
            )
        else:
            live.append(r)

    live.sort(key=lambda x: x.get("createdAt", ""), reverse=True)
    for r in live[KEEP_RELEASES:]:
        tag = r.get("tagName") or ""
        print(f"Cleanup: Deleting old release {tag!r} (keeping {KEEP_RELEASES} newest)")
        subprocess.run(
            ["gh", "release", "delete", tag, "--repo", REPO, "--yes"],
            check=False,
        )

    kept = [r["tagName"] for r in live[:KEEP_RELEASES]]
    print(f"Cleanup: Kept releases: {kept}")


def cleanup_actions_caches() -> None:
    if not REPO:
        return
    try:
        caches: list[dict] = []
        page = 1
        while True:
            out = run_gh([
                "api",
                f"repos/{REPO}/actions/caches?per_page=100&page={page}",
            ])
            data = json.loads(out)
            batch = data.get("actions_caches", [])
            caches.extend(batch)
            if len(batch) < 100:
                break
            page += 1

        print(f"Cleanup: Found {len(caches)} cache entries in {REPO}.")
        seen_refs: set[str] = set()
        for c in sorted(caches, key=lambda x: x.get("created_at", ""), reverse=True):
            ref = c.get("ref", "")
            if ref in seen_refs:
                cache_id = c["id"]
                print(f"Cleanup: Deleting old cache {cache_id} for ref {ref!r}")
                run_gh(["api", "-X", "DELETE", f"repos/{REPO}/actions/caches/{cache_id}"])
            else:
                seen_refs.add(ref)
    except Exception as e:
        print(f"Cleanup cache warning ({REPO}): {e}", file=sys.stderr)


def main() -> None:
    cleanup_releases()
    cleanup_actions_caches()


if __name__ == "__main__":
    main()
