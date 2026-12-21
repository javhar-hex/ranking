from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterable

from javhar_util.immutables import ZSet

from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty
from javhar_ranking.dtypes.split import Split


@dc.dataclass(frozen=True, kw_only=True)
class CondorcetSplits[Participant: Hashable]:
    r"""
    A non-empty set of splits of the same items, with heads of the same size, all
    having the same Condorcet penalty.

    For a given Condorcet matrix $M$, the penalty of a pair $(i, j)$ of the items is
    $\max(0, -M_{ij}) = \max(0, M_{ji})$. It is the Condorcet penalty of ranking $i$
    ahead of $j$.

    The penalty of a split is the sum of the penalties over the Cartesian product of the
    head and tail of the split.
    """

    penalty: CondorcetPenalty
    splits: ZSet[Split[Participant]]

    def __post_init__(self) -> None:
        if len(self.splits) == 0:
            raise ValueError("There must be at least one split.")
        if len({_items(split) for split in self.splits}) != 1:
            raise ValueError("All splits must be of the same items.")
        if len({len(split.head) for split in self.splits}) != 1:
            raise ValueError("All splits must have heads of the same size.")

    @classmethod
    def of_tails(
        cls,
        *,
        penalty: CondorcetPenalty,
        tails: Iterable[Iterable[Participant]],
        items: Iterable[Participant],
    ) -> CondorcetSplits[Participant]:
        items_set = set(items)
        return CondorcetSplits(
            penalty=penalty,
            splits=ZSet(
                Split[Participant].of(items_set - set(tail), tail) for tail in tails
            ),
        )

    def __str__(self) -> str:
        splits_str = "{" + ", ".join(map(str, self.splits)) + "}"
        return f"CondorcetSplits(penalty={self.penalty}, splits={splits_str})"


def _items[Participant: Hashable](split: Split[Participant]) -> frozenset[Participant]:
    return frozenset(split.head) | frozenset(split.tail)
