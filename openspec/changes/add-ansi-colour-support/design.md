# Design

## Context

See proposal.md — Why. Today `capture.run` returns the command's stdout and
stderr as plain text, and `render.render_page` HTML-escapes it wholesale, so
any ANSI escape sequences a command emits reach the page as raw control
characters. `render.wrap_lines` is a plain-string word-wrapper with the
fixed-flag-column rule. The page has a fixed dark theme: default text
`#d6d9e5` on `#1e1f2b`, stderr in amber.

## Goals / Non-Goals

**Goals:**

- One parsing pass turns captured text into styled runs; rendering escapes
  each run and emits spans — escaping is never weakened by styling.
- The existing wrapping behaviour (word-wrap, fixed flag columns) is
  unchanged for plain text and stays correct for styled text.
- Colours are safe by construction: CSS is generated only from the known
  palette and clamped integer RGB values, never from raw input.
- Forcing colour is the default, and `--colour off` is a clean escape hatch.

**Non-Goals:**

- No cursor movement, screen scraping or full-screen UI emulation — anything
  that is not SGR styling is stripped, not honoured.
- No theme configuration or palette overrides.
- No fidelity beyond SGR: no hyperlinks (OSC 8), no title sets (OSC 0-2).

## Decisions

### 1. A new `src/termshot/ansi.py` module

- **Tokenizer**: one regex pass matching CSI (`\x1b[` … final byte), OSC
  (`\x1b]` … BEL/ST) and other two-character escapes. Only SGR (`…m`)
  sequences are honoured; everything else is dropped. Splitting the text
  into literal chunks and sequences keeps the state machine simple.
- **SGR state machine**: parameters split on `;` (and `:` for extended
  colour sub-parameters). Handles `0` (reset), styles `1` bold, `2` dim,
  `3` italic, `4` underline, `7` inverse and their off-codes `22`, `23`,
  `24`, `27`; foregrounds `30–37`, `90–97`, `39`; backgrounds `40–47`,
  `100–107`, `49`; extended `38;5;n`, `38;2;r;g;b` and the `48;…`
  equivalents. Unknown parameters are ignored, never fatal.
- **Style model**: a frozen dataclass (fg, bg, bold, dim, italic,
  underline, inverse) where fg/bg are `None` or a resolved CSS colour
  string. Colours are resolved to CSS at parse time — the palette lookup
  happens once, and rendering stays trivial. Alternative considered: keep
  symbolic colours and resolve at render time — rejected, it adds a second
  mapping point for no benefit.
- **Palette**: the canonical xterm 16-colour palette (reads well on the
  page's dark theme); 256-colour via the standard 6×6×6 cube plus the
  greyscale ramp; truecolour as `#rrggbb`. Every component is clamped to
  0–255, so no input can inject CSS.
- **API**: `parse(text) -> list[Run]`, where a Run is `(text, style)`;
  adjacent runs with equal styles are merged.

### 2. Style-aware wrapping in `render.py`

- Each logical line is tokenised from its runs into word and whitespace
  tokens carrying their style. The existing wrap algorithm (word-wrap with
  the 6-space continuation indent, and the flag-column rule) runs over the
  tokens' visible text: the flag regex is matched against the line's joined
  plain text, and match offsets map back to token boundaries by prefix sum.
  Wrapped lines are lists of tokens; continuation indents are plain.
- `wrap_lines(text, fit)` keeps its signature as a thin plain-text wrapper
  over the same token machinery, so existing tests and callers are
  unaffected. `render_page` always goes through the styled path — parsing
  plain text yields one default-styled run.
- Alternative considered: wrap the plain text first, then replay SGR state
  at character offsets to re-apply styles to the wrapped lines — rejected:
  remapping style state across wrap points is fiddly and error-prone,
  while token wrapping reuses the proven algorithm directly.

### 3. Rendering styled HTML in `render_page`

- stdout and stderr are both parsed (a command may colour its stderr).
- Each output line's tokens are grouped into spans of equal style; every
  token's text is HTML-escaped, and only styled runs are wrapped in
  `<span style="color:…;background-color:…;font-weight:…;…">`. Inverse
  swaps fg/bg when the style is applied. Default fg/bg fall back to the
  page theme colours.
- The stderr section keeps its amber separator; individual codes inside
  stderr are honoured over it.

### 4. Environment forcing in `capture.run`

- `run(command, force_colour=True)`: when forcing, the child environment
  is `os.environ` plus `FORCE_COLOR=1`, `CLICOLOR_FORCE=1`,
  `COLORTERM=truecolor` — set unconditionally, because "force" means
  force. When off, `os.environ` passes through untouched.
- Alternative considered: set only when not already present — rejected: a
  stale `FORCE_COLOR=0` in the caller's shell would silently disable the
  feature; `--colour off` is the explicit escape hatch instead.

### 5. CLI option in `cli.py`

- `--colour` with `choices=("on", "off")`, `default="on"`, lowercase
  imperative help. British spelling only — no `--color` alias, consistent
  with the project's conventions.

### 6. The `demo colours` subcommand

- Prints a fixed set of lines: the 16 foreground colours, bright
  foregrounds, a 256-colour sample, a truecolour sample, a highlighted
  cell (background plus text colour), bold/underline/inverse examples, and
  a reset. It always emits the sequences — it is a fixture, and its output
  stays deterministic either way.

## Risks / Trade-offs

- [Forcing overrides an explicit `FORCE_COLOR=0` in the caller's shell] →
  `--colour off` is documented in the option's help and the README.
- [Style-aware wrapping is the riskiest part] → the token machinery reuses
  the existing, tested plain algorithm; tests cover long coloured lines and
  coloured flag columns explicitly.
- [256-colour rendering differs from the viewer's terminal palette] → the
  canonical xterm palette is used and the README says so; exact hex in,
  exact hex out for truecolour.
- [Commands whose output is mostly cursor movement (progress bars) show
  only the visible text] → accepted and stated as a non-goal; stripped is
  strictly better than raw control characters.
- [Escapes inside the captured output could confuse naive readers of the
  HTML] → runs are merged and escapes are stripped by `ansi.parse`, so the
  page contains no control characters at all.

## Migration Plan

Purely additive behaviour plus one new option defaulting to the current
behaviour's intent; no data or config migration. Rollback is a revert.

## Open Questions

None.