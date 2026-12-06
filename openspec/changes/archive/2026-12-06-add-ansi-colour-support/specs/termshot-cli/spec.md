# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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