# Proposal

## Why

The workflow actions are on old major versions: `actions/checkout@v4`
already logs a Node.js 20 deprecation annotation on every run, and
`actions/setup-python@v5` and `actions/setup-node@v4` trail the current
lines by two majors.

## What Changes

- Bump `actions/checkout` v4 → v7 in `ci.yml` and `release.yml`
- Bump `actions/setup-python` v5 → v7 in `ci.yml`
- Bump `actions/setup-node` v4 → v7 in `ci.yml`
- `actions/github-script@v9` and `release-tools/since@v0.21.3` are already
  at their latest stable releases and are left as they are

No inputs change. Latest stable versions were confirmed against each
action's GitHub releases: checkout v7.0.1, setup-python v7.1.0,
setup-node v7.2.0, github-script v9.0.0, since v0.21.3.

## Capabilities

### New Capabilities
(none — tooling change, no spec-level behaviour change; `skip_specs: true`)

### Modified Capabilities
(none)

## Impact

- `.github/workflows/ci.yml`, `.github/workflows/release.yml` — version
  refs only
- Verified against the v7 release notes before bumping: checkout v7.0.0
  is an ESM/hardening release with no input changes; setup-python v7
  removed the `pip-install` input (unused here) and Python 3.10/3.13
  builds are still served by the versions manifest; setup-node v7 left
  the `node-version` input untouched
- CI runs on the merge commit exercise all three bumped actions, so a
  broken bump fails loudly there
