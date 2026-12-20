# OmniCore_Rust-releases

Public release pipeline and binary releases for OmniCore.

The source code stays private in
[`necromancerelux-ux/OmniCore_Rust`](https://github.com/necromancerelux-ux/OmniCore_Rust).
This repository only contains `.github/workflows/release.yml` so the builds run
on free GitHub-hosted runners for public repositories.

## Trigger a release

Manual dispatch (recommended):

```bash
gh workflow run release.yml \
  --repo necromancerelux-ux/OmniCore_Rust-releases \
  -f tag=V1.1.18 \
  -f ref=main
```

- `tag` must match the version in the private repository's `Cargo.toml`,
  `package.json`, and `CHANGELOG.md`.
- `ref` is the private branch, tag, or commit to build; it defaults to `tag`.

Pushing a `V*` tag to this repository also triggers the workflow.

## Access

The workflow checks out the private source with a read-only deploy key stored
as the `SOURCE_DEPLOY_KEY` Actions secret. Release assets are uploaded using the
repository's built-in `GITHUB_TOKEN`.
