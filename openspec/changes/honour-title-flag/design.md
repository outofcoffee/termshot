# Design

## Context

See proposal.md — Why. Today `cli.main` computes `title = args.title if
args.title else command_text` but never passes it to `render_page(...)`, and
`render.render_page()` derives its own title from the command
unconditionally (`title = html.escape(command_text)`), then reuses that same
value for the footer's `cmd_short`. So the CLI's `title` is dead code and the
footer is coupled to the title. The `termshot-cli` and `terminal-rendering`
specs already describe the intended behaviour; this change makes the code
match them.

## Goals / Non-Goals

**Goals:**

- `--title` reaches the rendered page: the window title bar and the HTML
  `<title>` use it when given, and the command otherwise.
- The footer keeps showing the command, so a custom title never replaces the
  "what ran" information.
- With no `--title`, the rendered page is byte-identical to today's.

**Non-Goals:**

- No title themes, sources or per-section titles beyond the window title and
  `<title>`; no changes to the prompt line, the footer's tagline, or any other
  capability.

## Decisions

### 1. `render_page` owns the title default

`render_page` gains a `title=None` parameter and falls back to the command
when it is `None`:

```python
def render_page(command, output, width=1000, font_size=13, stderr="", title=None):
    command_text = " ".join(command)
    if title is None:
        title = command_text
    title = html.escape(title)
```

The CLI keeps its existing `title = args.title if args.title else command_text`
and passes it through, so `--title ""` (falsy) still falls back to the command
exactly as today, and a bare `render_page(...)` call in a test or another
caller keeps titling the window with the command. Alternative considered: move
the whole fallback into `render_page` and pass `args.title` raw — rejected, it
would change the empty-string behaviour and duplicate the "join the command"
logic the CLI already has.

### 2. The footer is decoupled from the title

The template's right-hand footer slot is fed `cmd_short`, which currently
reuses the title. It is now passed the escaped command explicitly:

```python
cmd_short=html.escape(command_text),
```

so the footer always names the command, whatever `--title` says. This is the
behaviour the issue asked to decide and the maintainer confirmed: keep the
command in the footer. Alternative considered: let the footer show the custom
title — rejected, it would drop the command from the page and contradict the
`cmd_short` name.

## Risks / Trade-offs

- [A future change re-couples the footer to the title] → the spec delta pins
  the footer to the command, and a render test asserts the footer keeps the
  command when `--title` is set.
- [An empty `--title` behaving unexpectedly] → the CLI's existing falsy check
  is kept, so `--title ""` falls back to the command as before; no behaviour
  change.

## Migration Plan

No data or config migration. Rollback is a revert of the commit.

## Open Questions

None.
