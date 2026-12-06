# termshot-cli Specification

## Purpose
The termshot command line: how it parses its arguments, what it writes to
which stream, and how it reports failure. It is the tool's front door — every
other capability is reached through it.

## Requirements

### Requirement: Options come before the command
`termshot` SHALL parse its own options — `--out`, `--title`, `--width`,
`--font-size`, `--colour` and `--version` — before the command. Everything
from the first positional argument onwards SHALL be taken as the command,
exactly as given, so a command whose own flags look like options is still
run. A `--` separator SHALL be accepted and stripped before the command
runs.

#### Scenario: The command's own flags survive
- **WHEN** the user runs `termshot --out shot.png demo hello Pete --verbose`
- **THEN** the command is `demo hello Pete --verbose`

#### Scenario: A separator is stripped
- **WHEN** the user runs `termshot -- demo hello`
- **THEN** the command is `demo hello`

### Requirement: The command is run, never invented
`termshot` SHALL run the command it is given and report what the command
did — the captured output and the command's exit code — never a fabricated
result.

#### Scenario: Output comes from the command
- **WHEN** the command prints to stdout
- **THEN** that output is rendered, and nothing else is

### Requirement: No command is a usage error
When no command is given, `termshot` SHALL print a usage error to stderr
that names the fix (the usage line, and an example), and exit with code 2.

#### Scenario: No command given
- **WHEN** the user runs `termshot`
- **THEN** stderr names the usage, and the exit code is 2

### Requirement: A directory as --out is rejected
When `--out` points at a directory, `termshot` SHALL print an error to
stderr naming the fix, and exit with code 2.

#### Scenario: A directory as --out
- **WHEN** the user runs `termshot --out . demo hello`
- **THEN** stderr names the problem and the fix, and the exit code is 2

### Requirement: The command's exit code is propagated
`termshot` SHALL exit with the command's own exit code, so it composes with
scripts — and the screenshot is written either way.

#### Scenario: A failing command
- **WHEN** the command exits with code 3
- **THEN** the screenshot is written and `termshot` exits with code 3

### Requirement: A screenshot failure is a clean error
When the screenshot cannot be taken — Playwright missing, the browser
missing or failing — `termshot` SHALL print an error to stderr naming the
fix, and exit with code 1.

#### Scenario: Playwright missing
- **WHEN** Playwright is not installed
- **THEN** stderr names the fix (`pip install playwright && playwright install chromium`) and the exit code is 1

### Requirement: The window title defaults to the command
When no `--title` is given, the window title SHALL be the command itself;
`--title` overrides it.

#### Scenario: Default title
- **WHEN** the user runs `termshot demo status`
- **THEN** the window title is `demo status`

#### Scenario: An explicit title
- **WHEN** the user runs `termshot --title "before" demo status`
- **THEN** the window title is `before`

### Requirement: Colour forcing is configurable
`termshot` SHALL accept `--colour {on,off}`, defaulting to `on`. With `on`,
the command runs with colour forced, as command-capture defines it; with
`off`, the command runs with the environment untouched. Colour codes
already present in the captured output are rendered either way.

#### Scenario: The default
- **WHEN** the user runs `termshot demo hello`
- **THEN** colour forcing is on

#### Scenario: Forcing off
- **WHEN** the user runs `termshot --colour off env`
- **THEN** the command runs without the forcing variables

#### Scenario: An invalid value
- **WHEN** the user runs `termshot --colour maybe demo hello`
- **THEN** the exit code is 2 and the error names the valid values
