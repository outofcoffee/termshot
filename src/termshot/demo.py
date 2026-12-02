"""demo — a small CLI that exercises termshot.

A stand-in for any real command line tool: subcommands, flags, and
deterministic output, with no side effects. Use it to see what a terminal
screenshot looks like:

    termshot demo hello
    termshot demo deploy --project demo
    termshot demo --help
"""

import argparse
import sys

VERSION = "0.1.0"


def build_parser():
    parser = argparse.ArgumentParser(
        prog="demo",
        description="a demo CLI that exercises termshot",
        epilog="commands: hello (greet), status (print the demo status), deploy (deploy the demo project)",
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

    return 2  # unreachable — argparse requires a command


if __name__ == "__main__":
    sys.exit(main())
