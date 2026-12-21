from __future__ import annotations

import dataclasses as dc


@dc.dataclass(frozen=True, kw_only=True)
class DuelScore[ScoreUnit]:
    """
    The score of a matchup: lhs versus rhs, counted in the unit `ScoreUnit`, such as
    votes or matches. `ScoreUnit` exists only for the type checker, so that scores
    counting different things cannot be mixed.

    The score supports the + and += operators.
    """

    lhs: int
    rhs: int

    def __post_init__(self) -> None:
        if self.lhs < 0 or self.rhs < 0:
            raise ValueError(
                f"A score cannot be negative: lhs={self.lhs}, rhs={self.rhs}"
            )

    def __str__(self) -> str:
        return f"{self.lhs}-{self.rhs}"

    def __add__(self, other: DuelScore[ScoreUnit]) -> DuelScore[ScoreUnit]:
        # Typing `other` lets mypy reject a score in another unit; the runtime check
        # keeps Python's usual TypeError for untyped callers, e.g. `score + 5`.
        if not isinstance(other, DuelScore):
            return NotImplemented
        return DuelScore[ScoreUnit](lhs=self.lhs + other.lhs, rhs=self.rhs + other.rhs)

    @property
    def swapped(self) -> DuelScore[ScoreUnit]:
        """
        The same score from the point of view of the other participant.
        """
        return DuelScore[ScoreUnit](lhs=self.rhs, rhs=self.lhs)
