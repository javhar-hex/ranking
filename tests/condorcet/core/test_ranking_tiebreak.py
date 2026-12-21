from javhar_ranking.condorcet.core.matrix import (
    Matrix,
    MatrixBuilder,
)
from javhar_ranking.condorcet.core.penalty import Penalty
from javhar_ranking.condorcet.core.ranking_tiebreak import (
    RankingTiebreak,
)
from javhar_ranking.condorcet.core.tiebreak_score import TiebreakScore
from javhar_ranking.condorcet.core.tied_rankings import TiedRankings
from javhar_ranking.dtypes.ranking import Ranking

ABCD = Ranking[str].of(["A", "B", "C", "D"])
BCAD = Ranking[str].of(["B", "C", "A", "D"])
CABD = Ranking[str].of(["C", "A", "B", "D"])
PENALTY = Penalty(value=1)


def _matrix() -> Matrix[str]:
    builder = MatrixBuilder[str](["A", "B", "C", "D"])
    builder.set_entry("A", "B", 2).set_entry("A", "C", -2).set_entry("A", "D", 2)
    builder.set_entry("B", "C", 2).set_entry("B", "D", 4)
    builder.set_entry("C", "D", 8)
    return builder.build()


def _tiebreak(*, is_truncated: bool = False) -> RankingTiebreak[str]:
    candidates = TiedRankings[str].of(
        penalty=PENALTY, rankings=[ABCD, BCAD, CABD], is_truncated=is_truncated
    )
    return RankingTiebreak[str](candidates=candidates, matrix=_matrix())


def _score(kemeny: int, borda: int, sign_kemeny: int, sign_borda: int) -> TiebreakScore:
    return TiebreakScore(
        kemeny=Penalty(value=kemeny),
        borda=Penalty(value=borda),
        sign_kemeny=Penalty(value=sign_kemeny),
        sign_borda=Penalty(value=sign_borda),
    )


def test_scores() -> None:
    scores = _tiebreak().scores
    assert scores[ABCD] == _score(1, 6, 1, 3)
    assert scores[BCAD] == _score(1, 2, 1, 1)
    assert scores[CABD] == _score(1, 1, 1, 1)


def test_optimum() -> None:
    assert _tiebreak().optimum == TiedRankings[str].of(
        penalty=PENALTY, rankings=[CABD], is_truncated=False
    )


def test_optimum_keeps_truncation() -> None:
    assert _tiebreak(is_truncated=True).optimum.is_truncated
