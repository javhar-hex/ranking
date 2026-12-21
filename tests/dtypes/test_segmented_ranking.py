import pytest
from javhar_util.immutables import ZSet, ZVec

from javhar_ranking.dtypes.ranking import Ranking
from javhar_ranking.dtypes.segment import Segment
from javhar_ranking.dtypes.segmented_ranking import (
    SegmentedRanking,
    SegmentedRankingBuilder,
)

BCD = Ranking[str].of(["B", "C", "D"])
CDB = Ranking[str].of(["C", "D", "B"])


def _a_bcd_e() -> SegmentedRanking[str]:
    return (
        SegmentedRankingBuilder[str]()
        .add_item("A")
        .add_segment([BCD, CDB])
        .add_item("E")
        .build()
    )


def test_builder_add_item() -> None:
    built = SegmentedRankingBuilder[str]().add_item("A").add_item("B").build()
    assert built.segments == ZVec([Segment[str].of_item("A"), Segment[str].of_item("B")])


def test_builder_add_segment() -> None:
    built = SegmentedRankingBuilder[str]().add_segment([BCD, CDB]).build()
    assert built.segments == ZVec([Segment[str].of([BCD, CDB])])


def test_builder_add_both() -> None:
    assert _a_bcd_e().segments == ZVec(
        [
            Segment[str].of_item("A"),
            Segment[str].of([BCD, CDB]),
            Segment[str].of_item("E"),
        ]
    )


def test_item_in_two_segments_is_rejected() -> None:
    builder = SegmentedRankingBuilder[str]().add_item("B").add_segment([BCD])
    with pytest.raises(ValueError):
        builder.build()


def test_no_segments_is_allowed() -> None:
    assert SegmentedRankingBuilder[str]().build().segments == ZVec([])


def test_multiplicities() -> None:
    assert _a_bcd_e().multiplicities == ZVec([1, 2, 1])


def test_arbitrary_is_one_of_the_full_rankings() -> None:
    assert _a_bcd_e().arbitrary in {
        Ranking[str].of(["A", "B", "C", "D", "E"]),
        Ranking[str].of(["A", "C", "D", "B", "E"]),
    }


def test_arbitrary_is_stable_for_one_object() -> None:
    segmented_ranking = _a_bcd_e()
    assert segmented_ranking.arbitrary == segmented_ranking.arbitrary


def test_items() -> None:
    assert _a_bcd_e().items == ZSet(["A", "B", "C", "D", "E"])
