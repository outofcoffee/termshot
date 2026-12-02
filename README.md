# termshot

[![CI](https://github.com/outofcoffee/termshot/actions/workflows/ci.yml/badge.svg)](https://github.com/outofcoffee/termshot/actions/workflows/ci.yml)

Render a command's output as a terminal-styled screenshot — a dark window
with macOS chrome, the command as a green prompt, and the captured output
underneath. Built for documentation and pull requests: real output, shown
as a picture.

![demo deploy --project my-project — termshot rendering a command's output](docs/images/demo-deploy.png)

```sh
termshot demo hello
termshot --out deploy.png demo deploy --project my-project
termshot --title "before" demo status
```

`demo` is a small demo CLI shipped with this repo — it stands in for
any real command line tool, with deterministic output and no side effects.
Point termshot at any command you like; the examples use the demo because
its output is stable.

## Install

```sh
pip install git+https://github.com/outofcoffee/termshot.git
playwright install chromium
```

`playwright` is the only hard dependency. The browser is a one-time download;
if the screenshot fails with a browser error, `playwright install chromium`
is the fix.

## Usage

```
termshot [--out PATH] [--title TEXT] [--width PX] [--font-size PX] <command> [args...]
```

Options come before the command. Everything from the first positional argument
onwards is the command, run exactly as given (with stdin closed, so it can
never block on input).

| Flag | Default | What it does |
| --- | --- | --- |
| `-o`, `--out PATH` | `termshot.png` | the PNG to write |
| `--title TEXT` | the command | the window title |
| `--width PX` | `1000` | the terminal width in CSS pixels |
| `--font-size PX` | `13` | the body font size in CSS pixels |
| `--version` | | print the version |

Long lines wrap at word boundaries with flag columns kept fixed (a `--flag`
and its description stay on their own column), so the screenshots read like
the terminal they come from — as the demo CLI's help shows:

![demo --help — the flag columns kept fixed](docs/images/demo-help.png)

The tool exits with the command's own exit code, so it composes with
scripts — the PNG is written either way. If the command wrote to stderr,
stderr is rendered as a dimmed `— stderr —` section under the output.

## How it works

1. the command runs, stdout and stderr captured
2. the output is wrapped to the terminal width and rendered as a styled
   HTML page
3. the page is screenshotted with Playwright's Chromium

Nothing about the command is modified or re-interpreted — the picture is
the captured output, formatted for reading.

## The demo CLI

The repo ships a small demo CLI, `demo`, that stands in for any real
command line tool. It is deterministic, has no side effects, and exercises
termshot the way a real tool would:

```sh
demo hello                    # greet someone
demo hello Pete
demo status                   # print the demo status
demo deploy --project demo    # deploy the demo project
demo --verbose status         # verbose output
```

It is what the tests run against, and the examples above use it because
its output is stable — point termshot at any command you like:

![demo status — a simple one-shot command](docs/images/demo-status.png)

## Development

```sh
python -m venv .venv
.venv/bin/pip install -e .[test]
.venv/bin/python -m pytest -q
```

## License

Apache 2.0 — see [LICENSE](LICENSE).
