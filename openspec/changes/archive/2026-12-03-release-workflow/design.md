# Design

## Context

Releases are cut locally with `since project release` (see
`since.yaml`): it updates `CHANGELOG.md`, commits it, and creates the tag.
Pushing the tag is the trigger this design hooks into. The `release-tools/since`
repo ships a Docker-based GitHub Action that runs
`since changelog extract` — it writes the most recent version's entries from
`CHANGELOG.md` to a file. The official README pairs it with
`actions/github-script` to create the release from that file; this design
follows that pairing.

## Goals / Non-Goals

**Goals**
- A tag push produces a GitHub release whose body is the changelog entries
  for that version
- Stay close to the official `release-tools/since` README example so the
  workflow is easy to compare upstream

**Non-Goals**
- No build artifacts, PyPI publishing, or prerelease handling — `since`
  tags and the workflow's tag pattern are for normal releases
- No changes to how releases are cut locally (`since project release`
  stays the entry point)

## Decisions

- **`actions/github-script` creates the release**, as in the official
  README example. Alternative considered: `softprops/action-gh-release`,
  which the since project also mentions — but that is a third-party action,
  while `github-script` is GitHub's own and needs no token wiring beyond
  the default.
- **Pin `release-tools/since@v0.21.3`** (the current release) rather than
  `@main` as in the README example, so a workflow run does not silently
  change when upstream main moves.
- **Tag pattern `v[0-9]+.[0-9]+.[0-9]+*`** rather than the README's looser
  `v*.*.*`: it accepts the tags `since` creates (`v0.0.1`, plus a possible
  `v0.1.0-rc.1`-style suffix) and rejects tags like `v1.x.y` that would
  point at no changelog section.
- **The workflow runs no tests.** CI on `main` already runs the suite, and
  the local `before` hook in `since.yaml` runs it as part of cutting the
  release. The release job only publishes what `main`'s CI has accepted.

## Risks / Trade-offs

- **Tag pushed without a changelog section for it** → the release body is
  the most recent section that does exist (the action's behaviour), which
  can be the wrong version's notes. The `since project release` flow makes
  this a broken release process on the releaser's side; the spec records
  the fallback rather than adding detection the action does not have.
- **Re-pushing the same tag after a release exists** → `createRelease`
  fails with a 422, the job fails, and no second release is created.
  Acceptable: a tag must be deleted and re-pushed, and a loud failure is
  the right outcome for a confused state.
- **`contents: write` is job-scoped, not workflow-scoped** — only this
  single job can write to the repo.

## Migration Plan

1. Merge the workflow to `main`; it is inert until a version tag is pushed
2. Next release: `since project release`, then `git push && git push --tags`
3. Rollback: delete the workflow file; existing releases are untouched
