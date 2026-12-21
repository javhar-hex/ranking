from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterable
from functools import cached_property

from javhar_util.immutables import ZSet

from javhar_ranking.dtypes.ranking import Ranking


@dc.dataclass(frozen=True)
class Segment[Item: Hashable]:
    """
    A non-empty set of non-empty rankings, all of the same set of items.
    """

    rankings: ZSet[Ranking[Item]]

    def __post_init__(self) -> None:
        if len(self.rankings) == 0:
            raise ValueError("A segment must contain at least one ranking.")
        if len({frozenset(ranking) for ranking in self.rankings}) != 1:
            raise ValueError("All rankings in a segment must rank the same items.")
        if len(next(iter(self.rankings))) == 0:
            raise ValueError("The rankings in a segment must not be empty.")

    @classmethod
    def of(cls, rankings: Iterable[Iterable[Item]]) -> Segment[Item]:
        return cls(rankings=ZSet(Ranking[Item].of(items) for items in rankings))

    @classmethod
    def of_item(cls, item: Item) -> Segment[Item]:
        return Segment[Item].of([[item]])

    @cached_property
    def items(self) -> ZSet[Item]:
        return ZSet(self.arbitrary)

    @property
    def multiplicity(self) -> int:
        return len(self.rankings)

    @cached_property
    def arbitrary(self) -> Ranking[Item]:
        """
        An arbitrary ranking among the segment's rankings.
        """
        return next(iter(self.rankings))
