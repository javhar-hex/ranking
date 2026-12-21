from collections.abc import Hashable

from javhar_ranking.condorcet.core.matrix import (
    Matrix,
    MatrixBuilder,
)
from javhar_ranking.condorcet.optima.optima import OptimaMethod
from javhar_ranking.condorcet.optima.optimal_ranking import (
    OptimalRanking,
)
from javhar_ranking.dtypes.clustered_ranking import ClusteredRanking
from javhar_ranking.tournament.tournament import Tournament


def tournament_ranking[Participant: Hashable, ScoreUnit](
    tournament: Tournament[Participant, ScoreUnit],
    *,
    optima: OptimaMethod[Participant],
    tiebreak: bool,
) -> ClusteredRanking[Participant]:
    """
    The Condorcet-optimal ranking of the tournament's participants, found by `optima`
    (see `OptimalRanking`).
    """
    return OptimalRanking(
        matrix=_condorcet_matrix(tournament), optima=optima, tiebreak=tiebreak
    ).ranking


def _condorcet_matrix[Participant: Hashable, ScoreUnit](
    tournament: Tournament[Participant, ScoreUnit],
) -> Matrix[Participant]:
    builder = MatrixBuilder[Participant](tournament.participants)
    for duel in tournament.duels():
        builder.set_entry(duel.lhs, duel.rhs, duel.score.lhs - duel.score.rhs)
    return builder.build()
