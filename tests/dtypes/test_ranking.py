import pytest
from javhar_util.immutables import ZVec

from javhar_ranking.dtypes.ranking import Ranking

ABCD = Ranking[str].of(["A", "B", "C", "D"])


def test_of_keeps_the_order_of_the_items() -> None:
    assert ABCD.items == ZVec(["A", "B", "C", "D"])


def test_duplicate_items_are_rejected() -> None:
    with pytest.raises(ValueError):
        Ranking[str].of(["A", "B", "A"])


def test_empty_ranking_is_allowed() -> None:
    assert len(Ranking[str].of([])) == 0


def test_str() -> None:
    assert str(ABCD) == "Ranking(A, B, C, D)"


def test_len() -> None:
    assert len(ABCD) == 4


@pytest.mark.parametrize(("idx", "item"), [(0, "A"), (3, "D"), (-1, "D"), (-2, "C")])
def test_indexing_returns_an_item(idx: int, item: str) -> None:
    assert ABCD[idx] == item


@pytest.mark.parametrize(
    ("idx", "items"),
    [
        (slice(None, 2), ["A", "B"]),
        (slice(1, 3), ["B", "C"]),
        (slice(-2, None), ["C", "D"]),
    ],
)
def test_slicing_returns_a_ranking(idx: slice, items: list[str]) -> None:
    assert ABCD[idx] == Ranking[str].of(items)


def test_iteration_follows_the_ranking() -> None:
    assert list(ABCD) == ["A", "B", "C", "D"]


def test_contains() -> None:
    assert "C" in ABCD
    assert "E" not in ABCD


def test_equal_rankings_are_equal_and_hash_equal() -> None:
    other = Ranking[str].of(("A", "B", "C", "D"))
    assert ABCD == other
    assert hash(ABCD) == hash(other)


def test_reordering_gives_a_different_ranking() -> None:
    assert ABCD != Ranking[str].of(["B", "A", "C", "D"])
