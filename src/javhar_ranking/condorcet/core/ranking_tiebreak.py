from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable
from functools import cached_property

from javhar_util.immutables import ZMap, ZSet
from javhar_util.stats.arg_min_max import ArgMinMaxBuilder

from javhar_ranking.condorcet.core.matrix import Matrix
from javhar_ranking.condorcet.core.tiebreak_score import TiebreakScore
from javhar_ranking.condorcet.core.tied_rankings import TiedRankings
from javhar_ranking.dtypes.ranking import Ranking


@dc.dataclass(frozen=True, kw_only=True)
class RankingTiebreak[Participant: Hashable]:
    """
    Breaks the tie between equally penalized candidate rankings by scoring each one
    with a `TiebreakScore` under `matrix`.
    """

    candidates: TiedRankings[Participant]
    matrix: Matrix[Participant]

    @cached_property
    def scores(self) -> ZMap[Ranking[Participant], TiebreakScore]:
        return ZMap(
            {
                ranking: TiebreakScore.of(ranking, self.matrix)
                for ranking in self.candidates.rankings
            }
        )

    @cached_property
    def optimum(self) -> TiedRankings[Participant]:
        """
        The candidates with the lowest tiebreak score. There can still be more than
        one.
        """
        builder = ArgMinMaxBuilder[Ranking[Participant], TiebreakScore]()
        for ranking, score in self.scores.items():
            builder.add(ranking, score)
        extrema = builder.build()
        # Unreachable, since candidates are never empty; the check narrows the type.
        if extrema.min is None:
            raise ValueError("No candidate rankings.")
        return TiedRankings[Participant](
            penalty=self.candidates.penalty,
            rankings=ZSet(extrema.argmin),
            is_truncated=self.candidates.is_truncated,
        )
