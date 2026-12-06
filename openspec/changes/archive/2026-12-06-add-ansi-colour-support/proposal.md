# Proposal

## Why

termshot renders captured output as plain monochrome text. When a command
emits ANSI colour codes — coloured text, and cells/characters carrying a
background colour as well as a text colour — the escape sequences land in
the page as raw control characters, and screenshots for docs and pull
requests lose all the colour that makes real terminal output readable.

## What Changes

- Parse ANSI SGR sequences in the captured stdout/stderr and render them
  as styled HTML: foreground and background colours (standard 16, 256-colour
  and 24-bit truecolour), plus bold, dim, italic, underline and inverse.
- Strip any other escape sequences (cursor movement, OSC, and the like) so
  no raw control characters ever reach the page.
- Word-wrap and the fixed flag columns keep working: wrapping is computed
  on the visible text, and the styling is carried across wrapped lines.
- New `--colour {on,off}` option (default `on`): when `on`, the command
  runs with colour-forcing environment (`FORCE_COLOR=1`,
  `CLICOLOR_FORCE=1`, `COLORTERM=truecolor`) so TTY-gated tools (`ls`,
  `git`, `pytest`, …) emit colour in the screenshot; when `off`, the
  command runs with the environment untouched. Codes already present in
  the output are rendered either way.
- New `demo colours` subcommand: a deterministic fixture that prints a
  representative spread of colours and styles, to exercise the feature
  end to end and give the README something to show.

Non-goals: colour-theme configuration; emulating cursor movement or
full-screen UIs (only SGR styling is honoured, everything else is stripped);
colour forcing beyond the three environment variables above.

## Capabilities

### New Capabilities

None — the work maps onto the existing capabilities.

### Modified Capabilities

- `terminal-rendering`: SGR colours and styles are rendered as styled HTML;
  unknown escape sequences are stripped; wrapping preserves the styling.
- `command-capture`: when colour forcing is on (the default) the command
  runs with the colour-forcing environment; when off, with the plain one.
- `termshot-cli`: a new `--colour {on,off}` option, parsed before the
  command, defaulting to `on`.
- `demo-cli`: a fourth subcommand, `colours`, printing deterministic
  styled output.

## Impact

- New module `src/termshot/ansi.py` (SGR parsing, the colour palette, the
  style model); changes to `render.py` (styled spans, style-aware
  wrapping), `capture.py` (environment forcing), `cli.py` (the option) and
  `demo.py` (the `colours` subcommand).
- Tests: a new `tests/test_ansi.py`, plus extensions to the render, CLI and
  demo tests.
- Docs: a README example. No new dependencies.