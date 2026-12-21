import dataclasses as dc

import pytest
from javhar_util.immutables import ZSet

from javhar_ranking.condorcet.core.matrix import (
    Matrix,
    MatrixBuilder,
)
from javhar_ranking.condorcet.optima.exact_optima import ExactOptima
from javhar_ranking.condorcet.optima.optima import Optima
from javhar_ranking.condorcet.optima.optimal_ranking import (
    OptimalRanking,
)
from javhar_ranking.dtypes.ranking import Ranking
from javhar_ranking.dtypes.segmented_ranking import SegmentedRanking


def _matrix(entries: dict[str, int]) -> Matrix[str]:
    builder = MatrixBuilder[str](list("abcdexyz"))
    for pair, value in entries.items():
        builder.set_entry(pair[0], pair[1], value)
    return builder.build()


# a > {b, c, d} > e, where b > c > d > b is a cycle; x > y; z only ties.
ENTRIES = {"ab": 1, "ac": 1, "ad": 1, "bc": 1, "cd": 1, "db": 1}
ENTRIES |= {"be": 1, "ce": 1, "de": 1, "xy": 1}


def _ranking(*, tiebreak: bool) -> OptimalRanking[str]:
    return OptimalRanking[str](
        matrix=_matrix(ENTRIES), optima=ExactOptima, tiebreak=tiebreak
    )


def _orders(ranking: SegmentedRanking[str]) -> list[set[str]]:
    return [
        {"".join(order) for order in segment.rankings} for segment in ranking.segments
    ]


def _cluster_orders(optimal: OptimalRanking[str]) -> list[list[set[str]]]:
    return sorted((_orders(cluster) for cluster in optimal.ranking.clusters), key=len)


def test_unplaced() -> None:
    assert _ranking(tiebreak=False).ranking.unplaced == ZSet("z")


def test_clusters_without_tiebreak() -> None:
    assert _cluster_orders(_ranking(tiebreak=False)) == [
        [{"x"}, {"y"}],
        [{"a"}, {"bcd", "cdb", "dbc"}, {"e"}],
    ]


@pytest.mark.parametrize(
    ("tiebreak", "cycle_orders"), [(False, {"abc", "bca", "cab"}), (True, {"cab"})]
)
def test_tiebreak_narrows_an_uneven_cycle(
    tiebreak: bool, cycle_orders: set[str]
) -> None:
    uneven = {"ab": 2, "ac": -2, "ad": 2, "bc": 2, "bd": 4, "cd": 8}
    optimal = OptimalRanking[str](
        matrix=_matrix(uneven), optima=ExactOptima, tiebreak=tiebreak
    )
    (cluster,) = optimal.ranking.clusters
    assert _orders(cluster) == [cycle_orders, {"d"}]


@pytest.mark.parametrize(
    ("others", "ahead"), [("ab", {"x"}), ("abc", {"x", "y"}), ("abcd", {"y"})]
)
def test_one_lopsided_violation_weighs_as_much_as_three_narrow_ones(
    others: str, ahead: set[str]
) -> None:
    # x beats y 6-1. Ranking x ahead of y goes against one 4-3 score for each of the
    # others, because each of them loses to y and beats x.
    entries = {"xy": 5} | {f"y{o}": 1 for o in others} | {f"{o}x": 1 for o in others}
    optimal = OptimalRanking[str](
        matrix=_matrix(entries), optima=ExactOptima, tiebreak=False
    )
    (cluster,) = optimal.ranking.clusters
    (orders,) = _orders(cluster)
    assert {"x" if o.index("x") < o.index("y") else "y" for o in orders} == ahead


@dc.dataclass(frozen=True, kw_only=True)
class _CountingOptima:
    """Records the size of every matrix it is asked to optimize."""

    sizes: list[int]

    def __call__(self, *, matrix: Matrix[str]) -> Optima[str]:
        self.sizes.append(matrix.num_items)
        return ExactOptima[str](matrix=matrix)


def test_optima_only_see_components_of_more_than_one() -> None:
    counting = _CountingOptima(sizes=[])
    optimal = OptimalRanking[str](
        matrix=_matrix(ENTRIES), optima=counting, tiebreak=False
    )
    assert len(optimal.ranking.clusters) == 2
    assert counting.sizes == [3]


def test_single_cluster_order() -> None:
    optimal = OptimalRanking[str](
        matrix=_matrix({"ab": 1, "bc": 1}), optima=ExactOptima, tiebreak=True
    )
    (cluster,) = optimal.ranking.clusters
    assert cluster.arbitrary == Ranking[str].of("abc")
