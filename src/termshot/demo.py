"""demo — a small CLI that exercises termshot.

A stand-in for any real command line tool: subcommands, flags, and
deterministic output, with no side effects. Use it to see what a terminal
screenshot looks like:

    termshot demo hello
    termshot demo deploy --project demo
    termshot demo colours
    termshot demo --help
"""

import argparse
import sys

VERSION = "0.1.0"


def build_parser():
    parser = argparse.ArgumentParser(
        prog="demo",
        description="a demo CLI that exercises termshot",
        epilog="commands: hello (greet), status (print the demo status), deploy (deploy the demo project), colours (print a spread of ANSI colours and styles)",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="print verbose output")
    sub = parser.add_subparsers(dest="command", required=True)

    hello = sub.add_parser("hello", help="greet someone")
    hello.add_argument("name", nargs="?", default="world",
                       help="who to greet (default: world)")

    status = sub.add_parser("status", help="print the demo status")

    deploy = sub.add_parser("deploy", help="deploy the demo project")
    deploy.add_argument("--project", required=True, metavar="NAME",
                        help="the project to deploy")
    deploy.add_argument("--model", default="demo-model", metavar="ID",
                        help="the model the deployment carries (default: demo-model)")
    deploy.add_argument("--skip-health-check", action="store_true",
                        help="skip the health check (default: check)")

    sub.add_parser("colours",
                   help="print a spread of ANSI colours and styles")

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.command == "hello":
        print(f"hello, {args.name}!")
        if args.verbose:
            print("  (verbose: nothing extra to say)")
        return 0

    if args.command == "status":
        print("demo status")
        print("  project: demo")
        print("  state:   running")
        print("  uptime:  42 days")
        if args.verbose:
            print("  engine:  demo-engine v0.1.0")
        return 0

    if args.command == "deploy":
        print("deploying the demo project...")
        print(f"  project: {args.project}")
        print(f"  model:   {args.model}")
        if args.skip_health_check:
            print("  health:  skipped (--skip-health-check)")
        else:
            print("  health:  ok")
        if args.verbose:
            print("  note:    this is a demo — nothing was deployed")
        return 0

    if args.command == "colours":
        print("\x1b[1mdemo colours\x1b[22m — a spread of ANSI colours and styles")
        print("foregrounds  \x1b[31mred\x1b[0m \x1b[32mgreen\x1b[0m \x1b[33myellow\x1b[0m \x1b[34mblue\x1b[0m \x1b[35mmagenta\x1b[0m \x1b[36mcyan\x1b[0m")
        print("brights      \x1b[91mbright red\x1b[0m \x1b[92mbright green\x1b[0m \x1b[93mbright yellow\x1b[0m")
        print("256-colour   \x1b[38;5;208morange\x1b[0m \x1b[38;5;39mazure\x1b[0m \x1b[38;5;244mslate\x1b[0m")
        print("truecolour   \x1b[38;2;255;106;62msalmon\x1b[0m \x1b[38;2;152;195;121mcelery\x1b[0m \x1b[38;2;98;114;164mslate blue\x1b[0m")
        print("backgrounds  \x1b[41m red \x1b[0m \x1b[42m green \x1b[0m \x1b[44m blue \x1b[0m \x1b[100m grey \x1b[0m")
        print("highlighted  \x1b[1;30;43m ERROR \x1b[0m \x1b[30;41m FATAL \x1b[0m \x1b[48;5;196m red 256 \x1b[0m \x1b[38;2;255;255;255;48;2;204;0;0m white on red \x1b[0m")
        print("styles       \x1b[1mbold\x1b[22m \x1b[2mdim\x1b[22m \x1b[3mitalic\x1b[23m \x1b[4munderline\x1b[24m \x1b[7minverse\x1b[27m")
        print("mixed        \x1b[32mdemo deployed\x1b[0m — \x1b[31mnothing\x1b[0m was really deployed")
        return 0

    return 2  # unreachable — argparse requires a command


if __name__ == "__main__":
    sys.exit(main())
