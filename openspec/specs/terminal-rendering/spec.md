# terminal-rendering Specification

## Purpose
How termshot turns the captured output into a styled HTML page: a dark
terminal window with macOS chrome, the command as a green prompt, the
output underneath, and — when the command wrote to stderr — a dimmed
stderr section.

## Requirements

### Requirement: The page carries the command
The page SHALL show the command as a green prompt line, and the command
(or the `--title` override) in the window title bar. The `--title` override
SHALL apply to the window title bar and the page `<title>` only; the prompt
line and the footer SHALL always show the command.

#### Scenario: The prompt and title come from the command
- **WHEN** the command is `demo hello Pete`
- **THEN** the page shows `$ demo hello Pete` and a title bar reading
  `demo hello Pete`

#### Scenario: An explicit title overrides the window title only
- **WHEN** the user runs `termshot --title "before" demo status`
- **THEN** the title bar and the page `<title>` read `before`, while the
  prompt line and the footer still show `demo status`

### Requirement: Output is HTML-escaped
The page SHALL escape the captured output, so nothing in a command's
output can inject markup into the page.

#### Scenario: Output containing markup
- **WHEN** the output contains `<script>` or `&`
- **THEN** the page renders the literal text, not the markup

### Requirement: Lines wrap at the terminal width
Lines longer than the terminal width SHALL be word-wrapped, never
hard-cut.

#### Scenario: A long line
- **WHEN** a line exceeds the width
- **THEN** it wraps at word boundaries and no line exceeds the width

### Requirement: Flag columns stay fixed
A line with a flag column — `--flag type  description` — SHALL keep its
flag column and padding in place; only the description text wraps,
aligned under the description column.

#### Scenario: A long flag line
- **WHEN** a flag line exceeds the width
- **THEN** the flag column is unchanged and the description wraps beneath it

### Requirement: stderr is a dimmed section
When the command wrote to stderr, the page SHALL render a `— stderr —`
separator and the stderr content in a dimmed colour, under the output.
When stderr is empty, no stderr section appears.

#### Scenario: A command that writes stderr
- **WHEN** the command writes to stderr
- **THEN** the page shows the separator and the stderr in a dimmed colour

#### Scenario: A command with empty stderr
- **WHEN** the command writes nothing to stderr
- **THEN** the page shows no stderr section

### Requirement: Width and font size are configurable
The page SHALL render at the given width and font size, and the character
budget SHALL be derived from both, so a wider page fits more characters.

#### Scenario: A wider page
- **WHEN** the width is 1400
- **THEN** the page is 1400 pixels wide and fits more characters per line

### Requirement: SGR colours and styles are rendered
The page SHALL render ANSI SGR sequences in the captured output as styled
text: foreground and background colours — standard 16, 256-colour and
24-bit truecolour — and bold, dim, italic, underline and inverse. The text
stays HTML-escaped, and colours SHALL be emitted only from the known
palette or from integer RGB values, never from raw input.

#### Scenario: Coloured text
- **WHEN** the output contains a red foreground sequence around text
- **THEN** that text appears in red on the page

#### Scenario: Background colour on text
- **WHEN** the output sets a background colour as well as a text colour
- **THEN** the text appears with that background colour behind it

#### Scenario: 256-colour and truecolour
- **WHEN** the output uses the `38;5;n` or `38;2;r;g;b` forms, or the
  `48;...` background equivalents
- **THEN** the page shows the corresponding colour

#### Scenario: Text styles
- **WHEN** the output sets bold, dim, italic, underline or inverse
- **THEN** the page renders the text with that style applied

#### Scenario: Reset
- **WHEN** the output resets after a colour
- **THEN** subsequent text returns to the page's default colours

#### Scenario: Markup inside coloured output stays escaped
- **WHEN** coloured output contains `<script>`
- **THEN** the page renders the literal text, not the markup

### Requirement: Unknown escape sequences are stripped
Escape sequences that are not SGR styling — cursor movement, OSC, and the
like — SHALL be stripped from the captured output, so the page never shows
raw control characters.

#### Scenario: A cursor movement code
- **WHEN** the output contains a cursor movement sequence
- **THEN** the page shows only the visible text

#### Scenario: An OSC sequence
- **WHEN** the output contains an OSC sequence
- **THEN** the sequence does not appear on the page

### Requirement: Wrapping preserves styling
Lines SHALL wrap on the visible text — word-wrap and fixed flag columns as
before — and the styling SHALL be carried across the wrapped lines.

#### Scenario: A long coloured line
- **WHEN** a coloured line exceeds the width
- **THEN** it wraps at word boundaries and every wrapped piece keeps its colour

#### Scenario: A coloured flag line
- **WHEN** a flag line with a coloured flag exceeds the width
- **THEN** the flag column stays fixed and the flag keeps its colour
