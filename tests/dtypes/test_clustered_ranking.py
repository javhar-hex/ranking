import pytest
from javhar_util.immutables import ZSet

from javhar_ranking.dtypes.clustered_ranking import ClusteredRanking
from javhar_ranking.dtypes.segmented_ranking import (
    SegmentedRanking,
    SegmentedRankingBuilder,
)


def _chain(items: str) -> SegmentedRanking[str]:
    builder = SegmentedRankingBuilder[str]()
    for item in items:
        builder.add_item(item)
    return builder.build()


def _clustered(*clusters: str, unplaced: str = "") -> ClusteredRanking[str]:
    return ClusteredRanking[str](
        clusters=ZSet(_chain(cluster) for cluster in clusters), unplaced=ZSet(unplaced)
    )


def test_items() -> None:
    assert _clustered("AB", "CD", unplaced="E").items == ZSet("ABCDE")


def test_no_clusters() -> None:
    assert _clustered(unplaced="AB").items == ZSet("AB")


def test_rejects_cluster_of_one_item() -> None:
    with pytest.raises(ValueError):
        _clustered("A")


def test_rejects_item_in_two_clusters() -> None:
    with pytest.raises(ValueError):
        _clustered("AB", "BC")


def test_rejects_item_both_clustered_and_unplaced() -> None:
    with pytest.raises(ValueError):
        _clustered("AB", unplaced="B")
