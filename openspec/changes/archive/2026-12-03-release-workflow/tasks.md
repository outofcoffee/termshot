# Tasks

## 1. Release workflow
- [x] 1.1 Add `.github/workflows/release.yml`, triggered on `push` of tags
  matching `v[0-9]+.[0-9]+.[0-9]+*`, with a `release` job holding
  `permissions: contents: write` that checks out the tag, extracts the most
  recent `CHANGELOG.md` entries with `release-tools/since@v0.21.3` into
  `release-changes.md`, and creates a non-draft, non-prerelease release
  named after the tag with `actions/github-script@v9` — verify the file
  parses as valid YAML
- [x] 1.2 Add the release flow to the Conventions in `AGENTS.md`
  (`since project release` cuts the changelog and the tag; pushing the tag
  publishes the GitHub release) — verify by re-reading the file

## 2. Verification
- [x] 2.1 `npx openspec validate release-workflow --strict` and
  `npx openspec validate --specs` both pass
- [x] 2.2 `pip install -e .[test]` and `.venv/bin/python -m pytest -q`
  still pass (the change touches no code, but the suite is the repo's
  baseline)

## Workflow follow-up
- Archive the change before committing to `main` so `openspec/specs/` is
  updated: `npx openspec archive release-workflow`
- Push `main`, then confirm the end-to-end behaviour on the next real
  release: `since project release`, `git push && git push --tags`, and a
  release named after the tag appears on the repo's Releases page with the
  changelog entries as its body
