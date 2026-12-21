import pytest
from javhar_util.immutables import ZSet

from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty
from javhar_ranking.condorcet.core.condorcet_splits import CondorcetSplits
from javhar_ranking.dtypes.split import Split

PENALTY = CondorcetPenalty(value=3)


def _splits(items: str, *tails: str) -> CondorcetSplits[str]:
    return CondorcetSplits[str].of_tails(
        penalty=PENALTY, tails=[list(tail) for tail in tails], items=list(items)
    )


def test_of_tails() -> None:
    splits = _splits("ABCDE", "AC", "BC")
    assert splits.penalty == PENALTY
    assert set(splits.splits) == {
        Split[str].of(head=["B", "D", "E"], tail=["A", "C"]),
        Split[str].of(head=["A", "D", "E"], tail=["B", "C"]),
    }


def test_str() -> None:
    assert str(_splits("AB", "B")) == (
        "CondorcetSplits(penalty=3, splits={Split(head={A}, tail={B})})"
    )


def test_rejects_no_splits() -> None:
    with pytest.raises(ValueError):
        _splits("AB")


def test_rejects_splits_of_different_items() -> None:
    splits = ZSet([Split[str].of(["A"], ["B"]), Split[str].of(["A"], ["C"])])
    with pytest.raises(ValueError):
        CondorcetSplits[str](penalty=PENALTY, splits=splits)


def test_rejects_heads_of_different_sizes() -> None:
    with pytest.raises(ValueError):
        _splits("ABC", "A", "AB")
