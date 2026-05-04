from itertools import product
from math import log
from typing import List, Sequence

from gear_optimizer.models import GearPair, GearTrain, GearSolution


def validate_teeth(teeth: Sequence[int]) -> List[int]:
    if not teeth:
        raise ValueError("Gear teeth list cannot be empty.")

    unique_teeth = sorted(set(teeth))

    for value in unique_teeth:
        if not isinstance(value, int):
            raise TypeError("Every gear tooth count must be an integer.")
        if value < 6:
            raise ValueError("Gear tooth count must be at least 6.")

    return unique_teeth


def validate_target_ratio(target_ratio: float) -> float:
    if target_ratio <= 0:
        raise ValueError("Target ratio must be positive.")
    return float(target_ratio)


def build_all_pairs(
    teeth: Sequence[int],
    allow_same_gear: bool = False,
    min_pair_ratio: float | None = None,
    max_pair_ratio: float | None = None,
    mode: str = "any",
) -> List[GearPair]:
    clean_teeth = validate_teeth(teeth)

    if mode not in {"any", "reduction", "overdrive"}:
        raise ValueError("mode must be one of: any, reduction, overdrive.")

    pairs: List[GearPair] = []

    for driver, driven in product(clean_teeth, clean_teeth):
        if not allow_same_gear and driver == driven:
            continue

        pair = GearPair(driver_teeth=driver, driven_teeth=driven)

        if mode == "reduction" and pair.ratio <= 1:
            continue

        if mode == "overdrive" and pair.ratio >= 1:
            continue

        if min_pair_ratio is not None and pair.ratio < min_pair_ratio:
            continue

        if max_pair_ratio is not None and pair.ratio > max_pair_ratio:
            continue

        pairs.append(pair)

    return pairs


def canonical_signature(train: GearTrain) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(pair.as_tuple() for pair in train.pairs))


def deduplicate_solutions(solutions: List[GearSolution], top_n: int) -> List[GearSolution]:
    unique: List[GearSolution] = []
    seen = set()

    for solution in solutions:
        signature = canonical_signature(solution.train)

        if signature in seen:
            continue

        seen.add(signature)
        unique.append(solution)

        if len(unique) >= top_n:
            break

    return unique


def brute_force_search(
    target_ratio: float,
    teeth: Sequence[int],
    max_stages: int = 3,
    top_n: int = 10,
    allow_same_gear: bool = False,
    min_pair_ratio: float | None = None,
    max_pair_ratio: float | None = None,
    mode: str = "any",
) -> List[GearSolution]:
    target_ratio = validate_target_ratio(target_ratio)

    if max_stages < 1:
        raise ValueError("max_stages must be at least 1.")

    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    pairs = build_all_pairs(
        teeth=teeth,
        allow_same_gear=allow_same_gear,
        min_pair_ratio=min_pair_ratio,
        max_pair_ratio=max_pair_ratio,
        mode=mode,
    )

    solutions: List[GearSolution] = []

    for stages in range(1, max_stages + 1):
        for combo in product(pairs, repeat=stages):
            train = GearTrain(pairs=tuple(combo))
            solutions.append(GearSolution(train=train, target_ratio=target_ratio))

    solutions.sort(key=lambda solution: solution.score)
    return deduplicate_solutions(solutions, top_n)


def beam_search(
    target_ratio: float,
    teeth: Sequence[int],
    max_stages: int = 4,
    beam_width: int = 100,
    top_n: int = 10,
    allow_same_gear: bool = False,
    mode: str = "any",
) -> List[GearSolution]:
    target_ratio = validate_target_ratio(target_ratio)

    if max_stages < 1:
        raise ValueError("max_stages must be at least 1.")

    if beam_width < 1:
        raise ValueError("beam_width must be at least 1.")

    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    pairs = build_all_pairs(
        teeth=teeth,
        allow_same_gear=allow_same_gear,
        mode=mode,
    )

    target_log = log(target_ratio)

    states: List[GearTrain] = [GearTrain(pairs=tuple())]
    all_solutions: List[GearSolution] = []

    for _ in range(max_stages):
        next_states: List[GearTrain] = []

        for state in states:
            for pair in pairs:
                new_train = GearTrain(pairs=state.pairs + (pair,))
                next_states.append(new_train)

        next_states.sort(
            key=lambda train: (
                abs(log(train.ratio) - target_log),
                train.stages,
                train.teeth_count(),
            )
        )

        states = next_states[:beam_width]

        for train in states:
            all_solutions.append(GearSolution(train=train, target_ratio=target_ratio))

    all_solutions.sort(key=lambda solution: solution.score)
    return deduplicate_solutions(all_solutions, top_n)
