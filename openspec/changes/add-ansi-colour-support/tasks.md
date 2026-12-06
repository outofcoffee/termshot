# Tasks

## 1. ANSI parsing (`src/termshot/ansi.py`)

- [ ] 1.1 Write the escape tokenizer and SGR state machine (16/256/truecolour
  foregrounds and backgrounds, bold/dim/italic/underline/inverse and their
  off-codes, reset, unknown parameters ignored, non-SGR sequences stripped,
  adjacent equal-styled runs merged); verify with a new `tests/test_ansi.py`
  covering each case, including that no control characters survive `parse`
- [ ] 1.2 Add the colour palette and CSS resolution (xterm 16, the 256-cube
  plus greyscale ramp, truecolour `#rrggbb`, components clamped to 0–255);
  verify with palette tests in `tests/test_ansi.py`, including that raw
  input can never produce CSS beyond the palette or clamped RGB values

## 2. Style-aware rendering (`src/termshot/render.py`)

- [ ] 2.1 Refactor wrapping onto styled tokens, keeping `wrap_lines(text,
  fit)` working as a plain-text wrapper over the same machinery; verify the
  existing wrapping tests pass unchanged and new tests show a long coloured
  line wrapping with every piece keeping its colour
- [ ] 2.2 Keep the flag-column rule correct for styled lines by matching the
  flag regex on the joined plain text and mapping offsets back to tokens;
  verify with a test where a coloured flag line wraps with its flag column
  fixed and its colour intact
- [ ] 2.3 Render styled spans in `render_page` for stdout and stderr —
  grouped equal-style tokens, HTML-escaped text, inverse swapping fg/bg,
  default styles falling back to the page theme; verify with new tests:
  foreground and background spans appear, markup inside coloured output stays
  escaped, and a reset returns text to the default colours

## 3. Capture and CLI

- [ ] 3.1 Add `force_colour` to `capture.run` (default `True`), setting
  `FORCE_COLOR=1`, `CLICOLOR_FORCE=1` and `COLORTERM=truecolor` on top of
  `os.environ` when on and passing the environment through untouched when
  off; verify with tests that run a real subprocess printing its environment
  — forcing on sets the three variables, off adds none, and `PATH` survives
- [ ] 3.2 Add `--colour {on,off}` (default `on`) to the CLI and wire it into
  the capture; verify with parser tests (the default is `on`, the option is
  taken before the command), a `main` test that `--colour off` reaches the
  command without the forcing variables, and an invalid value exiting 2
- [ ] 3.3 Document `--colour` in the README's usage section; verify the
  documented example matches `termshot --help` output

## 4. The `demo colours` fixture

- [ ] 4.1 Add the `colours` subcommand printing the fixed spread of SGR
  sequences (16 foregrounds, brights, a 256-colour sample, a truecolour
  sample, a highlighted cell, bold/underline/inverse, a reset); verify with
  `tests/test_demo.py`: exit code 0, stdout carries the sequence families,
  and two runs are byte-identical

## 5. Integration and docs

- [ ] 5.1 Add an end-to-end test running `termshot` over `demo colours` with
  the fake-screenshot harness; verify the rendered page carries styled spans
  for the foreground and background samples and contains no control
  characters
- [ ] 5.2 Add a colour example to the README (screenshot of `demo colours`
  when a browser is available, with the xterm-palette note); verify by
  running `termshot --out … demo colours` and inspecting the PNG
- [ ] 5.3 Run the full suite and the spec validation; verify
  `.venv/bin/python -m pytest -q` passes and `openspec validate
  add-ansi-colour-support --strict` reports no errors