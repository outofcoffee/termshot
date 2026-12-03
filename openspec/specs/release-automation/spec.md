# release-automation Specification

## Purpose
Turning a pushed version tag into a GitHub release: when the release
workflow runs, where its notes come from, and what the resulting release
looks like.

## Requirements

### Requirement: Only version tags trigger the release
The release workflow SHALL run only when a tag matching
`v<major.minor.patch>`, with an optional prerelease suffix, is pushed. It
SHALL NOT run on branch pushes or on tags that are not `v`-prefixed semver
versions.

#### Scenario: A version tag is pushed
- **WHEN** `v0.0.2` is pushed
- **THEN** the release workflow runs

#### Scenario: A branch push
- **WHEN** a commit is pushed to `main`
- **THEN** the release workflow does not run

#### Scenario: A non-version tag is pushed
- **WHEN** a tag that is not a `v`-prefixed semver version is pushed
- **THEN** the release workflow does not run

### Requirement: The release notes come from the changelog
The workflow SHALL extract the entries for the most recent version in
`CHANGELOG.md`, as recorded at the tagged commit, and use those entries as
the body of the GitHub release.

#### Scenario: The tagged version's entries
- **WHEN** the tag for version 0.0.2 is pushed and `CHANGELOG.md` at that
  commit has a section for 0.0.2
- **THEN** the release body is the entries from the 0.0.2 section

#### Scenario: No changelog section for the tag
- **WHEN** a version tag is pushed whose commit's `CHANGELOG.md` has no
  section for that version
- **THEN** the release body is the entries of the most recent version that
  does have a section

### Requirement: A normal release for the pushed tag
The workflow SHALL create a GitHub release for the pushed tag, named after
the tag, that is neither a draft nor a prerelease.

#### Scenario: A normal release
- **WHEN** `v0.0.2` is pushed
- **THEN** a release named `v0.0.2` exists for that tag, and is neither a
  draft nor a prerelease
