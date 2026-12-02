"""Tests for the HTML renderer."""

import re

from termshot.render import fit_for, render_page, wrap_lines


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


def test_render_page_respects_width_and_font_size():
    page = render_page(["cmd"], "out", width=800, font_size=10)
    assert "width: 800px" in page
    assert "font-size: 10px" in page
