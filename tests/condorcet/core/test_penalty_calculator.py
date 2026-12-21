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
    [("ABC", 1), ("ACB", 3), ("BAC", 2), ("BCA", 1), ("CAB", 2), ("CBA", 3)],
)
def test_ranking_penalty(order: str, penalty: int) -> None:
    ranking = Ranking[str].of(list(order))
    assert ranking_penalty(ranking, MATRIX) == Penalty(value=penalty)


@pytest.mark.parametrize(
    ("head", "tail", "penalty"),
    [
        ("A", "BC", 1),
        ("B", "AC", 1),
        ("C", "AB", 2),
        ("AB", "C", 1),
        ("AC", "B", 2),
        ("BC", "A", 1),
    ],
)
def test_split_penalty(head: str, tail: str, penalty: int) -> None:
    split = Split[str].of(list(head), list(tail))
    assert split_penalty(split, MATRIX) == Penalty(value=penalty)


def test_ranking_of_some_items() -> None:
    ranking = Ranking[str].of(["A", "C"])
    assert ranking_penalty(ranking, MATRIX) == Penalty(value=1)


def test_empty_split_has_no_penalty() -> None:
    split = Split[str].of([], ["A", "B", "C"])
    assert split_penalty(split, MATRIX) == Penalty(value=0)
