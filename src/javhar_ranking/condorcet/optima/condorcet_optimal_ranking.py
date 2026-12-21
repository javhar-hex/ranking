from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable
from functools import cached_property

from javhar_util.immutables import ZSet

from javhar_ranking.condorcet.core.condorcet_decomposition import (
    CondorcetCluster,
    CondorcetDecomposition,
)
from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrix
from javhar_ranking.condorcet.core.condorcet_ranking_tiebreak import (
    CondorcetRankingTiebreak,
)
from javhar_ranking.condorcet.core.condorcet_rankings import CondorcetRankings
from javhar_ranking.condorcet.optima.condorcet_optima import CondorcetOptimaMethod
from javhar_ranking.dtypes.clustered_ranking import ClusteredRanking
from javhar_ranking.dtypes.segmented_ranking import (
    SegmentedRanking,
    SegmentedRankingBuilder,
)


@dc.dataclass(frozen=True, kw_only=True)
class CondorcetOptimalRanking[Participant: Hashable]:
    """
    The optimal ranking of a whole Condorcet matrix. The matrix is decomposed into
    clusters of irreducible components (see `CondorcetDecomposition`), `optima` finds
    the optima of each component of more than one participant, and with `tiebreak`
    those are narrowed down by `CondorcetRankingTiebreak` against the whole matrix.
    """

    matrix: CondorcetMatrix[Participant]
    optima: CondorcetOptimaMethod[Participant]
    tiebreak: bool

    @cached_property
    def ranking(self) -> ClusteredRanking[Participant]:
        decomposition = CondorcetDecomposition(matrix=self.matrix)
        return ClusteredRanking(
            clusters=ZSet(self._ranking(cluster) for cluster in decomposition.clusters),
            unplaced=decomposition.unplaced,
        )

    def _ranking(
        self, cluster: CondorcetCluster[Participant]
    ) -> SegmentedRanking[Participant]:
        builder = SegmentedRankingBuilder[Participant]()
        for component in cluster.components:
            if component.num_items == 1:
                builder.add_item(component.items[0])
            else:
                builder.add_segment(self._component_rankings(component).rankings)
        return builder.build()

    def _component_rankings(
        self, component: CondorcetMatrix[Participant]
    ) -> CondorcetRankings[Participant]:
        candidates = self.optima(matrix=component).rankings()
        if not self.tiebreak or len(candidates.rankings) == 1:
            return candidates
        tiebreak = CondorcetRankingTiebreak(candidates=candidates, matrix=self.matrix)
        return tiebreak.optimum
