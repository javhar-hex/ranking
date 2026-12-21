import pytest

from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty
from javhar_ranking.condorcet.core.condorcet_rankings import CondorcetRankings
from javhar_ranking.dtypes.ranking import Ranking

PENALTY = CondorcetPenalty(value=3)


def _rankings(*orders: str) -> CondorcetRankings[str]:
    return CondorcetRankings[str].of(
        penalty=PENALTY, rankings=[list(order) for order in orders], is_truncated=False
    )


def test_of() -> None:
    rankings = _rankings("ABC", "BCA")
    assert rankings.penalty == PENALTY
    assert set(rankings.rankings) == {
        Ranking[str].of(["A", "B", "C"]),
        Ranking[str].of(["B", "C", "A"]),
    }
    assert not rankings.is_truncated


def test_duplicate_rankings_collapse() -> None:
    assert len(_rankings("AB", "AB").rankings) == 1


def test_str() -> None:
    assert str(_rankings("AB")) == (
        "CondorcetRankings(penalty=3, rankings={Ranking(A, B)}, is_truncated=False)"
    )


def test_rejects_no_rankings() -> None:
    with pytest.raises(ValueError):
        _rankings()


def test_rejects_rankings_of_different_items() -> None:
    with pytest.raises(ValueError):
        _rankings("AB", "AC")
