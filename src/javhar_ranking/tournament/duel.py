from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable

from javhar_ranking.tournament.duel_score import DuelScore


@dc.dataclass(frozen=True, kw_only=True)
class Duel[Participant: Hashable, ScoreUnit]:
    """
    A duel between two distinct participants, `lhs` and `rhs`, and its score from the
    point of view of `lhs`: `score.lhs` is what `lhs` scored.
    """

    lhs: Participant
    rhs: Participant
    score: DuelScore[ScoreUnit]

    def __post_init__(self) -> None:
        if self.lhs == self.rhs:
            raise ValueError(f"A participant cannot duel itself: {self.lhs}")

    def __str__(self) -> str:
        return f"{self.lhs} {self.score} {self.rhs}"
