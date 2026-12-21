from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable
from functools import cached_property

from javhar_util.immutables import ZMap, ZSet
from javhar_util.stats.arg_min_max import ArgMinMaxBuilder

from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrix
from javhar_ranking.condorcet.core.condorcet_rankings import CondorcetRankings
from javhar_ranking.condorcet.core.condorcet_tiebreak_score import CondorcetTiebreakScore
from javhar_ranking.dtypes.ranking import Ranking


@dc.dataclass(frozen=True, kw_only=True)
class CondorcetRankingTiebreak[Participant: Hashable]:
    """
    Breaks the tie between equally penalized candidate rankings by scoring each one
    with a `CondorcetTiebreakScore` under `matrix`.
    """

    candidates: CondorcetRankings[Participant]
    matrix: CondorcetMatrix[Participant]

    @cached_property
    def scores(self) -> ZMap[Ranking[Participant], CondorcetTiebreakScore]:
        return ZMap(
            {
                ranking: CondorcetTiebreakScore.of(ranking, self.matrix)
                for ranking in self.candidates.rankings
            }
        )

    @cached_property
    def optimum(self) -> CondorcetRankings[Participant]:
        """
        The candidates with the lowest tiebreak score. There can still be more than
        one.
        """
        builder = ArgMinMaxBuilder[Ranking[Participant], CondorcetTiebreakScore]()
        for ranking, score in self.scores.items():
            builder.add(ranking, score)
        extrema = builder.build()
        # Unreachable, since candidates are never empty; the check narrows the type.
        if extrema.min is None:
            raise ValueError("No candidate rankings.")
        return CondorcetRankings[Participant](
            penalty=self.candidates.penalty,
            rankings=ZSet(extrema.argmin),
            is_truncated=self.candidates.is_truncated,
        )
