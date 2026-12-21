from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable
from functools import cached_property
from itertools import chain

from javhar_util.immutables import ZSet

from javhar_ranking.dtypes.segmented_ranking import SegmentedRanking


@dc.dataclass(frozen=True, kw_only=True)
class ClusteredRanking[Item: Hashable]:
    """
    Rankings of separate clusters of items, plus the items that are in no cluster.

    The clusters are separate universes: nothing ranks an item of one cluster against an
    item of another, so each cluster has its own `SegmentedRanking`, and the clusters
    have no order among themselves. An `unplaced` item could go anywhere in any ranking,
    so it is not ranked at all.
    """

    clusters: ZSet[SegmentedRanking[Item]]
    unplaced: ZSet[Item]

    def __post_init__(self) -> None:
        if any(len(cluster.items) < 2 for cluster in self.clusters):
            raise ValueError("A cluster must rank at least two items.")
        groups = [*(cluster.items for cluster in self.clusters), self.unplaced]
        if sum(len(group) for group in groups) != len(self.items):
            raise ValueError(
                "No item may appear in two clusters, or in a cluster and unplaced."
            )

    @cached_property
    def items(self) -> ZSet[Item]:
        clustered = chain.from_iterable(cluster.items for cluster in self.clusters)
        return ZSet(chain(clustered, self.unplaced))
