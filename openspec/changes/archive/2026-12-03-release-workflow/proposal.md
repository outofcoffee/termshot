# Proposal

## Why

Pushing a version tag today does nothing — the tag sits on the repo with no
GitHub release and no release notes. Cutting a release by hand is an extra
step that is easy to skip.

## What Changes

- Add a `Release` GitHub workflow that runs when a tag matching
  `v<major.minor.patch>` is pushed
- The workflow extracts the entries for the most recent version from
  `CHANGELOG.md` using the official `release-tools/since` GitHub Action, and
  creates a GitHub release for the pushed tag with those entries as the body
  (not a draft, not a prerelease)
- Note in `AGENTS.md` that releases are cut locally with
  `since project release`, and pushing the tag publishes the release

## Capabilities

### New Capabilities
- `release-automation`: how a pushed version tag becomes a GitHub release —
  when the workflow runs, where the release notes come from, and what the
  resulting release looks like

### Modified Capabilities
(none)

## Impact

- New: `.github/workflows/release.yml`
- Docs: one convention line added to `AGENTS.md`
- No termshot code changes; `since.yaml` is unchanged — releases are still
  cut locally with `since project release` (which updates `CHANGELOG.md` and
  creates the tag), and pushing the tag triggers the new workflow
