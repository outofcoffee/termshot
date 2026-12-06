"""Parses ANSI escape sequences from captured output into styled runs.

Only SGR styling is honoured — foreground and background colours (standard
16, 256-colour and 24-bit truecolour) and bold, dim, italic, underline and
inverse. Every other escape sequence — cursor movement, OSC, and the like —
is stripped, so the page never shows raw control characters.
"""

import re
from dataclasses import dataclass, replace
from typing import NamedTuple

# An escape sequence: a CSI (parameters, intermediates, final byte), an OSC
# (terminated by BEL or ST), any other two-character escape, or a lone ESC.
_ESCAPE_RE = re.compile(
    r"\x1b\[[0-?]*[ -/]*[@-~]"
    r"|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)"
    r"|\x1b[@-Z\\-_]"
    r"|\x1b"
)

# The canonical xterm 16-colour palette: 0-7 normal, 8-15 bright.
PALETTE16 = (
    "#000000", "#cd0000", "#00cd00", "#cdcd00",
    "#0000ee", "#cd00cd", "#00cdcd", "#e5e5e5",
    "#7f7f7f", "#ff0000", "#00ff00", "#ffff00",
    "#5c5cff", "#ff00ff", "#00ffff", "#ffffff",
)


@dataclass(frozen=True)
class Style:
    """The SGR styling of a run of text.

    *fg* and *bg* are CSS colour strings, or None for the terminal's
    default colours.
    """

    fg: str | None = None
    bg: str | None = None
    bold: bool = False
    dim: bool = False
    italic: bool = False
    underline: bool = False
    inverse: bool = False


DEFAULT_STYLE = Style()


class Run(NamedTuple):
    """A span of text sharing one style."""

    text: str
    style: Style


def _clamp(value):
    return max(0, min(255, int(value)))


def _cube_level(value):
    """One 6x6x6 cube axis: 0 or the canonical 55 + 40 * level."""
    return 0 if value == 0 else 55 + 40 * value


def colour256(index):
    """The CSS colour of a 256-colour palette entry."""
    index = _clamp(index)
    if index < 16:
        return PALETTE16[index]
    if index < 232:
        i = index - 16
        r, g, b = i // 36, (i // 6) % 6, i % 6
        return "#%02x%02x%02x" % (
            _cube_level(r), _cube_level(g), _cube_level(b))
    grey = 8 + (index - 232) * 10
    return "#%02x%02x%02x" % (grey, grey, grey)


def truecolour(r, g, b):
    """The CSS colour of a 24-bit colour, components clamped to 0-255."""
    return "#%02x%02x%02x" % (_clamp(r), _clamp(g), _clamp(b))


def _tokens(params):
    """Split an SGR parameter string on ; and :, empty entries as 0."""
    out = []
    for part in params.split(";"):
        for token in part.split(":"):
            out.append(int(token) if token else 0)
    return out


def _apply_sgr(style, params):
    """Apply one SGR sequence's parameters to *style*, returning the new style."""
    tokens = _tokens(params)
    i = 0
    while i < len(tokens):
        code = tokens[i]
        i += 1
        if code == 0:
            style = DEFAULT_STYLE
        elif code == 1:
            style = replace(style, bold=True)
        elif code == 2:
            style = replace(style, dim=True)
        elif code == 3:
            style = replace(style, italic=True)
        elif code == 4:
            style = replace(style, underline=True)
        elif code == 7:
            style = replace(style, inverse=True)
        elif code == 22:
            style = replace(style, bold=False, dim=False)
        elif code == 23:
            style = replace(style, italic=False)
        elif code == 24:
            style = replace(style, underline=False)
        elif code == 27:
            style = replace(style, inverse=False)
        elif 30 <= code <= 37:
            style = replace(style, fg=PALETTE16[code - 30])
        elif code == 39:
            style = replace(style, fg=None)
        elif 40 <= code <= 47:
            style = replace(style, bg=PALETTE16[code - 40])
        elif code == 49:
            style = replace(style, bg=None)
        elif 90 <= code <= 97:
            style = replace(style, fg=PALETTE16[code - 90 + 8])
        elif 100 <= code <= 107:
            style = replace(style, bg=PALETTE16[code - 100 + 8])
        elif code in (38, 48):
            colour, i = _extended(tokens, i)
            style = replace(style, **{"fg" if code == 38 else "bg": colour})
        # anything else is ignored
    return style


def _extended(tokens, i):
    """Read a 38/48 extended colour's arguments; returns (css colour, index)."""
    if i >= len(tokens):
        return None, i
    kind = tokens[i]
    i += 1
    if kind == 5 and i < len(tokens):
        return colour256(tokens[i]), i + 1
    if kind == 2 and i + 2 < len(tokens):
        return truecolour(tokens[i], tokens[i + 1], tokens[i + 2]), i + 3
    return None, i


def parse(text):
    """Split *text* into styled runs, stripping every escape sequence.

    Adjacent runs sharing a style are merged. The result carries no control
    characters: SGR styling becomes a run's style, everything else is
    dropped.
    """
    runs = []
    style = DEFAULT_STYLE
    pos = 0
    for match in _ESCAPE_RE.finditer(text):
        chunk = text[pos:match.start()]
        if chunk:
            runs.append(Run(chunk, style))
        pos = match.end()
        sequence = match.group(0)
        if sequence.startswith("\x1b[") and sequence.endswith("m"):
            style = _apply_sgr(style, sequence[2:-1])
    tail = text[pos:]
    if tail:
        runs.append(Run(tail, style))
    return _merge(runs)


def _merge(runs):
    merged = []
    for text, style in runs:
        if merged and merged[-1].style == style:
            merged[-1] = Run(merged[-1].text + text, style)
        else:
            merged.append(Run(text, style))
    return merged