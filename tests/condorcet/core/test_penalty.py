import pytest

from javhar_ranking.condorcet.core.penalty import NO_PENALTY, Penalty


def test_rejects_negative_value() -> None:
    with pytest.raises(ValueError):
        Penalty(value=-1)


def test_add() -> None:
    assert Penalty(value=2) + Penalty(value=3) == Penalty(value=5)


def test_no_penalty_is_additive_identity() -> None:
    assert NO_PENALTY + Penalty(value=4) == Penalty(value=4)


def test_order() -> None:
    assert NO_PENALTY < Penalty(value=1) < Penalty(value=2)


def test_str() -> None:
    assert str(Penalty(value=7)) == "7"
