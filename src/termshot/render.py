"""Renders a command's output as a terminal-styled HTML page."""

import html
import re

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


def fit_for(width, font_size):
    """The number of characters that fit the body at the given width/font."""
    return max(40, int((width - 56) / (font_size * 0.6)))


def wrap_lines(text, fit):
    """Word-wrap lines longer than *fit*, keeping flag columns fixed.

    Flag lines ('  --flag type  description') keep their flag column and its
    padding put; only the description text wraps, aligned under it. Other lines
    wrap plainly.
    """
    out = []
    for line in text.splitlines():
        if len(line) <= fit:
            out.append(line)
            continue
        m = re.match(r'^(\s*--[^\s]+(?:\s+[a-z0-9_\|\[\]=]+)?)(\s+)(.*)$', line)
        if not m:
            lead = line[:len(line) - len(line.lstrip())]
            words = line.split()
            cur = lead + words[0]
            for w in words[1:]:
                if len(cur) + 1 + len(w) <= fit:
                    cur += ' ' + w
                else:
                    out.append(cur)
                    cur = ' ' * 6 + w
            out.append(cur)
            continue
        flag_part, pad, desc = m.group(1), m.group(2), m.group(3)
        desc_col = len(flag_part) + len(pad)
        words = desc.split()
        cur = ''
        for w in words:
            cand = (cur + ' ' + w) if cur else w
            if len(cand) <= fit - desc_col:
                cur = cand
            else:
                break
        out.append(flag_part + pad + cur)
        rest = words[len(cur.split()):] if cur else words
        cur = ''
        for w in rest:
            cand = (cur + ' ' + w) if cur else w
            if len(cand) <= fit - desc_col:
                cur = cand
            else:
                out.append(' ' * desc_col + cur)
                cur = w
        if cur:
            out.append(' ' * desc_col + cur)
    return out


def render_page(command, output, width=1000, font_size=13, stderr=""):
    """Return the HTML page for *output* of the given *command*.

    *command* is the argv list; *output* is the captured stdout; *stderr* is
    appended as a dimmed section when non-empty.
    """
    command_text = " ".join(command)
    title = html.escape(command_text)
    body = output.rstrip("\n")
    content = "\n".join(wrap_lines(body, fit_for(width, font_size)))
    stderr = stderr.rstrip("\n")
    stderr_html = ""
    if stderr:
        stderr_lines = "\n".join(wrap_lines(stderr, fit_for(width, font_size)))
        stderr_html = (
            '\n<span class="sep">— stderr —</span>\n'
            '<span class="stderr">' + html.escape(stderr_lines) + "</span>"
        )
    page = TEMPLATE.format(
        title=title,
        width=width,
        font_size=font_size,
        prompt_size=font_size + 1,
        cmd_escaped=html.escape(command_text),
        content=html.escape(content) + stderr_html,
        cmd_short=title,
    )
    return page
