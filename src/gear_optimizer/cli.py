import argparse

from gear_optimizer.export import export_solutions_to_csv
from gear_optimizer.formatting import format_solutions
from gear_optimizer.optimizer import beam_search, brute_force_search


GEAR_PRESETS = {
    "lego": [8, 12, 16, 20, 24, 28, 36, 40],
    "vex": [12, 36, 60, 84],
    "robot_common": [8, 10, 12, 16, 20, 24, 25, 30, 32, 36, 40, 45, 48, 60],
}


def parse_teeth(raw: str) -> list[int]:
    if not raw.strip():
        raise ValueError("Teeth list cannot be empty.")

    values = []

    for item in raw.split(","):
        item = item.strip()

        if not item:
            continue

        values.append(int(item))

    if not values:
        raise ValueError("Teeth list cannot be empty.")

    return values


def resolve_teeth(args: argparse.Namespace) -> list[int]:
    if args.teeth:
        return parse_teeth(args.teeth)

    return GEAR_PRESETS[args.preset]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Mechanical Gear Ratio Optimizer"
    )

    parser.add_argument(
        "--target",
        type=float,
        required=True,
        help="Desired gear ratio, for example 3.75",
    )

    parser.add_argument(
        "--teeth",
        type=str,
        default="",
        help="Comma-separated gear teeth list, for example 8,12,20,36,60",
    )

    parser.add_argument(
        "--preset",
        choices=sorted(GEAR_PRESETS.keys()),
        default="robot_common",
        help="Use a predefined gear set if --teeth is not provided",
    )

    parser.add_argument(
        "--algorithm",
        choices=["brute", "beam"],
        default="beam",
        help="Search algorithm",
    )

    parser.add_argument(
        "--mode",
        choices=["any", "reduction", "overdrive"],
        default="reduction",
        help="Gear mode",
    )

    parser.add_argument(
        "--max-stages",
        type=int,
        default=3,
        help="Maximum number of gear stages",
    )

    parser.add_argument(
        "--top-n",
        type=int,
        default=10,
        help="Number of best solutions to show",
    )

    parser.add_argument(
        "--beam-width",
        type=int,
        default=200,
        help="Beam width for beam search",
    )

    parser.add_argument(
        "--csv",
        type=str,
        default="",
        help="Optional path to export results as CSV",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    teeth = resolve_teeth(args)

    if args.algorithm == "brute":
        solutions = brute_force_search(
            target_ratio=args.target,
            teeth=teeth,
            max_stages=args.max_stages,
            top_n=args.top_n,
            mode=args.mode,
        )
    else:
        solutions = beam_search(
            target_ratio=args.target,
            teeth=teeth,
            max_stages=args.max_stages,
            beam_width=args.beam_width,
            top_n=args.top_n,
            mode=args.mode,
        )

    print("Mechanical Gear Ratio Optimizer")
    print("=" * 40)
    print(f"Target ratio: {args.target}:1")
    print(f"Algorithm: {args.algorithm}")
    print(f"Mode: {args.mode}")
    print(f"Available gears: {teeth}")
    print()

    print(format_solutions(solutions))

    if args.csv:
        path = export_solutions_to_csv(solutions, args.csv)
        print()
        print(f"CSV exported to: {path}")


if __name__ == "__main__":
    main()
