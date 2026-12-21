import pytest
from javhar_util.immutables import ZSet

from javhar_ranking.dtypes.split import Split


def test_of_converts_iterables_to_sets() -> None:
    split = Split[str].of(head=["A", "B"], tail=["C", "D", "E"])
    assert split.head == ZSet(["A", "B"])
    assert split.tail == ZSet(["C", "D", "E"])


def test_overlapping_head_and_tail_are_rejected() -> None:
    with pytest.raises(ValueError):
        Split[str].of(head=["A", "B"], tail=["B", "C"])


def test_empty_head_is_allowed() -> None:
    assert len(Split[str].of(head=[], tail=["A"]).head) == 0


def test_empty_tail_is_allowed() -> None:
    assert len(Split[str].of(head=["A"], tail=[]).tail) == 0


def test_str() -> None:
    assert str(Split[str].of(head=["A"], tail=[])) == "Split(head={A}, tail={})"


def test_equal_splits_are_equal_and_hash_equal() -> None:
    lhs = Split[str].of(head=["A", "B"], tail=["C"])
    rhs = Split[str].of(head=["B", "A"], tail=["C"])
    assert lhs == rhs
    assert hash(lhs) == hash(rhs)


def test_swapping_head_and_tail_gives_a_different_split() -> None:
    assert Split[str].of(head=["A"], tail=["B"]) != Split[str].of(head=["B"], tail=["A"])
