# Design

## Context

Three of the five actions we use trail the latest stable release by major
versions. Each bump crosses major release boundaries, so the question is
whether anything we rely on changed. See proposal.md for the why.

## Goals / Non-Goals

**Goals**
- All actions at their latest stable releases, confirmed against the
  releases of each action's GitHub repo
- No input or workflow-shape changes while we are at it

**Non-Goals**
- No changes to the Python or Node versions CI installs (3.10/3.13 and
  Node 20 stay as the project's choice)

## Decisions

- **Bump to the major, not the newest patch of the old major.** Staying on
  v4/v5 only defers the same work; the deprecation annotation on
  `checkout@v4` will not go away until the major moves.
- **Bumps verified against the v7.0.0 release notes** of each repo:
  - `actions/checkout` v7.0.0 — ESM migration plus a security tightening
    (fork PRs are not checked out for `pull_request_target` and
    `workflow_run` runs, events this repo does not use). The inputs are
    unchanged, and we pass none.
  - `actions/setup-python` v7.0.0 — ESM migration; the long-deprecated
    `pip-install` input was removed (we run `pip install` in a step, so
    nothing to migrate); "remove EOL Python versions" turned out to be a
    test-fixture cleanup — the live versions manifest still serves
    3.10.22 and 3.13.18, so the CI matrix is unaffected.
  - `actions/setup-node` v7.0.0 — ESM migration and alias-resolution
    fixes; `node-version` is unchanged, and we pass an explicit version,
    not an alias.
- **Leave `actions/github-script@v9` and `release-tools/since@v0.21.3`
  alone** — confirmed both are the latest stable release of their repos.

## Risks / Trade-offs

- **A removed input we use** → checked: our only inputs are
  `python-version` and `node-version`, both present in the v7 docs.
- **A build missing from the manifest** → checked: 3.10 and 3.13 are in
  the current `actions/python-versions` manifest.
- **Subtle runtime behaviour change in a major** → the merge commit's CI
  run exercises all three bumped actions (both Python versions, plus the
  specs job on Node); a break shows up red immediately.

## Migration Plan

1. Merge the bumps to `main`; the push triggers CI on the new versions
2. If CI fails, revert the one commit — the old refs are all still
   available
