from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterable, Sequence
from functools import cached_property
from itertools import chain
from typing import Self

from javhar_util.immutables import ZSet, ZVec

from javhar_ranking.dtypes.ranking import Ranking
from javhar_ranking.dtypes.segment import Segment


@dc.dataclass(frozen=True)
class SegmentedRanking[Item: Hashable]:
    """
    Ranking of items, broken into ordered segments with no item in common. The set of
    full rankings of all items is the ordered Cartesian product of the segments' sets
    of rankings.

    Example: if `segments` is ({(1,)}, {(2,)}, {(3, 4, 5), (4, 5, 3)}, {(6,)}),
    then the possible full rankings are (1, 2, 3, 4, 5, 6) and (1, 2, 4, 5, 3, 6).
    """

    segments: ZVec[Segment[Item]]

    def __post_init__(self) -> None:
        num_items = sum(len(segment.items) for segment in self.segments)
        distinct_items = set(chain.from_iterable(s.items for s in self.segments))
        if len(distinct_items) != num_items:
            raise ValueError("No item may appear in more than one segment.")

    @cached_property
    def items(self) -> ZSet[Item]:
        return ZSet(chain.from_iterable(segment.items for segment in self.segments))

    @property
    def multiplicities(self) -> ZVec[int]:
        """
        Number of rankings in each segment. The total number of full rankings is the
        product of these numbers.
        """
        return ZVec(segment.multiplicity for segment in self.segments)

    @cached_property
    def arbitrary(self) -> Ranking[Item]:
        """
        An arbitrary full ranking among all possible full rankings.
        """
        return Ranking[Item].of(
            chain.from_iterable(segment.arbitrary for segment in self.segments)
        )


class SegmentedRankingBuilder[Item: Hashable]:
    """
    Builder for segmented rankings. In practice, most segments will contain just
    one item, in which case it can be added with `add_item()`.
    """

    def __init__(self) -> None:
        self._segments: list[Segment[Item]] = []

    def add_item(self, item: Item) -> Self:
        self._segments.append(Segment[Item].of_item(item))
        return self

    def add_segment(self, rankings: Iterable[Sequence[Item]]) -> Self:
        self._segments.append(Segment[Item].of(rankings))
        return self

    def build(self) -> SegmentedRanking[Item]:
        return SegmentedRanking[Item](segments=ZVec(self._segments))
