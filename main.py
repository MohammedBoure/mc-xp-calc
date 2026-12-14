"""Main entry point for the Minecraft XP Calculator."""

import argparse
import sys

from xp_calculator import MinecraftXpResult, calculate_minecraft_xp


def _configure_utf8_io() -> None:
    """Ensure UTF-8 output encoding on Windows consoles."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def _print_result(result: MinecraftXpResult) -> None:
    """Print the calculation result to the command line."""
    sign = "+" if result.xp_difference > 0 else ""
    print(f"From level {result.current_level} to {result.target_level}: {sign}{result.xp_difference:,} XP")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Minecraft experience points (XP) calculator.")
    parser.add_argument("--current-level", type=int, default=0, help="Current level (default: 0)")
    parser.add_argument("--target-level", type=int, help="Target level to reach")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Main entry point for the application."""
    _configure_utf8_io()
    args = parse_args(argv)

    if args.target_level is not None:
        try:
            result = calculate_minecraft_xp(
                current_level=args.current_level,
                target_level=args.target_level,
            )
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
        _print_result(result)
        return 0

    from gui import launch_gui

    return launch_gui()


if __name__ == "__main__":
    raise SystemExit(main())
