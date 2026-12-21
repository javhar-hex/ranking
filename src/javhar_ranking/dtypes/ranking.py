from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterable, Iterator, Sequence
from typing import overload

from javhar_util.immutables import ZVec


# Subclassing the Sequence ABC declares an interface that callers rely on: a ranking is
# extended into lists and passed where a Sequence is expected. __iter__ and
# __contains__ delegate to `items` instead of using the mixins' index-by-index defaults.
@dc.dataclass(frozen=True)
class Ranking[Item: Hashable](Sequence[Item]):
    """
    A ranking of items, which is just a permutation of the items.
    """

    items: ZVec[Item]

    def __post_init__(self) -> None:
        if len(set(self.items)) != len(self.items):
            raise ValueError("The items of a ranking must be distinct.")

    @classmethod
    def of(cls, items: Iterable[Item]) -> Ranking[Item]:
        return cls(items=ZVec(items))

    def __str__(self) -> str:
        return f"Ranking({', '.join(map(str, self.items))})"

    def __len__(self) -> int:
        return len(self.items)

    @overload
    def __getitem__(self, idx: int) -> Item: ...
    @overload
    def __getitem__(self, idx: slice) -> Ranking[Item]: ...
    def __getitem__(self, idx: int | slice) -> Item | Ranking[Item]:
        if isinstance(idx, slice):
            return Ranking(items=self.items[idx])
        else:
            return self.items[idx]

    def __iter__(self) -> Iterator[Item]:
        return iter(self.items)

    def __contains__(self, item: object) -> bool:
        return item in self.items
