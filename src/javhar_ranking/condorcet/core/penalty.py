from __future__ import annotations

import dataclasses as dc


@dc.dataclass(frozen=True, order=True)
class Penalty:
    """
    The cost of arranging items against pairwise preferences: a non-negative integer,
    where lower is better. The penalties of separate pairs add up.
    """

    value: int

    def __post_init__(self) -> None:
        if self.value < 0:
            raise ValueError(f"A penalty must be non-negative, not {self.value}.")

    def __add__(self, other: Penalty) -> Penalty:
        return Penalty(value=self.value + other.value)

    def __str__(self) -> str:
        return str(self.value)


NO_PENALTY = Penalty(value=0)
