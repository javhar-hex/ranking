from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterable

from javhar_util.immutables import ZSet


@dc.dataclass(frozen=True)
class Split[Item: Hashable]:
    """
    A split of a set of items into two disjoint sets, a head and a tail.
    """

    head: ZSet[Item]
    tail: ZSet[Item]

    def __post_init__(self) -> None:
        if not self.head.isdisjoint(self.tail):
            raise ValueError("The head and tail of a split must be disjoint.")

    @classmethod
    def of(cls, head: Iterable[Item], tail: Iterable[Item]) -> Split[Item]:
        return cls(head=ZSet(head), tail=ZSet(tail))

    def __str__(self) -> str:
        head_str, tail_str = (
            "{" + ", ".join(map(str, side)) + "}" for side in (self.head, self.tail)
        )
        return f"Split(head={head_str}, tail={tail_str})"
