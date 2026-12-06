"""Tests for the ANSI parser."""

from termshot.ansi import (
    DEFAULT_STYLE,
    PALETTE16,
    Run,
    Style,
    colour256,
    parse,
    truecolour,
)


def test_parse_plain_text_is_one_default_run():
    assert parse("hello") == [Run("hello", DEFAULT_STYLE)]


def test_parse_empty_text():
    assert parse("") == []


def test_parse_foreground_colour():
    assert parse("\x1b[31mred\x1b[0m plain") == [
        Run("red", Style(fg="#cd0000")),
        Run(" plain", DEFAULT_STYLE),
    ]


def test_parse_background_colour():
    runs = parse("\x1b[42mgreen bg\x1b[0m")
    assert runs[0].style.bg == PALETTE16[2]


def test_parse_bright_colour():
    runs = parse("\x1b[91mbright red")
    assert runs[0].style.fg == PALETTE16[9]


def test_parse_default_colour_codes():
    runs = parse("\x1b[31m\x1b[39m\x1b[44m\x1b[49mx")
    assert runs == [Run("x", DEFAULT_STYLE)]


def test_parse_256_colour():
    runs = parse("\x1b[38;5;208morange")
    assert runs[0].style.fg == "#ff8700"


def test_parse_256_background():
    runs = parse("\x1b[48;5;39mazure")
    assert runs[0].style.bg == "#00afff"


def test_parse_truecolour():
    runs = parse("\x1b[38;2;255;106;62msalmon")
    assert runs[0].style.fg == "#ff6a3e"


def test_parse_truecolour_background():
    runs = parse("\x1b[48;2;204;0;0mred bg")
    assert runs[0].style.bg == "#cc0000"


def test_parse_extended_colour_with_colon_separators():
    runs = parse("\x1b[38:2:255:106:62msalmon")
    assert runs[0].style.fg == "#ff6a3e"


def test_parse_combined_foreground_and_background():
    runs = parse("\x1b[38;2;255;255;255;48;2;204;0;0mwhite on red")
    assert runs[0].style.fg == "#ffffff"
    assert runs[0].style.bg == "#cc0000"


def test_parse_text_styles():
    runs = parse("\x1b[1mb\x1b[22m\x1b[2md\x1b[22m\x1b[3mi\x1b[23m"
                 "\x1b[4mu\x1b[24m\x1b[7mv\x1b[27mplain")
    styles = [run.style for run in runs]
    assert styles == [
        Style(bold=True),
        Style(dim=True),
        Style(italic=True),
        Style(underline=True),
        Style(inverse=True),
        DEFAULT_STYLE,
    ]


def test_parse_22_clears_bold_and_dim_together():
    runs = parse("\x1b[1;2mx\x1b[22my")
    assert runs[0].style.bold and runs[0].style.dim
    assert runs[1].style == DEFAULT_STYLE


def test_parse_reset_clears_everything():
    runs = parse("\x1b[1;31;42;7mx\x1b[0my")
    assert runs[0].style == Style(bold=True, fg="#cd0000", bg="#00cd00",
                                  inverse=True)
    assert runs[1].style == DEFAULT_STYLE


def test_parse_empty_sequence_resets():
    runs = parse("\x1b[31mx\x1b[m y")
    assert runs[1].style == DEFAULT_STYLE


def test_parse_unknown_parameters_are_ignored():
    runs = parse("\x1b[999mx")
    assert runs == [Run("x", DEFAULT_STYLE)]


def test_parse_incomplete_extended_colour_is_ignored():
    runs = parse("\x1b[38mx")
    assert runs[0].style == DEFAULT_STYLE


def test_parse_unknown_extended_colour_kind_is_ignored():
    runs = parse("\x1b[38;9mx")
    assert runs[0].style == DEFAULT_STYLE


def test_parse_strips_non_sgr_sequences():
    text = "\x1b[2Jclear\x1b[?25l\x1b]0;a title\x07text\x1b[6n"
    assert parse(text) == [Run("cleartext", DEFAULT_STYLE)]


def test_parse_strips_a_lone_escape():
    assert parse("a\x1bb") == [Run("ab", DEFAULT_STYLE)]


def test_parse_leaves_no_control_characters():
    text = "\x1b[31mred\x1b[0m \x1b[2J \x1b]0;t\x07 done"
    joined = "".join(run.text for run in parse(text))
    assert "\x1b" not in joined


def test_parse_merges_adjacent_runs_of_one_style():
    assert parse("a\x1b[31mb\x1b[31mc") == [
        Run("a", DEFAULT_STYLE),
        Run("bc", Style(fg="#cd0000")),
    ]


def test_colour256_palette_entries():
    assert colour256(0) == "#000000"
    assert colour256(1) == PALETTE16[1]
    assert colour256(15) == "#ffffff"
    assert colour256(16) == "#000000"
    assert colour256(231) == "#ffffff"


def test_colour256_greyscale_ramp():
    assert colour256(232) == "#080808"
    assert colour256(255) == "#eeeeee"


def test_colour256_clamps_out_of_range():
    assert colour256(-1) == "#000000"
    assert colour256(999) == "#eeeeee"


def test_truecolour_formats_and_clamps():
    assert truecolour(255, 106, 62) == "#ff6a3e"
    assert truecolour(300, -5, 12) == "#ff000c"