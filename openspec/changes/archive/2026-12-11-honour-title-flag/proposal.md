# Proposal

## Why

`termshot --title` is parsed and its value computed in `cli.main`, but it
never reaches the rendered page: `main` computes a `title` and then calls
`render_page(...)` without passing it, and `render_page()` derives the title
itself from the command unconditionally. Every screenshot's window title bar
and HTML `<title>` therefore reads the command, whatever `--title` says. The
`termshot-cli` spec already promises that `--title` overrides the window
title, so this is a case of the implementation not matching the spec — and the
README already shows `termshot --title "before" demo status` as an example.

## What Changes

- `render_page()` gains a `title=None` parameter. When given, the window
  title bar and the page `<title>` use it; when absent, they fall back to the
  command, as the flag's help already says.
- `cli.main` passes the parsed `--title` value through to `render_page()`, so
  the computed `title` is no longer dead code.
- The footer keeps showing the command: `render_page()` passes `cmd_short`
  (the command) separately from the title, so a custom title does not replace
  the command in the footer's right-hand slot.
- No breaking change: with no `--title`, the rendered page is byte-identical
  to today's.

## Capabilities

### New Capabilities

None — the work maps onto the existing capabilities.

### Modified Capabilities

- `terminal-rendering`: the "The page carries the command" requirement becomes
  explicit that the `--title` override applies to the window title bar and the
  page `<title>` only, while the prompt line and the footer always show the
  command; a scenario for the explicit title is added. (The `termshot-cli`
  requirement "The window title defaults to the command" already specifies that
  `--title` overrides it, so no requirement changes there — the fix is making
  the implementation conform.)

## Impact

- `src/termshot/render.py`: `render_page()` signature and title handling.
- `src/termshot/cli.py`: pass `title` through to `render_page()`.
- Tests: `tests/test_render.py` (an explicit title reaches the title bar and
  `<title>`; the footer keeps the command), and `tests/test_cli.py`
  (end-to-end `--title`).
- Docs: none needed — the README and the `--title` help already describe the
  intended behaviour. No new dependencies.
