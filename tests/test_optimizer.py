import pytest

from gear_optimizer.models import GearPair, GearTrain
from gear_optimizer.optimizer import (
    beam_search,
    brute_force_search,
    build_all_pairs,
    validate_target_ratio,
    validate_teeth,
)


def test_gear_pair_ratio():
    pair = GearPair(driver_teeth=12, driven_teeth=45)
    assert pair.ratio == pytest.approx(3.75)


def test_gear_train_ratio_multiplies_stages():
    train = GearTrain(
        pairs=(
            GearPair(driver_teeth=12, driven_teeth=36),
            GearPair(driver_teeth=20, driven_teeth=25),
        )
    )

    assert train.ratio == pytest.approx(3.75)


def test_validate_teeth_sorts_and_removes_duplicates():
    assert validate_teeth([40, 12, 20, 12]) == [12, 20, 40]


def test_validate_teeth_rejects_too_small_gear():
    with pytest.raises(ValueError):
        validate_teeth([5, 12, 20])


def test_validate_target_ratio_rejects_zero_or_negative():
    with pytest.raises(ValueError):
        validate_target_ratio(0)

    with pytest.raises(ValueError):
        validate_target_ratio(-2)


def test_build_all_pairs():
    pairs = build_all_pairs([10, 20])

    assert len(pairs) == 2
    assert GearPair(10, 20) in pairs
    assert GearPair(20, 10) in pairs


def test_brute_force_finds_exact_single_stage_solution():
    solutions = brute_force_search(
        target_ratio=3.75,
        teeth=[12, 20, 36, 45],
        max_stages=1,
        top_n=3,
    )

    assert solutions[0].actual_ratio == pytest.approx(3.75)
    assert solutions[0].relative_error_percent == pytest.approx(0)


def test_brute_force_finds_exact_two_stage_solution():
    solutions = brute_force_search(
        target_ratio=3.75,
        teeth=[12, 20, 25, 36],
        max_stages=2,
        top_n=5,
    )

    assert solutions[0].actual_ratio == pytest.approx(3.75)
    assert solutions[0].relative_error_percent == pytest.approx(0)


def test_beam_search_returns_good_solution():
    solutions = beam_search(
        target_ratio=3.75,
        teeth=[12, 20, 25, 36, 45],
        max_stages=3,
        beam_width=50,
        top_n=5,
    )

    assert len(solutions) == 5
    assert solutions[0].relative_error_percent < 0.001


def test_solution_sorting_prefers_low_error():
    solutions = brute_force_search(
        target_ratio=4.0,
        teeth=[10, 20, 40],
        max_stages=1,
        top_n=1,
    )

    assert solutions[0].actual_ratio == pytest.approx(4.0)
def test_build_all_pairs_rejects_same_gear_by_default():
    pairs = build_all_pairs([10, 20])

    assert GearPair(10, 10) not in pairs
    assert GearPair(20, 20) not in pairs


def test_build_all_pairs_can_allow_same_gear():
    pairs = build_all_pairs([10, 20], allow_same_gear=True)

    assert GearPair(10, 10) in pairs
    assert GearPair(20, 20) in pairs


def test_reduction_mode_only_returns_ratios_above_one():
    pairs = build_all_pairs([10, 20, 40], mode="reduction")

    assert all(pair.ratio > 1 for pair in pairs)


def test_overdrive_mode_only_returns_ratios_below_one():
    pairs = build_all_pairs([10, 20, 40], mode="overdrive")

    assert all(pair.ratio < 1 for pair in pairs)


def test_invalid_mode_is_rejected():
    with pytest.raises(ValueError):
        build_all_pairs([10, 20], mode="wrong")


def test_brute_force_deduplicates_reordered_trains():
    solutions = brute_force_search(
        target_ratio=3.75,
        teeth=[8, 10, 12, 20, 24, 30],
        max_stages=2,
        top_n=20,
        mode="reduction",
    )

    signatures = []
    for solution in solutions:
        signature = tuple(sorted(pair.as_tuple() for pair in solution.train.pairs))
        signatures.append(signature)

    assert len(signatures) == len(set(signatures))
