# WoSCore-releases

Public **workflow repository** for WoSCore / OmniCore releases.

- Source code stays private in
  [`necromancerelux-ux/WoSCore`](https://github.com/necromancerelux-ux/WoSCore).
- Release binaries and assets are published **privately** in that private
  repository, not here.
- This public repository only exists so the build runs on free GitHub-hosted
  runners for public repositories.

## How it works

`.github/workflows/release.yml` runs on the public runners, checks out the
private source with `PRIVATE_REPO_TOKEN`, builds static Linux x86_64 and
aarch64 (`musl`) binaries, and publishes a release in the private `WoSCore`
repository. It also runs cleanup to keep the 2 newest private releases (without
deleting source tags) and prune stale public Actions caches.

Private `WoSCore` GitHub Actions are disabled; all CI/CD for this project runs
from this public workflow repo.

## Trigger a release manually

```bash
gh workflow run release.yml \
  --repo necromancerelux-ux/WoSCore-releases \
  -f tag=V1.1.19 \
  -f ref=V1.1.19
```

- `tag` must match the private repository's `Cargo.toml`, `package.json`, and
  `CHANGELOG.md`.
- `ref` is the private branch, tag, or commit to build; defaults to `tag`.
- If the private tag does not exist, the workflow creates it at `ref`.

## Automatic publishing

- A scheduled poll runs every 15 minutes and publishes the newest private
  `V*`/`v*` tag that does not yet have a published private release (resuming
  drafts).
- Pushing a `V*` / `v*` tag to this repository also triggers the workflow.
- The private source repo has a local helper `tools/release.ps1` that bumps the
  version, commits/tags/pushes to `WoSCore`, and triggers this workflow.

## Secrets

- `PRIVATE_REPO_TOKEN` — token scoped to the private `WoSCore` repository with
  Contents read/write and Actions read/write. Use a fine-grained PAT scoped
  only to `necromancerelux-ux/WoSCore`.

## Cleanup

`.github/scripts/cleanup.py` deletes releases without `--cleanup-tag`, so
private source tags are preserved. It keeps the 2 newest live releases,
removes draft/pre-release entries, and retains the newest cache per ref.
