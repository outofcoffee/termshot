# demo-cli Specification

## Purpose
The `demo` CLI shipped with the termshot repo: a small, deterministic,
side-effect-free CLI that stands in for any real command line tool and
exercises termshot the way a real tool would.

## Requirements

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

### Requirement: Deterministic output
The output of every subcommand SHALL be deterministic — the same invocation
produces the same stdout.

#### Scenario: Same invocation, same output
- **WHEN** the user runs `demo hello Pete` twice
- **THEN** both outputs are identical

### Requirement: Verbose output is additive
`--verbose` SHALL add extra lines to the output, never change the
base output.

#### Scenario: verbose status
- **WHEN** the user runs `demo --verbose status`
- **THEN** stdout carries the base status lines plus the engine line

### Requirement: Deploy reports the health check
`deploy` SHALL report the health check result — `ok`, or `skipped` when
`--skip-health-check` is passed.

#### Scenario: Health check skipped
- **WHEN** the user runs `demo deploy --project demo --skip-health-check`
- **THEN** stdout carries `health:  skipped (--skip-health-check)`

#### Scenario: Health check run
- **WHEN** the user runs `demo deploy --project demo`
- **THEN** stdout carries `health:  ok`

### Requirement: No side effects
Every subcommand SHALL be a pure printer — it SHALL NOT deploy anything,
write files, or touch the network.

#### Scenario: A demo deploy is not a deployment
- **WHEN** the user runs `demo deploy --project demo`
- **THEN** nothing is created, deployed or written anywhere
