import pytest

from javhar_ranking.format.ranked_outcome import (
    LOSS,
    TIE,
    VIOLATING_LOSS,
    VIOLATING_WIN,
    WIN,
    RankedOutcome,
)
from javhar_ranking.tournament.duel_score import DuelScore
from javhar_ranking.tournament.score_units import Votes


@pytest.mark.parametrize(
    ("lhs", "rhs", "ranked_above", "expected"),
    [
        (2, 1, True, WIN),
        (2, 1, False, VIOLATING_WIN),
        (1, 2, False, LOSS),
        (1, 2, True, VIOLATING_LOSS),
        (1, 1, True, TIE),
        (1, 1, False, TIE),
    ],
)
def test_of(lhs: int, rhs: int, ranked_above: bool, expected: RankedOutcome) -> None:
    score = DuelScore[Votes](lhs=lhs, rhs=rhs)
    assert RankedOutcome.of(score, ranked_above=ranked_above) == expected
