import pytest
from javhar_util.immutables import ZSet

from javhar_ranking.dtypes.ranking import Ranking
from javhar_ranking.dtypes.segment import Segment

BCD = Ranking[str].of(["B", "C", "D"])
CDB = Ranking[str].of(["C", "D", "B"])
BCD_CDB = Segment[str].of([BCD, CDB])


def test_of_accepts_rankings() -> None:
    assert BCD_CDB.rankings == ZSet([BCD, CDB])


def test_of_accepts_plain_sequences() -> None:
    assert Segment[str].of([("B", "C", "D")]).rankings == ZSet([BCD])


def test_of_item() -> None:
    assert Segment[str].of_item("A").rankings == ZSet([Ranking[str].of(["A"])])


def test_no_rankings_are_rejected() -> None:
    with pytest.raises(ValueError):
        Segment[str].of([])


def test_empty_rankings_are_rejected() -> None:
    with pytest.raises(ValueError):
        Segment[str].of([[]])


def test_rankings_of_different_items_are_rejected() -> None:
    with pytest.raises(ValueError):
        Segment[str].of([("A", "B"), ("C",)])


def test_items() -> None:
    assert BCD_CDB.items == ZSet(["B", "C", "D"])


def test_multiplicity() -> None:
    assert BCD_CDB.multiplicity == 2


def test_arbitrary_is_one_of_the_rankings() -> None:
    assert BCD_CDB.arbitrary in BCD_CDB.rankings


def test_equal_segments_are_equal_and_hash_equal() -> None:
    other = Segment[str].of([CDB, BCD])
    assert BCD_CDB == other
    assert hash(BCD_CDB) == hash(other)
