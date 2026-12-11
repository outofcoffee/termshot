"""Tests for the command line interface."""

import sys

import pytest

from termshot.cli import build_parser, main
import termshot.cli as cli


def test_parser_captures_the_command_after_options():
    args = build_parser().parse_args(["--out", "shot.png", "cmd", "arg1", "arg2"])
    assert args.out == "shot.png"
    assert args.command == ["cmd", "arg1", "arg2"]


def test_parser_captures_command_with_flags():
    args = build_parser().parse_args(["demo", "hello", "Pete", "--help"])
    assert args.command == ["demo", "hello", "Pete", "--help"]


def test_parser_defaults():
    args = build_parser().parse_args(["cmd"])
    assert args.out == "termshot.png"
    assert args.title is None
    assert args.width == 1000
    assert args.font_size == 13
    assert args.colour == "on"


def test_parser_colour_is_taken_before_the_command():
    args = build_parser().parse_args(["--colour", "off", "cmd", "--verbose"])
    assert args.colour == "off"
    assert args.command == ["cmd", "--verbose"]


def test_parser_rejects_an_invalid_colour_value(capsys):
    with pytest.raises(SystemExit) as excinfo:
        build_parser().parse_args(["--colour", "maybe", "cmd"])
    assert excinfo.value.code == 2
    err = capsys.readouterr().err
    assert "on" in err and "off" in err


def test_parser_captures_everything_after_the_first_positional():
    args = build_parser().parse_args(["demo", "hello", "Pete"])
    assert args.command == ["demo", "hello", "Pete"]


def test_main_with_no_command_returns_2(capsys):
    code = main([])
    assert code == 2
    err = capsys.readouterr().err
    assert "no command given" in err


def test_main_with_a_directory_as_out_returns_2(capsys, tmp_path):
    code = main(["--out", str(tmp_path), "true"])
    assert code == 2
    err = capsys.readouterr().err
    assert "is a directory" in err


def test_main_runs_the_command_and_propagates_its_exit_code(tmp_path, capsys, monkeypatch):
    out = tmp_path / "shot.png"
    calls = []

    def fake_screenshot(html_path, out_path, width=None):
        calls.append((html_path, out_path))
        with open(out_path, "wb") as f:
            f.write(b"png")
        return str(out_path)

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), "python3", "-c",
                 "import sys; print('hello'); sys.exit(3)"])
    assert code == 3
    assert out.exists()
    assert calls, "the screenshot step was never called"
    stdout = capsys.readouterr().out
    assert str(out) in stdout


def test_main_renders_the_command_and_output(tmp_path, monkeypatch):
    out = tmp_path / "shot.png"
    pages = []

    def fake_screenshot(html_path, out_path, width=None):
        pages.append((html_path.read_text(), out_path))
        with open(out_path, "wb") as f:
            f.write(b"png")
        return str(out_path)

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), "python3", "-c", "print('hello world')"])
    assert code == 0
    page, _ = pages[0]
    assert "python3" in page
    assert "hello world" in page


def test_main_renders_stderr_section(tmp_path, monkeypatch):
    out = tmp_path / "shot.png"
    pages = []

    def fake_screenshot(html_path, out_path, width=None):
        pages.append(html_path.read_text())
        with open(out_path, "wb") as f:
            f.write(b"png")
        return str(out_path)

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), "python3", "-c",
                 "import sys; print('out'); sys.stderr.write('boom\\n')"])
    assert code == 0
    assert "— stderr —" in pages[0]
    assert "boom" in pages[0]


def test_main_passes_the_title_through_to_the_page(tmp_path, monkeypatch):
    out = tmp_path / "shot.png"
    pages = []

    def fake_screenshot(html_path, out_path, width=None):
        pages.append(html_path.read_text())
        with open(out_path, "wb") as f:
            f.write(b"png")

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), "--title", "before",
                 "python3", "-c", "print('hi')"])
    assert code == 0
    page = pages[0]
    # the title bar and <title> use --title
    assert "<title>before</title>" in page
    assert '<span class="title">before</span>' in page
    # the prompt and the footer still show the command, not the title
    foot = page.split('<div class="foot">')[1]
    assert "python3" in foot
    assert "before" not in foot


def test_main_empty_title_falls_back_to_the_command(tmp_path, monkeypatch):
    out = tmp_path / "shot.png"
    pages = []

    def fake_screenshot(html_path, out_path, width=None):
        pages.append(html_path.read_text())
        with open(out_path, "wb") as f:
            f.write(b"png")

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), "--title", "",
                 "python3", "-c", "print(123)"])
    assert code == 0
    page = pages[0]
    # an empty --title is falsy, so the command titles the page as usual
    assert "<title>python3 -c print(123)</title>" in page
    assert '<span class="title">python3 -c print(123)</span>' in page


