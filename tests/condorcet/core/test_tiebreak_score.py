import pytest

from javhar_ranking.condorcet.core.matrix import MatrixBuilder
from javhar_ranking.condorcet.core.penalty import Penalty
from javhar_ranking.condorcet.core.tiebreak_score import TiebreakScore
from javhar_ranking.dtypes.ranking import Ranking


def _score(kemeny: int, borda: int, sign_kemeny: int, sign_borda: int) -> TiebreakScore:
    return TiebreakScore(
        kemeny=Penalty(value=kemeny),
        borda=Penalty(value=borda),
        sign_kemeny=Penalty(value=sign_kemeny),
        sign_borda=Penalty(value=sign_borda),
    )


BASE = _score(1, 1, 1, 1)


def test_of() -> None:
    builder = MatrixBuilder[str](("A", "B", "C", "D"))
    builder.set_entry("A", "B", 2).set_entry("A", "C", 4).set_entry("A", "D", -8)
    builder.set_entry("B", "C", 16).set_entry("B", "D", 32)
    builder.set_entry("C", "D", 64)
    ranking = Ranking[str].of(("A", "B", "C", "D"))
    assert TiebreakScore.of(ranking, builder.build()) == _score(4, 47, 1, 2)


@pytest.mark.parametrize(
    "worse",
    [_score(2, 0, 0, 0), _score(1, 2, 0, 0), _score(1, 1, 2, 0), _score(1, 1, 1, 2)],
)
def test_earlier_field_decides(worse: TiebreakScore) -> None:
    assert BASE < worse
    assert worse > BASE
    assert BASE != worse


def test_equal_scores() -> None:
    assert _score(1, 1, 1, 1) == BASE
    assert not BASE < _score(1, 1, 1, 1)
