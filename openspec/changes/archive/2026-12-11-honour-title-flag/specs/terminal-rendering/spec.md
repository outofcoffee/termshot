# Spec Delta

## MODIFIED Requirements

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
