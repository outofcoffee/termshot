# Tasks

## 1. Renderer title handling (`src/termshot/render.py`)

- [x] 1.1 Add a `title=None` parameter to `render_page`: when it is `None`
  fall back to the joined command, HTML-escape the result, and pass the
  escaped command separately as `cmd_short` so the footer keeps the command.
  Update the docstring. Verify with new `tests/test_render.py` tests: an
  explicit `title` reaches `<title>` and the title bar while the footer still
  shows the command, and with no `title` the command titles the page as
  before.

## 2. CLI wiring (`src/termshot/cli.py`)

- [x] 2.1 Pass the parsed `--title` value through to `render_page(...)` so the
  computed `title` is no longer dead code. Verify with a new `tests/test_cli.py`
  test using the fake-screenshot harness: `main(["--title", "before", ...])`
  renders a page whose title bar and `<title>` read `before` while the prompt
  and footer still show the command.

## 3. Integration

- [x] 3.1 Run the full suite and the spec validation. Verify
  `.venv/bin/python -m pytest -q` passes and `openspec validate
  honour-title-flag --strict` reports no errors.

## Workflow follow-up

- Archive the change once the PR is approved, so the main
  `openspec/specs/terminal-rendering` spec is updated and the change moves to
  `openspec/changes/archive/` (per AGENTS.md, before merging).
- Verify the archived result: the main `terminal-rendering` spec carries the
  updated "The page carries the command" requirement.
