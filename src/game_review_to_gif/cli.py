"""CLI entry point for game-review-to-gif."""

import argparse
import re
import sys


def extract_game_id(value: str) -> str | None:
    """Extract game ID from URL or return as-is if already numeric."""
    # Match patterns like /game/live/123 or /analysis/game/live/123
    match = re.search(r"(?:game/live|analysis/game/live)/(\d+)", value)
    if match:
        return match.group(1)
    if value.isdigit():
        return value
    return None


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Capture a Chess.com game review as an animated GIF."
    )
    parser.add_argument(
        "game_id",
        help="Chess.com game ID (e.g. 88286479479) or full analysis URL",
    )
    parser.add_argument(
        "--output",
        "-o",
        default=None,
        help="Output GIF path (default: game_review_<game_id>.gif)",
    )
    parser.add_argument(
        "--duration",
        "-d",
        type=int,
        default=1000,
        help="Frame duration in ms (default: 1000)",
    )
    parser.add_argument(
        "--move-delay",
        type=float,
        default=1.5,
        help="Delay between move advances in seconds (default: 1.5, avoid bot detection)",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browser headless",
    )
    parser.add_argument(
        "--board-only",
        action="store_true",
        help="Capture only board area (smaller GIF)",
    )
    parser.add_argument(
        "--keep-screenshots",
        action="store_true",
        help="Keep temp screenshots after GIF creation",
    )
    return parser.parse_args(args)


def main() -> int:
    """Main entry point."""
    args = parse_args()
    game_id = extract_game_id(args.game_id)
    if not game_id:
        print("Error: Could not extract game ID. Provide a numeric ID or analysis URL.", file=sys.stderr)
        return 1

    if args.output is None:
        args.output = f"game_review_{game_id}.gif"

    # Import here to avoid slow startup if just --help
    from .browser import capture_game_review
    from .gif_builder import build_gif

    screenshots_dir = capture_game_review(
        game_id=game_id,
        headless=args.headless,
        board_only=args.board_only,
        move_delay=args.move_delay,
    )
    if not screenshots_dir:
        return 1

    try:
        build_gif(
            screenshots_dir=screenshots_dir,
            output_path=args.output,
            duration=args.duration,
            keep_screenshots=args.keep_screenshots,
        )
    except Exception as e:
        print(f"Error creating GIF: {e}", file=sys.stderr)
        return 1

    print(f"Created {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
