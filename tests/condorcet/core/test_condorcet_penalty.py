import pytest

from javhar_ranking.condorcet.core.condorcet_penalty import NO_PENALTY, CondorcetPenalty


def test_rejects_negative_value() -> None:
    with pytest.raises(ValueError):
        CondorcetPenalty(value=-1)


def test_add() -> None:
    assert CondorcetPenalty(value=2) + CondorcetPenalty(value=3) == CondorcetPenalty(
        value=5
    )


def test_no_penalty_is_additive_identity() -> None:
    assert NO_PENALTY + CondorcetPenalty(value=4) == CondorcetPenalty(value=4)


def test_order() -> None:
    assert NO_PENALTY < CondorcetPenalty(value=1) < CondorcetPenalty(value=2)


def test_str() -> None:
    assert str(CondorcetPenalty(value=7)) == "7"
