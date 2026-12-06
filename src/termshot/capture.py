"""Runs a command and captures its output."""

import os
import subprocess

# The environment that makes colour-aware tools emit colour even though
# stdout is not a terminal.
FORCE_COLOUR_ENV = {
    "FORCE_COLOR": "1",
    "CLICOLOR_FORCE": "1",
    "COLORTERM": "truecolor",
}


def run(command, force_colour=True):
    """Run *command* and return (exit_code, stdout, stderr).

    The command runs with stdin closed, so it can never block on input.
    With *force_colour* (the default) the environment carries the variables
    that make colour-aware tools emit colour although stdout is a pipe; with
    it off, the caller's environment passes through untouched.
    """
    env = None
    if force_colour:
        env = {**os.environ, **FORCE_COLOUR_ENV}
    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.DEVNULL,
        text=True,
        errors="replace",
        check=False,
        env=env,
    )
    return result.returncode, result.stdout, result.stderr