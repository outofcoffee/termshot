"""Tests for the command capture."""

import sys

from termshot.capture import run


def test_run_captures_stdout_and_stderr():
    code, out, err = run([sys.executable, "-c",
                          "import sys; print('out'); sys.stderr.write('err\\n')"])
    assert code == 0
    assert out == "out\n"
    assert err == "err\n"


def test_run_closes_stdin():
    code, out, _ = run([sys.executable, "-c",
                        "import sys; print(sys.stdin.read())"])
    assert code == 0
    assert out.strip() == ""


def test_run_returns_a_nonzero_exit_without_raising():
    code, _, _ = run([sys.executable, "-c", "raise SystemExit(3)"])
    assert code == 3


def test_run_replaces_undecodable_output():
    code, out, _ = run([sys.executable, "-c",
                        "import sys; sys.stdout.buffer.write(b'\\xff\\n')"])
    assert code == 0
    assert "\ufffd" in out


def test_force_colour_sets_the_variables():
    _, out, _ = run([sys.executable, "-c",
                     "import os; print(os.environ['FORCE_COLOR'], "
                     "os.environ['CLICOLOR_FORCE'], os.environ['COLORTERM'])"])
    assert out.split() == ["1", "1", "truecolor"]


def test_force_colour_overrides_an_existing_value(monkeypatch):
    monkeypatch.setenv("FORCE_COLOR", "0")
    _, out, _ = run([sys.executable, "-c",
                     "import os; print(os.environ['FORCE_COLOR'])"])
    assert out.strip() == "1"


def test_force_colour_keeps_the_callers_environment():
    _, out, _ = run([sys.executable, "-c",
                     "import os; print('PATH' in os.environ)"])
    assert out.strip() == "True"


def test_no_colour_forcing_passes_the_environment_through(monkeypatch):
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    _, out, _ = run([sys.executable, "-c",
                     "import os; print(os.environ.get('FORCE_COLOR', 'unset'))"],
                    force_colour=False)
    assert out.strip() == "unset"