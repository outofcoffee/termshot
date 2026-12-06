# command-capture Specification

## Purpose
How termshot runs the command it is given and captures what it produces:
stdin closed, stdout and stderr captured as text, and nothing raising for
a non-zero exit.

## Requirements

### Requirement: stdin is always closed
The command SHALL run with stdin closed, so it can never block on input.

#### Scenario: A command that reads stdin
- **WHEN** the command tries to read from stdin
- **THEN** it does not block, and termshot still completes

### Requirement: stdout and stderr are captured as text
`termshot` SHALL capture the command's stdout and stderr as text and return
them alongside the exit code. Output that is not valid UTF-8 SHALL be
replaced, never rejected.

#### Scenario: Undecodable output
- **WHEN** the command prints bytes that are not valid UTF-8
- **THEN** the capture returns text with the undecodable bytes replaced

### Requirement: A non-zero exit is not an exception
The command SHALL run with `check=False`: a non-zero exit code is data,
returned alongside the output, not raised.

#### Scenario: A failing command
- **WHEN** the command exits with code 3
- **THEN** the capture returns `(3, stdout, stderr)` without raising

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
