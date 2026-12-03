# Tasks

## 1. Workflow updates
- [x] 1.1 Bump `actions/checkout` to `@v7` in
  `.github/workflows/ci.yml` and `.github/workflows/release.yml` —
  verify both files parse as valid YAML
- [x] 1.2 Bump `actions/setup-python` to `@v7` and
  `actions/setup-node` to `@v7` in `.github/workflows/ci.yml` — verify
  the file parses as valid YAML
- [x] 1.3 Confirm `actions/github-script` and `release-tools/since` in
  `.github/workflows/release.yml` are already at their latest stable
  releases (v9.0.0 and v0.21.3) and need no change — verify against
  each repo's latest release

## 2. Verification
- [x] 2.1 `npx openspec validate bump-actions --strict` and
  `npx openspec validate --specs` both pass

## Workflow follow-up
- Archive the change before committing to `main`:
  `npx openspec archive bump-actions`
- Push `main` and confirm the CI run is green — it exercises checkout v7,
  setup-python v7 (on 3.10 and 3.13) and setup-node v7 in one run
