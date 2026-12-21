from collections.abc import Hashable

from javhar_ranking.condorcet.core.condorcet_matrix import (
    CondorcetMatrix,
    CondorcetMatrixBuilder,
)
from javhar_ranking.condorcet.optima.condorcet_optima import CondorcetOptimaMethod
from javhar_ranking.condorcet.optima.condorcet_optimal_ranking import (
    CondorcetOptimalRanking,
)
from javhar_ranking.dtypes.clustered_ranking import ClusteredRanking
from javhar_ranking.tournament.tournament import Tournament


def tournament_ranking[Participant: Hashable, ScoreUnit](
    tournament: Tournament[Participant, ScoreUnit],
    *,
    optima: CondorcetOptimaMethod[Participant],
    tiebreak: bool,
) -> ClusteredRanking[Participant]:
    """
    The Condorcet-optimal ranking of the tournament's participants, found by `optima`
    (see `CondorcetOptimalRanking`).
    """
    return CondorcetOptimalRanking(
        matrix=_condorcet_matrix(tournament), optima=optima, tiebreak=tiebreak
    ).ranking


def _condorcet_matrix[Participant: Hashable, ScoreUnit](
    tournament: Tournament[Participant, ScoreUnit],
) -> CondorcetMatrix[Participant]:
    builder = CondorcetMatrixBuilder[Participant](tournament.participants)
    for duel in tournament.duels():
        builder.set_entry(duel.lhs, duel.rhs, duel.score.lhs - duel.score.rhs)
    return builder.build()
