"""The termshot command line."""

import argparse
import sys
import tempfile
from pathlib import Path

from . import __version__
from .capture import run
from .render import render_page
from .screenshot import screenshot


def build_parser():
    parser = argparse.ArgumentParser(
        prog="termshot",
        description="render a command's output as a terminal-styled screenshot",
        epilog="options come before the command, e.g. termshot --out shot.png demo hello",
    )
    parser.add_argument("--out", "-o", default="termshot.png", metavar="PATH",
                        help="the PNG to write (default: termshot.png)")
    parser.add_argument("--title", metavar="TEXT",
                        help="the window title (default: the command itself)")
    parser.add_argument("--width", type=int, default=1000, metavar="PX",
                        help="the terminal width in CSS pixels (default: 1000)")
    parser.add_argument("--font-size", type=int, default=13, metavar="PX",
                        help="the body font size in CSS pixels (default: 13)")
    parser.add_argument("--colour", choices=("on", "off"), default="on",
                        help="force colour in the command's output (default: on)")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("command", nargs=argparse.REMAINDER,
                        help="the command to run (everything after the options)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        print("termshot: no command given — usage: termshot [options] <command> [args...]",
              file=sys.stderr)
        print("  e.g. termshot --out shot.png demo hello", file=sys.stderr)
        return 2

    out_path = Path(args.out)
    if out_path.is_dir():
        print(f"termshot: --out {args.out} is a directory — pass a file path", file=sys.stderr)
        return 2

    command_text = " ".join(command)
    title = args.title if args.title else command_text

    exit_code, stdout, stderr = run(command, force_colour=(args.colour == "on"))

    page = render_page(command, stdout, width=args.width, font_size=args.font_size,
                       stderr=stderr, title=title)

    with tempfile.TemporaryDirectory(prefix="termshot-") as tmp:
        html_path = Path(tmp) / "page.html"
        html_path.write_text(page, encoding="utf-8")
        try:
            screenshot(html_path, args.out, width=args.width + 40)
        except RuntimeError as e:
            print(f"termshot: {e}", file=sys.stderr)
            return 1
        except Exception as e:
            print(f"termshot: could not take the screenshot: {e}", file=sys.stderr)
            print("  if this is a missing browser, run: playwright install chromium", file=sys.stderr)
            return 1

    print(args.out)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
