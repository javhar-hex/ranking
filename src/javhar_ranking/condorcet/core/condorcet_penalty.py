from __future__ import annotations

import dataclasses as dc


@dc.dataclass(frozen=True, order=True)
class CondorcetPenalty:
    r"""
    The penalty of arranging items against the preferences of a Condorcet matrix $M$:
    a sum of pair penalties, where ranking $i$ ahead of $j$ costs $\max(0, -M_{ij})$.
    Matrix entries are integers, so penalties are non-negative integers.
    """

    value: int

    def __post_init__(self) -> None:
        if self.value < 0:
            raise ValueError(f"A penalty must be non-negative, not {self.value}.")

    def __add__(self, other: CondorcetPenalty) -> CondorcetPenalty:
        return CondorcetPenalty(value=self.value + other.value)

    def __str__(self) -> str:
        return str(self.value)


NO_PENALTY = CondorcetPenalty(value=0)
