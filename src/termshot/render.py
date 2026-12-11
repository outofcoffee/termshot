"""Renders a command's output as a terminal-styled HTML page."""

import html
import re
from collections import namedtuple

from .ansi import DEFAULT_STYLE, parse

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #14151d;
    background-image: radial-gradient(1200px 600px at 50% -10%, #20222f 0%, #14151d 70%);
    font-family: "SF Mono", "Menlo", "Consolas", "DejaVu Sans Mono", monospace;
    display: flex; justify-content: center;
    padding: 56px 20px;
  }}
  .term {{
    width: {width}px; max-width: 100%;
    background: #1e1f2b;
    border: 1px solid #313244;
    border-radius: 14px;
    box-shadow: 0 30px 80px rgba(0,0,0,0.55), 0 4px 16px rgba(0,0,0,0.4);
    overflow: hidden;
  }}
  .titlebar {{
    display: flex; align-items: center; gap: 10px;
    background: #262737;
    border-bottom: 1px solid #313244;
    padding: 12px 16px;
  }}
  .dot {{ width: 12px; height: 12px; border-radius: 50%; }}
  .red {{ background: #f26d6d; }} .yellow {{ background: #e5c07b; }} .green {{ background: #98c379; }}
  .title {{ margin-left: 8px; font-size: 12.5px; color: #a9b0c8; letter-spacing: 0.02em; }}
  .body {{ padding: 26px 28px 30px; }}
  .prompt {{ color: #98c379; font-size: {prompt_size}px; margin-bottom: 18px; }}
  .prompt .dollar {{ color: #6b7bb3; margin-right: 10px; user-select: none; }}
  pre {{
    color: #d6d9e5;
    font-size: {font_size}px; line-height: 1.6;
    white-space: pre; word-wrap: normal;
    tab-size: 2;
  }}
  .stderr {{ color: #e0a050; }}
  .sep {{ color: #5c6376; }}
  .foot {{
    margin-top: 20px; padding-top: 16px;
    border-top: 1px solid #313244;
    color: #5c6376; font-size: 11.5px; letter-spacing: 0.03em;
    display: flex; justify-content: space-between; gap: 12px;
  }}
  .foot span {{
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  }}
</style>
</head>
<body>
  <div class="term">
    <div class="titlebar">
      <span class="dot red"></span><span class="dot yellow"></span><span class="dot green"></span>
      <span class="title">{title}</span>
    </div>
    <div class="body">
      <div class="prompt"><span class="dollar">$</span>{cmd_escaped}</div>
      <pre>{content}</pre>
      <div class="foot"><span>termshot — real output, this run</span><span>{cmd_short}</span></div>
    </div>
  </div>
</body>
</html>
"""

# The page's default terminal colours, used where the output sets none.
DEFAULT_FG = "#d6d9e5"
DEFAULT_BG = "#1e1f2b"

_FLAG_RE = re.compile(r'^(\s*--[^\s]+(?:\s+[a-z0-9_\|\[\]=]+)?)(\s+)(.*)$')
_WORD_RE = re.compile(r"\S+")

# A piece of an output line: content taken from the line at *start*, or plain
# inserted text such as a continuation indent (*start* None).
_Seg = namedtuple("_Seg", "text start")


def fit_for(width, font_size):
    """The number of characters that fit the body at the given width/font."""
    return max(40, int((width - 56) / (font_size * 0.6)))


def _words(text, offset=0):
    """The (start, end) offset of each word in *text*."""
    return [(m.start() + offset, m.end() + offset) for m in _WORD_RE.finditer(text)]


def _wrap_spans(line, fit):
    """Word-wrap the plain *line*, keeping flag columns fixed.

    Returns the wrapped lines as lists of _Seg. Content segments carry the
    offset they came from, so styling can be clipped back onto them;
    indents are plain insertions. Lines longer than *fit* wrap at word
    boundaries; a line with a flag column keeps its flag column and padding
    in place, and only the description text wraps, aligned under it.
    """
    if len(line) <= fit:
        return [[_Seg(line, 0)]]
    m = _FLAG_RE.match(line)
    if m:
        return _wrap_flag_line(line, fit, m)
    return _wrap_prose(line, fit)


def _wrap_prose(line, fit):
    words = _words(line)
    if not words:
        # A whitespace-only line has no word boundaries to wrap at.
        return [[_Seg(line, 0)]]
    out = []
    start = 0  # the first line keeps its leading whitespace
    end = words[0][1]
    indent = ""
    for ws, we in words[1:]:
        if len(indent) + (we - start) <= fit:
            end = we
        else:
            out.append(_content_line(line, indent, start, end))
            indent = " " * 6
            start = ws
            end = we
    out.append(_content_line(line, indent, start, end))
    return out


def _wrap_flag_line(line, fit, m):
    flag_part, pad, desc = m.group(1), m.group(2), m.group(3)
    desc_col = len(flag_part) + len(pad)
    words = _words(desc, desc_col)
    out = []
    # The first line: the flag column, then as many description words as fit.
    placed = 0
    placed_end = desc_col
    for ws, we in words:
        if we <= fit:
            placed += 1
            placed_end = we
        else:
            break
    first = [_Seg(line[:desc_col], 0)]
    if placed:
        first.append(_Seg(line[desc_col:placed_end], desc_col))
    out.append(first)
    # The continuation lines, aligned under the description column.
    current = []
    for ws, we in words[placed:]:
        if current:
            fits = desc_col + (we - current[0][0]) <= fit
        else:
            fits = desc_col + (we - ws) <= fit
        if fits:
            current.append((ws, we))
        else:
            if current:
                out.append(_content_line(line, " " * desc_col,
                                         current[0][0], current[-1][1]))
            else:
                out.append([_Seg(" " * desc_col, None)])
            current = [(ws, we)]
    if current:
        out.append(_content_line(line, " " * desc_col,
                                 current[0][0], current[-1][1]))
    return out


def _content_line(line, indent, start, end):
    segs = []
    if indent:
        segs.append(_Seg(indent, None))
    segs.append(_Seg(line[start:end], start))
    return segs


def _clip(runs, start, end):
    """Clip styled runs to the [start, end) offsets of one line."""
    out = []
    pos = 0
    for text, style in runs:
        a, b = max(pos, start), min(pos + len(text), end)
        if a < b:
            out.append((text[a - pos:b - pos], style))
        pos += len(text)
        if pos >= end:
            break
    return out


def wrap_runs(runs, fit):
    """Word-wrap styled *runs* into lines of (text, style) pairs.

    A pair's style is None for plain inserted text (a continuation indent).
    Wrapping is computed on the visible text and the styling is clipped back
    onto each wrapped piece, so colours carry across the wrap.
    """
    plain = "".join(run.text for run in runs)
    parts = plain.split("\n")
    if len(parts) > 1 and parts[-1] == "":
        parts.pop()  # a trailing newline does not add an empty line
    lines = []
    offset = 0
    for part in parts:
        line_runs = _clip(runs, offset, offset + len(part))
        for segs in _wrap_spans(part, fit):
            pairs = []
            for text, start in segs:
                if start is None:
                    pairs.append((text, None))
                else:
                    pairs.extend(_clip(line_runs, start, start + len(text)))
            lines.append(pairs)
        offset += len(part) + 1
    return lines


def wrap_lines(text, fit):
    """Word-wrap plain *text*, keeping flag columns fixed."""
    return ["".join(t for t, _ in pairs)
            for pairs in wrap_runs(parse(text), fit)]


def style_css(style):
    """The inline CSS for a style, or None when it matches the page defaults."""
    if style is None or style == DEFAULT_STYLE:
        return None
    fg = style.fg or DEFAULT_FG
    bg = style.bg or DEFAULT_BG
    if style.inverse:
        fg, bg = bg, fg
    css = ["color:%s" % fg, "background-color:%s" % bg]
    if style.bold:
        css.append("font-weight:700")
    if style.dim:
        css.append("opacity:0.6")
    if style.italic:
        css.append("font-style:italic")
    if style.underline:
        css.append("text-decoration:underline")
    return ";".join(css)


def _span(escaped_text, style):
    css = style_css(style)
    if css is None:
        return escaped_text
    return '<span style="%s">%s</span>' % (css, escaped_text)


def _lines_html(lines):
    """The HTML for wrapped lines of (text, style) pairs, escaped."""
    rendered = []
    for pairs in lines:
        parts = []
        buf = []
        buf_style = None
        for text, style in pairs:
            if style != buf_style:
                if buf:
                    parts.append(_span(html.escape("".join(buf)), buf_style))
                buf = [text]
                buf_style = style
            else:
                buf.append(text)
        if buf:
            parts.append(_span(html.escape("".join(buf)), buf_style))
        rendered.append("".join(parts))
    return "\n".join(rendered)


def render_page(command, output, width=1000, font_size=13, stderr="", title=None):
    """Return the HTML page for *output* of the given *command*.

    *command* is the argv list; *output* is the captured stdout; *stderr* is
    appended as a dimmed section when non-empty. ANSI SGR styling in either
    is rendered as colours and text styles; any other escape sequence is
    stripped. *title* overrides the window title bar and the page <title>,
    defaulting to the command; the footer always shows the command.
    """
    command_text = " ".join(command)
    if title is None:
        title = command_text
    title = html.escape(title)
    fit = fit_for(width, font_size)
    content = _lines_html(wrap_runs(parse(output.rstrip("\n")), fit))
    stderr = stderr.rstrip("\n")
    stderr_html = ""
    if stderr:
        stderr_content = _lines_html(wrap_runs(parse(stderr), fit))
        stderr_html = (
            '\n<span class="sep">— stderr —</span>\n'
            '<span class="stderr">' + stderr_content + "</span>"
        )
    page = TEMPLATE.format(
        title=title,
        width=width,
        font_size=font_size,
        prompt_size=font_size + 1,
        cmd_escaped=html.escape(command_text),
        content=content + stderr_html,
        cmd_short=html.escape(command_text),
    )
    return page