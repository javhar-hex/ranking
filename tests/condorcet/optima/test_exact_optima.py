from itertools import combinations

import pytest

from javhar_ranking.condorcet.core.matrix import MatrixBuilder
from javhar_ranking.condorcet.core.penalty import Penalty
from javhar_ranking.condorcet.core.tied_rankings import TiedRankings
from javhar_ranking.condorcet.core.tied_splits import TiedSplits
from javhar_ranking.condorcet.optima.exact_optima import ExactOptima

ITEMS = "ABCDE"


def _optima(entries: dict[str, int]) -> ExactOptima[str]:
    builder = MatrixBuilder[str](list(ITEMS))
    for pair, value in entries.items():
        builder.set_entry(pair[0], pair[1], value)
    return ExactOptima[str](matrix=builder.build())


COMPLICATED = _optima(
    {"AB": -8, "AC": 4, "AD": 2, "AE": -16, "BC": -256}
    | {"BD": -64, "BE": 1024, "CD": -32, "CE": 512, "DE": -128}
)
CYCLE = _optima(
    {"AB": 1, "AC": 1, "AD": -1, "AE": -1, "BC": 1}
    | {"BD": 1, "BE": -1, "CD": 1, "CE": 1, "DE": 1}
)
CYCLE_ORDERS = ["ABCDE", "BCDEA", "CDEAB", "DEABC", "EABCD"]


def _rankings(
    penalty: int, orders: list[str], *, is_truncated: bool = False
) -> TiedRankings[str]:
    return TiedRankings[str].of(
        penalty=Penalty(value=penalty),
        rankings=[list(order) for order in orders],
        is_truncated=is_truncated,
    )


def _splits(penalty: int, tails: list[str]) -> TiedSplits[str]:
    return TiedSplits[str].of_tails(
        penalty=Penalty(value=penalty),
        tails=[list(tail) for tail in tails],
        items=list(ITEMS),
    )


def test_unique_optimal_ranking() -> None:
    assert COMPLICATED.rankings() == _rankings(50, ["CBEAD"])


@pytest.mark.parametrize("max_num", [None, 5, 6])
def test_all_optimal_rankings(max_num: int | None) -> None:
    assert CYCLE.rankings(max_num) == _rankings(3, CYCLE_ORDERS)


@pytest.mark.parametrize("max_num", [1, 2, 3, 4])
def test_truncated_rankings(max_num: int) -> None:
    rankings = CYCLE.rankings(max_num)
    assert rankings.penalty == Penalty(value=3)
    assert rankings.is_truncated
    assert len(rankings.rankings) == max_num
    orders = {"".join(ranking) for ranking in rankings.rankings}
    assert orders <= set(CYCLE_ORDERS)


def test_rejects_max_num_below_one() -> None:
    with pytest.raises(ValueError):
        CYCLE.rankings(0)


@pytest.mark.parametrize(
    ("head_size", "penalty", "tail"),
    [(1, 12, "BCDE"), (2, 28, "BDE"), (3, 50, "AD"), (4, 3, "A")],
)
def test_unique_optimal_split(head_size: int, penalty: int, tail: str) -> None:
    assert COMPLICATED.splits(head_size) == _splits(penalty, [tail])


@pytest.mark.parametrize(("head_size", "penalty"), [(1, 2), (2, 3), (3, 3), (4, 2)])
def test_all_optimal_splits(head_size: int, penalty: int) -> None:
    tails = ["".join(tail) for tail in combinations(ITEMS, len(ITEMS) - head_size)]
    assert CYCLE.splits(head_size) == _splits(penalty, tails)


@pytest.mark.parametrize(("head_size", "tail"), [(0, ITEMS), (5, "")])
def test_trivial_split(head_size: int, tail: str) -> None:
    assert COMPLICATED.splits(head_size) == _splits(0, [tail])


@pytest.mark.parametrize("head_size", [-1, 6])
def test_rejects_head_size_out_of_range(head_size: int) -> None:
    with pytest.raises(ValueError):
        COMPLICATED.splits(head_size)
