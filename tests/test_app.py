import pandas as pd

from gear_optimizer.optimizer import brute_force_search
from gear_optimizer_app.app import build_results_dataframe, run_search


def test_run_search_with_brute_algorithm():
    solutions = run_search(
        target_ratio=3.75,
        teeth=[8, 12, 20, 30],
        algorithm="brute",
        mode="reduction",
        max_stages=2,
        top_n=3,
        beam_width=100,
    )

    assert len(solutions) == 3
    assert solutions[0].actual_ratio == 3.75


def test_run_search_with_beam_algorithm():
    solutions = run_search(
        target_ratio=3.75,
        teeth=[8, 12, 20, 30],
        algorithm="beam",
        mode="reduction",
        max_stages=2,
        top_n=3,
        beam_width=100,
    )

    assert len(solutions) == 3
    assert solutions[0].relative_error_percent == 0


def test_build_results_dataframe():
    solutions = brute_force_search(
        target_ratio=3.75,
        teeth=[8, 12, 20, 30],
        max_stages=2,
        top_n=3,
        mode="reduction",
    )

    df = build_results_dataframe(solutions)

    assert isinstance(df, pd.DataFrame)
    assert "Gear train" in df.columns
    assert "Error (%)" in df.columns
    assert len(df) == 3
