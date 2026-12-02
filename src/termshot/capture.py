"""Runs a command and captures its output."""

import subprocess


def run(command):
    """Run *command* and return (exit_code, stdout, stderr).

    The command runs with stdin closed, so it can never block on input.
    """
    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.DEVNULL,
        text=True,
        errors="replace",
        check=False,
    )
    return result.returncode, result.stdout, result.stderr
