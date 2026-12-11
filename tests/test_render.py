"""Tests for the HTML renderer."""

import re

from termshot.ansi import Style, parse
from termshot.render import fit_for, render_page, style_css, wrap_lines, wrap_runs


def test_wrap_lines_keeps_short_lines_untouched():
    assert wrap_lines("short line\nanother one", 40) == ["short line", "another one"]


def test_wrap_lines_wraps_prose_with_indent():
    lines = wrap_lines("the quick brown fox jumps over the lazy dog again and again", 30)
    assert lines[0].startswith("the quick")
    for line in lines[1:]:
        assert line.startswith("      ")
        assert len(line) <= 30


def test_wrap_lines_keeps_flag_columns_fixed():
    line = "      --dispatch-agentcore-harness string   the harness the agentcore backend invokes (the name it was deployed under); only meaningful with --dispatch agentcore"
    lines = wrap_lines(line, 60)
    assert lines[0].startswith("      --dispatch-agentcore-harness string")
    # the description column stays put
    flag_end = lines[0].index("the harness")
    for line in lines[1:]:
        assert line.startswith(" " * flag_end)
        assert len(line) <= 60


def test_wrap_lines_never_exceeds_fit_for_prose():
    text = "word " * 100
    for line in wrap_lines(text, 50):
        assert len(line) <= 50


def test_wrap_lines_keeps_a_whitespace_only_line_whole():
    assert wrap_lines(" " * 100, 40) == [" " * 100]


def test_wrap_lines_drops_a_trailing_newline():
    assert wrap_lines("one\n", 40) == ["one"]


def test_wrap_lines_keeps_the_indent_when_a_word_cannot_fit():
    # the first description word is longer than the column allows
    lines = wrap_lines("--flag   " + "a" * 40, 40)
    assert lines == ["--flag   ", " " * 9, " " * 9 + "a" * 40]


def test_fit_for_scales_with_width_and_font():
    assert fit_for(1000, 13) > fit_for(600, 13)
    assert fit_for(1000, 13) < fit_for(1000, 11)
    assert fit_for(1000, 13) == 121


def test_render_page_escapes_output():
    page = render_page(["cmd"], "1 < 2 & 3 > 2\n<script>alert(1)</script>")
    assert "&lt;" in page
    assert "<script>" not in page
    assert "1 &lt; 2 &amp; 3 &gt; 2" in page


def test_render_page_shows_command_and_output():
    page = render_page(["demo", "hello", "Pete"], "hello, Pete!")
    assert "demo hello Pete" in page
    assert "hello, Pete!" in page


def test_render_page_includes_stderr_section():
    page = render_page(["cmd"], "out", stderr="boom")
    assert "— stderr —" in page
    assert "boom" in page


def test_render_page_has_no_stderr_section_when_empty():
    page = render_page(["cmd"], "out")
    assert "— stderr —" not in page


def test_render_page_title_and_prompt_come_from_command():
    page = render_page(["demo", "status"], "out")
    assert "<title>demo status</title>" in page
    assert '<div class="prompt">' in page
    assert "demo status" in page.split('<div class="prompt">')[1]


def test_render_page_title_override_reaches_the_title_bar():
    page = render_page(["demo", "status"], "out", title="before")
    assert "<title>before</title>" in page
    assert '<span class="title">before</span>' in page
    # the prompt still shows the command, not the title
    prompt = page.split('<div class="prompt">')[1].split("<pre>")[0]
    assert "demo status" in prompt
    assert "before" not in prompt


def test_render_page_footer_keeps_the_command_when_titled():
    page = render_page(["demo", "status"], "out", title="before")
    foot = page.split('<div class="foot">')[1]
    assert "demo status" in foot
    assert "before" not in foot


def test_render_page_escapes_an_explicit_title():
    page = render_page(["demo", "status"], "out", title="a & b <c>")
    assert "<title>a &amp; b &lt;c&gt;</title>" in page
    assert '<span class="title">a &amp; b &lt;c&gt;</span>' in page


def test_render_page_respects_width_and_font_size():
    page = render_page(["cmd"], "out", width=800, font_size=10)
    assert "width: 800px" in page
    assert "font-size: 10px" in page


def test_wrap_runs_carries_colour_across_the_wrap():
    text = "\x1b[31m" + "word " * 30
    lines = wrap_runs(parse(text), 40)
    assert len(lines) > 1
    for pairs in lines:
        for _, style in pairs:
            if style is not None:
                assert style.fg == "#cd0000"


def test_wrap_runs_keeps_the_indent_plain():
    text = "\x1b[31m" + "word " * 30
    lines = wrap_runs(parse(text), 40)
    assert lines[1][0] == (" " * 6, None)


def test_wrap_styled_flag_line_keeps_its_column_and_colour():
    line = "\x1b[36m--flag\x1b[0m string   " + "the description " * 8
    lines = wrap_runs(parse(line), 60)
    assert len(lines) > 1
    first = "".join(text for text, _ in lines[0])
    assert first.startswith("--flag string")
    assert any(style is not None and style.fg == "#00cdcd"
               for _, style in lines[0])
    # the description column stays put, and the indent is plain
    column = " " * len("--flag string   ")
    assert lines[1][0] == (column, None)
    for pairs in lines[1:]:
        joined = "".join(text for text, _ in pairs)
        assert joined.startswith(column)


def test_style_css_is_none_for_the_default_style():
    assert style_css(Style()) is None


def test_style_css_renders_colours_and_styles():
    css = style_css(Style(fg="#cd0000", bg="#000000", bold=True,
                          dim=True, italic=True, underline=True))
    assert "color:#cd0000" in css
    assert "background-color:#000000" in css
    assert "font-weight:700" in css
    assert "opacity:0.6" in css
    assert "font-style:italic" in css
    assert "text-decoration:underline" in css


def test_style_css_inverse_swaps_the_colours():
    css = style_css(Style(fg="#ffffff", bg="#000000", inverse=True))
    assert "color:#000000" in css
    assert "background-color:#ffffff" in css


def test_render_page_renders_colour_spans():
    page = render_page(["cmd"], "\x1b[31mred\x1b[0m and \x1b[42mgreen bg\x1b[0m")
    assert "color:#cd0000" in page
    assert "background-color:#00cd00" in page
    assert "<span style=" in page
    assert "\x1b" not in page


def test_render_page_escapes_coloured_output():
    page = render_page(["cmd"], "\x1b[31m<script>alert(1)</script>\x1b[0m")
    assert "<script>" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page


def test_render_page_strips_non_sgr_escapes():
    page = render_page(["cmd"], "\x1b[2Jplain\x1b[?25l\x1b]0;title\x07text")
    assert "plain" in page
    assert "text" in page
    assert "\x1b" not in page


def test_render_page_renders_colour_in_stderr():
    page = render_page(["cmd"], "out", stderr="\x1b[31mboom\x1b[0m")
    assert "— stderr —" in page
    assert "color:#cd0000" in page


def test_render_page_merges_adjacent_plain_segments():
    # a plain flag line wraps into a flag-column segment and a description
    # segment sharing one style; the two render as one run of text
    line = "--flag string   " + "the description " * 8
    page = render_page(["cmd"], line)
    assert "--flag string   the description" in page
