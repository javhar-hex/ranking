from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable
from functools import cached_property

from javhar_util.immutables import ZSet

from javhar_ranking.condorcet.core.decomposition import (
    Cluster,
    Decomposition,
)
from javhar_ranking.condorcet.core.matrix import Matrix
from javhar_ranking.condorcet.core.ranking_tiebreak import (
    RankingTiebreak,
)
from javhar_ranking.condorcet.core.tied_rankings import TiedRankings
from javhar_ranking.condorcet.optima.optima import OptimaMethod
from javhar_ranking.dtypes.clustered_ranking import ClusteredRanking
from javhar_ranking.dtypes.segmented_ranking import (
    SegmentedRanking,
    SegmentedRankingBuilder,
)


@dc.dataclass(frozen=True, kw_only=True)
class OptimalRanking[Participant: Hashable]:
    """
    The optimal ranking of a whole Condorcet matrix. The matrix is decomposed into
    clusters of irreducible components (see `Decomposition`), `optima` finds
    the optima of each component of more than one participant, and with `tiebreak`
    those are narrowed down by `RankingTiebreak` against the whole matrix.
    """

    matrix: Matrix[Participant]
    optima: OptimaMethod[Participant]
    tiebreak: bool

    @cached_property
    def ranking(self) -> ClusteredRanking[Participant]:
        decomposition = Decomposition(matrix=self.matrix)
        return ClusteredRanking(
            clusters=ZSet(self._ranking(cluster) for cluster in decomposition.clusters),
            unplaced=decomposition.unplaced,
        )

    def _ranking(self, cluster: Cluster[Participant]) -> SegmentedRanking[Participant]:
        builder = SegmentedRankingBuilder[Participant]()
        for component in cluster.components:
            if component.num_items == 1:
                builder.add_item(component.items[0])
            else:
                builder.add_segment(self._component_rankings(component).rankings)
        return builder.build()

    def _component_rankings(
        self, component: Matrix[Participant]
    ) -> TiedRankings[Participant]:
        candidates = self.optima(matrix=component).rankings()
        if not self.tiebreak or len(candidates.rankings) == 1:
            return candidates
        tiebreak = RankingTiebreak(candidates=candidates, matrix=self.matrix)
        return tiebreak.optimum
