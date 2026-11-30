"""Command-line entry point for StatReel."""

from __future__ import annotations

import argparse
from pathlib import Path

from statreel.clt import simulate_clt
from statreel.render import export_reel


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="statreel",
        description="Create a reproducible vertical explainer about the Central Limit Theorem.",
    )
    parser.add_argument("topic", choices=["clt"], help="statistical concept to animate")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("dist/clt.mp4"),
        help="destination .mp4 or .gif (default: dist/clt.mp4)",
    )
    parser.add_argument("--seed", type=int, default=2026, help="random seed (default: 2026)")
    parser.add_argument(
        "--samples",
        type=int,
        default=40_000,
        help="sample means per sample size (default: 40000)",
    )
    parser.add_argument("--width", type=int, help="output width; defaults depend on format")
    parser.add_argument("--height", type=int, help="output height; defaults depend on format")
    parser.add_argument("--fps", type=int, help="frames per second; defaults depend on format")
    parser.add_argument(
        "--force",
        action="store_true",
        help="replace an existing output file",
    )
    return parser


def main() -> None:
    parser = _parser()
    args = parser.parse_args()
    is_gif = args.output.suffix.lower() == ".gif"
    width = args.width if args.width is not None else (360 if is_gif else 720)
    height = args.height if args.height is not None else (640 if is_gif else 1280)
    fps = args.fps if args.fps is not None else (8 if is_gif else 24)

    try:
        data = simulate_clt(seed=args.seed, repeats=args.samples)
        export_reel(
            data,
            args.output,
            width=width,
            height=height,
            fps=fps,
            force=args.force,
        )
    except (FileExistsError, OSError, RuntimeError, ValueError) as exc:
        parser.error(str(exc))

    print(f"Saved {args.output}")
