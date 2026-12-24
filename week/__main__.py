"""Command line: python -m week build | fetch | check"""

import argparse
import sys
import warnings


def main() -> int:
    warnings.filterwarnings("ignore")
    parser = argparse.ArgumentParser(prog="week", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("build", help="load, clean, analyse and export everything")
    run.add_argument("--target", choices=["local", "snowflake"], help="where to run; default is local, or WEEK_TARGET")
    get = commands.add_parser("fetch", help="download the source files")
    get.add_argument("--refresh", action="store_true", help="replace the Qatar snapshots with what the portal holds today")
    commands.add_parser("check", help="work out every number on the site again and compare")
    options = parser.parse_args()

    if options.command == "fetch":
        from .sources import fetch_all

        fetch_all(refresh=options.refresh)
    elif options.command == "build":
        from .build import build

        build(options.target)
    else:
        from .claims import check

        return check()
    return 0


if __name__ == "__main__":
    sys.exit(main())
