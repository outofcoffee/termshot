# AGENTS.md

Guidance for coding agents working in this repository.

## What this is

`termshot` renders a command's output as a terminal-styled screenshot — a
dark window with macOS chrome, the command as a green prompt, and the
captured output underneath. Built for documentation and pull requests:
real output, shown as a picture.

- `src/termshot/cli.py` — the command line: options before the command,
  exit-code propagation, errors that name the fix
- `src/termshot/capture.py` — runs the command with stdin closed and
  captures stdout/stderr
- `src/termshot/render.py` — the styled HTML page: escaped output,
  word-wrap with flag columns kept fixed, the stderr section
- `src/termshot/screenshot.py` — Playwright Chromium: the viewport sized
  to the content, device-scale PNG
- `src/termshot/demo.py` — the `demo` CLI, a deterministic,
  side-effect-free fixture that exercises termshot

## OpenSpec

OpenSpec must be used for any change that would affect a spec or change
existing behaviour, including features, bug fixes, and configuration
changes. Specs live under `openspec/specs/`, one directory per capability.
Specs and change archives must be kept in sync — before merging a change,
archive the approved OpenSpec change so the specifications under
`openspec/specs/` are updated.

## Conventions

- British spelling, lowercase imperative help, errors that name the fix
- `pip install -e .[test]`, then `.venv/bin/python -m pytest -q`
- The `demo` CLI is deterministic: no side effects, no real deployment
- Releases are cut with `since project release` (updates the changelog and
  creates the tag); pushing the tag publishes the GitHub release via the
  `Release` workflow
- Keep the CI badge honest — it reflects the current `main`
