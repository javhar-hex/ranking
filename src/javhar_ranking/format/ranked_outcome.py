from __future__ import annotations

from enum import Enum

from javhar_ranking.tournament.duel_score import DuelScore


class RankedOutcome(Enum):
    """
    The result of a duel, read against a ranking of the participants. A violating win
    or loss is one that contradicts the ranking: a lower-ranked participant beating a
    higher-ranked one.
    """

    WIN = "win"
    LOSS = "loss"
    TIE = "tie"
    VIOLATING_WIN = "violating_win"
    VIOLATING_LOSS = "violating_loss"

    @classmethod
    def of[ScoreUnit](
        cls, score: DuelScore[ScoreUnit], *, ranked_above: bool
    ) -> RankedOutcome:
        """
        The outcome of `score`, from the point of view of its `lhs`, given whether
        `lhs` is ranked above its opponent.
        """
        if score.lhs > score.rhs:
            return RankedOutcome.WIN if ranked_above else RankedOutcome.VIOLATING_WIN
        elif score.lhs < score.rhs:
            return RankedOutcome.VIOLATING_LOSS if ranked_above else RankedOutcome.LOSS
        else:
            return RankedOutcome.TIE


WIN = RankedOutcome.WIN
LOSS = RankedOutcome.LOSS
TIE = RankedOutcome.TIE
VIOLATING_WIN = RankedOutcome.VIOLATING_WIN
VIOLATING_LOSS = RankedOutcome.VIOLATING_LOSS
