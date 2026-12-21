import pytest

from javhar_ranking.tournament.duel import Duel
from javhar_ranking.tournament.duel_score import DuelScore
from javhar_ranking.tournament.score_units import Votes

SCORE = DuelScore[Votes](lhs=3, rhs=2)


def test_fields() -> None:
    duel = Duel(lhs="A", rhs="B", score=SCORE)
    assert (duel.lhs, duel.rhs, duel.score) == ("A", "B", SCORE)


def test_self_duel_is_rejected() -> None:
    with pytest.raises(ValueError):
        Duel(lhs="A", rhs="A", score=SCORE)


def test_str() -> None:
    assert str(Duel(lhs="A", rhs="B", score=SCORE)) == "A 3-2 B"
