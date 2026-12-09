"""Command-line entry point for the worker pose project."""

import argparse

from scripts.check_environment import main as check_environment

PLANNED_MODES = {
    "validate-data": "validate data",
    "infer-image": "run image inference",
    "infer-video": "run recorded video inference",
    "infer-stream": "run live stream inference",
    "evaluate": "evaluate models",
}


def main() -> int:
    """Dispatch the environment check or describe the selected planned mode."""
    parser = argparse.ArgumentParser(description="Industrial worker pose estimation")
    modes = parser.add_subparsers(dest="mode")
    modes.add_parser("check-environment", help="report the current environment")
    for mode, description in PLANNED_MODES.items():
        modes.add_parser(mode, help=f"{description} (planned)")
    args = parser.parse_args()

    if args.mode == "check-environment":
        return check_environment()
    if args.mode in PLANNED_MODES:
        parser.exit(2, f"{args.mode}: not implemented in Phase 0.\n")
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
