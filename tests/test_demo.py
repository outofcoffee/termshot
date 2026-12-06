"""Tests for the demo CLI — the fixture that exercises termshot."""

import subprocess
import sys

import pytest


def demo(*args):
    return subprocess.run(
        [sys.executable, "-m", "termshot.demo", *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )


def test_hello_greets_by_name():
    result = demo("hello", "Pete")
    assert result.returncode == 0
    assert result.stdout.strip() == "hello, Pete!"


def test_hello_defaults_to_world():
    result = demo("hello")
    assert result.returncode == 0
    assert result.stdout.strip() == "hello, world!"


def test_status_prints_the_demo_status():
    result = demo("status")
    assert result.returncode == 0
    assert "project: demo" in result.stdout
    assert "state:   running" in result.stdout


def test_status_verbose_adds_engine_line():
    result = demo("--verbose", "status")
    assert result.returncode == 0
    assert "engine:  demo-engine" in result.stdout


def test_deploy_prints_the_flow():
    result = demo("deploy", "--project", "my-project", "--model", "demo-model")
    assert result.returncode == 0
    assert "deploying the demo project" in result.stdout
    assert "project: my-project" in result.stdout
    assert "model:   demo-model" in result.stdout
    assert "health:  ok" in result.stdout


def test_deploy_skip_health_check():
    result = demo("deploy", "--project", "my-project", "--skip-health-check")
    assert result.returncode == 0
    assert "health:  skipped (--skip-health-check)" in result.stdout


def test_deploy_requires_a_project():
    result = demo("deploy")
    assert result.returncode == 2
    assert "project" in result.stderr


def test_no_command_fails():
    result = demo()
    assert result.returncode == 2


def test_colours_prints_sgr_sequences():
    result = demo("colours")
    assert result.returncode == 0
    assert "\x1b[31m" in result.stdout    # a foreground colour
    assert "\x1b[41m" in result.stdout    # a background colour
    assert "\x1b[38;5;" in result.stdout  # 256-colour
    assert "\x1b[38;2;" in result.stdout  # truecolour
    assert "\x1b[1m" in result.stdout     # bold
    assert "\x1b[7m" in result.stdout     # inverse


def test_colours_is_deterministic():
    assert demo("colours").stdout == demo("colours").stdout


def test_output_is_deterministic():
    assert demo("hello", "Pete").stdout == demo("hello", "Pete").stdout
    assert demo("status").stdout == demo("status").stdout
