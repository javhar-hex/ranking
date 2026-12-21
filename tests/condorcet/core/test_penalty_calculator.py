import pytest
from javhar_util.immutables import ZVec

from javhar_ranking.condorcet.core.matrix import Matrix
from javhar_ranking.condorcet.core.penalty import Penalty
from javhar_ranking.condorcet.core.penalty_calculator import (
    ranking_penalty,
    split_penalty,
)
from javhar_ranking.dtypes.ranking import Ranking
from javhar_ranking.dtypes.split import Split

MATRIX = Matrix[str](
    items=ZVec(["A", "B", "C"]),
    entries=ZVec(ZVec(row) for row in [[0, 1, -2], [-1, 0, 4], [2, -4, 0]]),
)


@pytest.mark.parametrize(
    ("order", "penalty"),
    [("ABC", 2), ("ACB", 6), ("BAC", 3), ("BCA", 1), ("CAB", 4), ("CBA", 5)],
)
def test_ranking_penalty(order: str, penalty: int) -> None:
    ranking = Ranking[str].of(list(order))
    assert ranking_penalty(ranking, MATRIX) == Penalty(value=penalty)


@pytest.mark.parametrize(
    ("head", "tail", "penalty"),
    [
        ("A", "BC", 2),
        ("B", "AC", 1),
        ("C", "AB", 4),
        ("AB", "C", 2),
        ("AC", "B", 4),
        ("BC", "A", 1),
    ],
)
def test_split_penalty(head: str, tail: str, penalty: int) -> None:
    split = Split[str].of(list(head), list(tail))
    assert split_penalty(split, MATRIX) == Penalty(value=penalty)


def test_ranking_of_some_items() -> None:
    ranking = Ranking[str].of(["A", "C"])
    assert ranking_penalty(ranking, MATRIX) == Penalty(value=2)


def test_empty_split_has_no_penalty() -> None:
    split = Split[str].of([], ["A", "B", "C"])
    assert split_penalty(split, MATRIX) == Penalty(value=0)
