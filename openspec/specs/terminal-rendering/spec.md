# terminal-rendering Specification

## Purpose
How termshot turns the captured output into a styled HTML page: a dark
terminal window with macOS chrome, the command as a green prompt, the
output underneath, and — when the command wrote to stderr — a dimmed
stderr section.

## Requirements

### Requirement: The page carries the command
The page SHALL show the command as a green prompt line, and the command
(or the `--title` override) in the window title bar.

#### Scenario: The prompt and title come from the command
- **WHEN** the command is `demo hello Pete`
- **THEN** the page shows `$ demo hello Pete` and a title bar reading
  `demo hello Pete`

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
