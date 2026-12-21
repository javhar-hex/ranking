from javhar_ranking.condorcet.core.condorcet_matrix import (
    CondorcetMatrix,
    CondorcetMatrixBuilder,
)
from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty
from javhar_ranking.condorcet.core.condorcet_ranking_tiebreak import (
    CondorcetRankingTiebreak,
)
from javhar_ranking.condorcet.core.condorcet_rankings import CondorcetRankings
from javhar_ranking.condorcet.core.condorcet_tiebreak_score import CondorcetTiebreakScore
from javhar_ranking.dtypes.ranking import Ranking

ABCD = Ranking[str].of(["A", "B", "C", "D"])
BCAD = Ranking[str].of(["B", "C", "A", "D"])
CABD = Ranking[str].of(["C", "A", "B", "D"])
PENALTY = CondorcetPenalty(value=1)


def _matrix() -> CondorcetMatrix[str]:
    builder = CondorcetMatrixBuilder[str](["A", "B", "C", "D"])
    builder.set_entry("A", "B", 1).set_entry("A", "C", -1).set_entry("A", "D", 1)
    builder.set_entry("B", "C", 1).set_entry("B", "D", 2)
    builder.set_entry("C", "D", 4)
    return builder.build()


def _tiebreak(*, is_truncated: bool = False) -> CondorcetRankingTiebreak[str]:
    candidates = CondorcetRankings[str].of(
        penalty=PENALTY, rankings=[ABCD, BCAD, CABD], is_truncated=is_truncated
    )
    return CondorcetRankingTiebreak[str](candidates=candidates, matrix=_matrix())


def _score(
    kemeny: int, borda: int, sign_kemeny: int, sign_borda: int
) -> CondorcetTiebreakScore:
    return CondorcetTiebreakScore(
        kemeny=CondorcetPenalty(value=kemeny),
        borda=CondorcetPenalty(value=borda),
        sign_kemeny=CondorcetPenalty(value=sign_kemeny),
        sign_borda=CondorcetPenalty(value=sign_borda),
    )


def test_scores() -> None:
    scores = _tiebreak().scores
    assert scores[ABCD] == _score(1, 6, 1, 3)
    assert scores[BCAD] == _score(1, 2, 1, 1)
    assert scores[CABD] == _score(1, 1, 1, 1)


def test_optimum() -> None:
    assert _tiebreak().optimum == CondorcetRankings[str].of(
        penalty=PENALTY, rankings=[CABD], is_truncated=False
    )


def test_optimum_keeps_truncation() -> None:
    assert _tiebreak(is_truncated=True).optimum.is_truncated
