import pytest

from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrixBuilder
from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty
from javhar_ranking.condorcet.core.condorcet_tiebreak_score import CondorcetTiebreakScore
from javhar_ranking.dtypes.ranking import Ranking


def _score(
    kemeny: int, borda: int, sign_kemeny: int, sign_borda: int
) -> CondorcetTiebreakScore:
    return CondorcetTiebreakScore(
        kemeny=CondorcetPenalty(value=kemeny),
        borda=CondorcetPenalty(value=borda),
        sign_kemeny=CondorcetPenalty(value=sign_kemeny),
        sign_borda=CondorcetPenalty(value=sign_borda),
    )


BASE = _score(1, 1, 1, 1)


def test_of() -> None:
    builder = CondorcetMatrixBuilder[str](("A", "B", "C", "D"))
    builder.set_entry("A", "B", 1).set_entry("A", "C", 2).set_entry("A", "D", -4)
    builder.set_entry("B", "C", 8).set_entry("B", "D", 16)
    builder.set_entry("C", "D", 32)
    ranking = Ranking[str].of(("A", "B", "C", "D"))
    assert CondorcetTiebreakScore.of(ranking, builder.build()) == _score(4, 47, 1, 2)


@pytest.mark.parametrize(
    "worse",
    [_score(2, 0, 0, 0), _score(1, 2, 0, 0), _score(1, 1, 2, 0), _score(1, 1, 1, 2)],
)
def test_earlier_field_decides(worse: CondorcetTiebreakScore) -> None:
    assert BASE < worse
    assert worse > BASE
    assert BASE != worse


def test_equal_scores() -> None:
    assert _score(1, 1, 1, 1) == BASE
    assert not BASE < _score(1, 1, 1, 1)
