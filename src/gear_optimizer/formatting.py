from gear_optimizer.models import GearSolution


def classify_solution(solution: GearSolution) -> str:
    ratio = solution.actual_ratio

    if ratio > 1:
        return "reduction"
    if ratio < 1:
        return "overdrive"
    return "neutral"


def format_solution(solution: GearSolution) -> str:
    parts = []

    for pair in solution.train.pairs:
        parts.append(f"{pair.driven_teeth}/{pair.driver_teeth}")

    formula = " x ".join(parts)
    classification = classify_solution(solution)

    return (
        f"{formula} = {solution.actual_ratio:.6f} | "
        f"target={solution.target_ratio:.6f} | "
        f"error={solution.relative_error_percent:.4f}% | "
        f"stages={solution.train.stages} | "
        f"type={classification}"
    )


def format_solutions(solutions: list[GearSolution]) -> str:
    lines = []

    for index, solution in enumerate(solutions, start=1):
        lines.append(f"{index}. {format_solution(solution)}")

    return "\n".join(lines)
