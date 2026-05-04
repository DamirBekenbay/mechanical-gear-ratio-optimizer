from pathlib import Path

import pytest

from gear_optimizer.cli import GEAR_PRESETS, parse_teeth
from gear_optimizer.export import export_solutions_to_csv
from gear_optimizer.optimizer import brute_force_search


def test_parse_teeth_from_comma_separated_string():
    assert parse_teeth("8, 12,20, 36") == [8, 12, 20, 36]


def test_parse_teeth_rejects_empty_input():
    with pytest.raises(ValueError):
        parse_teeth("")


def test_presets_exist():
    assert "lego" in GEAR_PRESETS
    assert "vex" in GEAR_PRESETS
    assert "robot_common" in GEAR_PRESETS


def test_export_solutions_to_csv(tmp_path: Path):
    solutions = brute_force_search(
        target_ratio=3.75,
        teeth=[8, 12, 20, 30],
        max_stages=2,
        top_n=3,
        mode="reduction",
    )

    output_path = tmp_path / "solutions.csv"
    export_solutions_to_csv(solutions, str(output_path))

    assert output_path.exists()

    content = output_path.read_text(encoding="utf-8")

    assert "rank" in content
    assert "gear_train" in content
    assert "target_ratio" in content
    assert "relative_error_percent" in content
