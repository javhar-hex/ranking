import pytest

from javhar_ranking.tournament.duel_score import DuelScore
from javhar_ranking.tournament.score_units import Votes


def _votes(lhs: int, rhs: int) -> DuelScore[Votes]:
    return DuelScore[Votes](lhs=lhs, rhs=rhs)


def test_fields() -> None:
    score = _votes(3, 2)
    assert (score.lhs, score.rhs) == (3, 2)


@pytest.mark.parametrize(("lhs", "rhs"), [(-1, 0), (0, -1)])
def test_negative_scores_are_rejected(lhs: int, rhs: int) -> None:
    with pytest.raises(ValueError):
        _votes(lhs, rhs)


def test_str() -> None:
    assert str(_votes(3, 2)) == "3-2"


def test_add() -> None:
    assert _votes(2, 1) + _votes(4, 3) == _votes(6, 4)


def test_add_in_place() -> None:
    score = _votes(2, 1)
    score += _votes(5, 3)
    assert score == _votes(7, 4)


def test_add_non_score_raises_type_error() -> None:
    with pytest.raises(TypeError):
        _votes(1, 2) + 5  # type: ignore[operator]  # mypy rejects this; we test the runtime guard


def test_swapped() -> None:
    assert _votes(3, 2).swapped == _votes(2, 3)
