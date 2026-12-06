# Spec Delta

## REMOVED Requirements

### Requirement: Three subcommands
**Reason**: The demo CLI gains a fourth subcommand, `colours`, which prints
a deterministic spread of ANSI colours and styles to exercise termshot's
colour rendering.
**Migration**: `hello`, `status` and `deploy` are unchanged; `colours` is
new.

## ADDED Requirements

### Requirement: Four subcommands
`demo` SHALL provide `hello`, `status`, `deploy` and `colours` subcommands.
`deploy` SHALL require `--project`; `hello` SHALL take an optional name
(default `world`); `status` SHALL print the demo status with no arguments;
`colours` SHALL print a fixed spread of ANSI SGR sequences — foreground and
background colours, 256-colour and truecolour samples, and bold, underline
and inverse text — whether or not stdout is a terminal.

#### Scenario: hello greets by name
- **WHEN** the user runs `demo hello Pete`
- **THEN** stdout is `hello, Pete!`

#### Scenario: hello defaults to world
- **WHEN** the user runs `demo hello`
- **THEN** stdout is `hello, world!`

#### Scenario: status prints the demo status
- **WHEN** the user runs `demo status`
- **THEN** stdout carries the project, state and uptime lines

#### Scenario: deploy requires --project
- **WHEN** the user runs `demo deploy`
- **THEN** the exit code is 2 and stderr names the missing `--project`

#### Scenario: colours prints styled output
- **WHEN** the user runs `demo colours`
- **THEN** stdout carries ANSI SGR sequences for foreground, background,
  256-colour and truecolour samples and text styles, and the exit code is 0