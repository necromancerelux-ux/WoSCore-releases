# OmniCore_Rust-releases

Public **workflow repository** for OmniCore releases.

- Source code stays private in
  [`necromancerelux-ux/OmniCore_Rust`](https://github.com/necromancerelux-ux/OmniCore_Rust).
- Release binaries and assets are published **privately** in that private
  repository, not here.
- This public repository only exists so the build runs on free GitHub-hosted
  runners for public repositories.

## How it works

`.github/workflows/release.yml` runs on the public runners, checks out the
private source with `PRIVATE_REPO_TOKEN`, builds static Linux x86_64 and
aarch64 (`musl`) binaries, and publishes a release in the private repository.
It also runs cleanup to keep the 2 newest private releases (without deleting
source tags) and prune stale public Actions caches.

## Trigger a release manually

```bash
gh workflow run release.yml \
  --repo necromancerelux-ux/OmniCore_Rust-releases \
  -f tag=V1.1.18 \
  -f ref=main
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

## Secrets

- `PRIVATE_REPO_TOKEN` — token scoped to the private repository with
  Contents read/write (and Actions read/write for cache cleanup). Use a
  fine-grained PAT scoped only to `necromancerelux-ux/OmniCore_Rust`.
- `SOURCE_DEPLOY_KEY` — legacy read-only deploy key; no longer used for
  checkout.

## Cleanup

`.github/scripts/cleanup.py` deletes releases without `--cleanup-tag`, so
private source tags are preserved. It keeps the 2 newest live releases,
removes draft/pre-release entries, and retains the newest cache per ref.
