from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable
from functools import cached_property

from javhar_util.graphs.components import weak_components
from javhar_util.graphs.condensation import condense
from javhar_util.graphs.digraph import DiGraph, DiGraphBuilder
from javhar_util.immutables import ZSet, ZVec

from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrix


@dc.dataclass(frozen=True, kw_only=True)
class CondorcetDecomposition[Participant: Hashable]:
    """
    Splits a Condorcet matrix into the parts that can be optimized separately.

    Participant $i$ is preferred over $j$ if $M_{ij} > 0$. Participants without any
    preference over or against anyone are `unplaced`. The others fall into
    `clusters`: maximal groups linked by preferences, ignoring direction. A cluster
    consists of irreducible components (strongly connected), in an order where every
    preference between two components points forward. Two components with no
    preference between them, direct or indirect, are in an arbitrary order.
    """

    matrix: CondorcetMatrix[Participant]

    @cached_property
    def unplaced(self) -> ZSet[Participant]:
        return ZSet(next(iter(group)) for group in self._groups if len(group) == 1)

    @cached_property
    def clusters(self) -> ZSet[CondorcetCluster[Participant]]:
        return ZSet(self._cluster(group) for group in self._groups if len(group) > 1)

    @cached_property
    def _preferences(self) -> DiGraph[Participant]:
        builder = DiGraphBuilder[Participant]()
        for lhs, lhs_idx in self.matrix.index.items():
            builder.add_node(lhs)
            for rhs, rhs_idx in self.matrix.index.items():
                if self.matrix.entry(lhs_idx, rhs_idx) > 0:
                    builder.add_edge(lhs, rhs)
        return builder.build()

    @cached_property
    def _groups(self) -> ZSet[ZSet[Participant]]:
        return weak_components(self._preferences)

    def _cluster(self, group: ZSet[Participant]) -> CondorcetCluster[Participant]:
        order = condense(self._preferences.subgraph(group)).topology.order
        return CondorcetCluster(
            components=ZVec(self._submatrix(component.nodes) for component in order)
        )

    def _submatrix(self, members: ZSet[Participant]) -> CondorcetMatrix[Participant]:
        return self.matrix.restricted_to(i for i in self.matrix.items if i in members)


@dc.dataclass(frozen=True, kw_only=True)
class CondorcetCluster[Participant: Hashable]:
    """
    The irreducible components of one cluster of a `CondorcetDecomposition`, in order.
    """

    components: ZVec[CondorcetMatrix[Participant]]
