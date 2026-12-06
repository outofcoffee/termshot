# Spec Delta

## ADDED Requirements

### Requirement: Colour can be forced on the command
When colour forcing is enabled (the default), the command SHALL run with
`FORCE_COLOR=1`, `CLICOLOR_FORCE=1` and `COLORTERM=truecolor` set on top of
the caller's environment, so tools that gate colour on a terminal still
emit colour. When forcing is disabled, the command SHALL run with the
caller's environment untouched.

#### Scenario: Forcing enabled
- **WHEN** the command is captured with forcing enabled
- **THEN** the command sees `FORCE_COLOR`, `CLICOLOR_FORCE` and
  `COLORTERM` set

#### Scenario: Forcing disabled
- **WHEN** the command is captured with forcing disabled
- **THEN** none of the forcing variables are added to the environment

#### Scenario: The caller's environment survives
- **WHEN** the command is captured with forcing enabled
- **THEN** the caller's own environment — `PATH` among it — is still present