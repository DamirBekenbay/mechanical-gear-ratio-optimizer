from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class GearPair:
    driver_teeth: int
    driven_teeth: int

    @property
    def ratio(self) -> float:
        return self.driven_teeth / self.driver_teeth

    def as_tuple(self) -> Tuple[int, int]:
        return self.driver_teeth, self.driven_teeth


@dataclass(frozen=True)
class GearTrain:
    pairs: Tuple[GearPair, ...]

    @property
    def ratio(self) -> float:
        result = 1.0
        for pair in self.pairs:
            result *= pair.ratio
        return result

    @property
    def stages(self) -> int:
        return len(self.pairs)

    def teeth_count(self) -> int:
        return sum(pair.driver_teeth + pair.driven_teeth for pair in self.pairs)


@dataclass(frozen=True)
class GearSolution:
    train: GearTrain
    target_ratio: float

    @property
    def actual_ratio(self) -> float:
        return self.train.ratio

    @property
    def absolute_error(self) -> float:
        return abs(self.actual_ratio - self.target_ratio)

    @property
    def relative_error_percent(self) -> float:
        return self.absolute_error / self.target_ratio * 100

    @property
    def score(self) -> float:
        """
        Lower is better.

        Main priority:
        1. minimize relative error
        2. prefer fewer stages
        3. prefer fewer total teeth, meaning smaller mechanism
        """
        return (
            self.relative_error_percent * 1000
            + self.train.stages * 0.1
            + self.train.teeth_count() * 0.0001
        )