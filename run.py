from gear_optimizer.optimizer import beam_search, brute_force_search
from gear_optimizer.formatting import format_solutions


def main() -> None:
    teeth = [8, 10, 12, 16, 20, 24, 25, 30, 32, 36, 40, 45, 48, 60]
    target_ratio = 3.75

    print("Mechanical Gear Ratio Optimizer")
    print("=" * 40)
    print(f"Target ratio: {target_ratio}:1")
    print(f"Available gears: {teeth}")
    print("Mode: reduction")
    print()

    print("Brute force search:")
    brute_force_solutions = brute_force_search(
        target_ratio=target_ratio,
        teeth=teeth,
        max_stages=2,
        top_n=10,
        mode="reduction",
        min_pair_ratio=1.1,
        max_pair_ratio=5.0,
    )
    print(format_solutions(brute_force_solutions))

    print()
    print("Beam search:")
    beam_solutions = beam_search(
        target_ratio=target_ratio,
        teeth=teeth,
        max_stages=4,
        beam_width=200,
        top_n=10,
        mode="reduction",
    )
    print(format_solutions(beam_solutions))


if __name__ == "__main__":
    main()
