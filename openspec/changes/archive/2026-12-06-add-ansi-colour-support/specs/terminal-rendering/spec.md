# Spec Delta

## ADDED Requirements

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