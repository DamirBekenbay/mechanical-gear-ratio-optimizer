import csv
from pathlib import Path

from gear_optimizer.models import GearSolution


def export_solutions_to_csv(solutions: list[GearSolution], output_path: str) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow(
            [
                "rank",
                "gear_train",
                "target_ratio",
                "actual_ratio",
                "absolute_error",
                "relative_error_percent",
                "stages",
                "total_teeth",
            ]
        )

        for index, solution in enumerate(solutions, start=1):
            gear_train = " x ".join(
                f"{pair.driven_teeth}/{pair.driver_teeth}"
                for pair in solution.train.pairs
            )

            writer.writerow(
                [
                    index,
                    gear_train,
                    f"{solution.target_ratio:.6f}",
                    f"{solution.actual_ratio:.6f}",
                    f"{solution.absolute_error:.6f}",
                    f"{solution.relative_error_percent:.6f}",
                    solution.train.stages,
                    solution.train.teeth_count(),
                ]
            )

    return path