def _demo_command(*args):
    """The demo CLI as a subprocess command, resolved from the venv."""
    return [sys.executable, "-m", "termshot.demo", *args]


def _print_env(name):
    """A command that prints one environment variable, or 'unset'."""
    return [sys.executable, "-c",
            "import os; print('%s=' + os.environ.get('%s', 'unset'))"
            % (name, name)]


def test_main_forces_colour_by_default(tmp_path, monkeypatch):
    out = tmp_path / "shot.png"
    pages = []

    def fake_screenshot(html_path, out_path, width=None):
        pages.append(html_path.read_text())
        with open(out_path, "wb") as f:
            f.write(b"png")

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), *_print_env("FORCE_COLOR")])
    assert code == 0
    assert "FORCE_COLOR=1" in pages[0]


def test_main_colour_off_runs_without_forcing(tmp_path, monkeypatch):
    out = tmp_path / "shot.png"
    pages = []

    def fake_screenshot(html_path, out_path, width=None):
        pages.append(html_path.read_text())
        with open(out_path, "wb") as f:
            f.write(b"png")

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)
    monkeypatch.delenv("FORCE_COLOR", raising=False)

    code = main(["--colour", "off", "--out", str(out),
                 *_print_env("FORCE_COLOR")])
    assert code == 0
    assert "FORCE_COLOR=unset" in pages[0]


def test_main_exercises_the_demo_cli_end_to_end(tmp_path, monkeypatch):
    """termshot runs the demo CLI and renders its output."""
    out = tmp_path / "shot.png"
    pages = []

    def fake_screenshot(html_path, out_path, width=None):
        pages.append(html_path.read_text())
        with open(out_path, "wb") as f:
            f.write(b"png")
        return str(out_path)

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), *_demo_command("deploy", "--project", "my-project")])
    assert code == 0
    assert out.exists()
    page = pages[0]
    assert "deploying the demo project" in page
    assert "my-project" in page
    assert "health:  ok" in page


def test_main_demo_cli_verbose_flag(tmp_path, monkeypatch):
    out = tmp_path / "shot.png"
    pages = []

    def fake_screenshot(html_path, out_path, width=None):
        pages.append(html_path.read_text())
        with open(out_path, "wb") as f:
            f.write(b"png")
        return str(out_path)

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), *_demo_command("--verbose", "status")])
    assert code == 0
    assert "engine:  demo-engine" in pages[0]


def test_main_renders_demo_colours_with_spans(tmp_path, monkeypatch):
    """termshot renders the demo's colour fixture as styled HTML."""
    out = tmp_path / "shot.png"
    pages = []

    def fake_screenshot(html_path, out_path, width=None):
        pages.append(html_path.read_text())
        with open(out_path, "wb") as f:
            f.write(b"png")

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), *_demo_command("colours")])
    assert code == 0
    page = pages[0]
    assert "color:#cd0000" in page             # a red foreground
    assert "background-color:#00cd00" in page  # a green background
    assert "<span style=" in page
    assert "\x1b" not in page


def test_main_strips_a_separator_before_the_command(tmp_path, monkeypatch):
    out = tmp_path / "shot.png"

    def fake_screenshot(html_path, out_path, width=None):
        with open(out_path, "wb") as f:
            f.write(b"png")

    monkeypatch.setattr(cli, "screenshot", fake_screenshot)

    code = main(["--out", str(out), "--", "true"])
    assert code == 0


def test_main_screenshot_failure_is_a_clean_error(tmp_path, monkeypatch, capsys):
    out = tmp_path / "shot.png"

    def boom(html_path, out_path, width=None):
        raise RuntimeError("playwright is missing")

    monkeypatch.setattr(cli, "screenshot", boom)

    code = main(["--out", str(out), "true"])
    assert code == 1
    err = capsys.readouterr().err
    assert "playwright is missing" in err


def test_main_unexpected_screenshot_failure_names_the_fix(tmp_path, monkeypatch, capsys):
    out = tmp_path / "shot.png"

    def boom(html_path, out_path, width=None):
        raise ValueError("the browser crashed")

    monkeypatch.setattr(cli, "screenshot", boom)

    code = main(["--out", str(out), "true"])
    assert code == 1
    err = capsys.readouterr().err
    assert "playwright install chromium" in err


def test_main_real_screenshot_when_a_browser_is_available(tmp_path):
    """The full path with a real browser — skipped when chromium is missing."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            browser.close()
    except Exception as e:
        pytest.skip(f"no chromium available: {e}")

    out = tmp_path / "shot.png"
    code = main(["--out", str(out), *_demo_command("hello", "Pete")])
    assert code == 0
    assert out.exists()
    assert out.stat().st_size > 1000
