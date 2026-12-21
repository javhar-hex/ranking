from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterator
from functools import cached_property
from itertools import islice

from javhar_util.dtypes.bitmask import BitMask
from javhar_util.immutables import ZVec

from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrix
from javhar_ranking.condorcet.core.condorcet_rankings import CondorcetRankings
from javhar_ranking.condorcet.core.condorcet_splits import CondorcetSplits
from javhar_ranking.condorcet.optima.subset_penalties import CondorcetSubsetPenalties


@dc.dataclass(frozen=True, kw_only=True)
class CondorcetExactOptima[Participant: Hashable]:
    r"""
    The exact optimal rankings and optimal splits of a Condorcet matrix, computed
    lazily by dynamic programming over subsets of the items (see
    `CondorcetSubsetPenalties`). Time and memory are $O(n \cdot 2^n)$ for $n$ items.
    """

    matrix: CondorcetMatrix[Participant]

    @cached_property
    def penalties(self) -> CondorcetSubsetPenalties[Participant]:
        return CondorcetSubsetPenalties[Participant](matrix=self.matrix)

    def rankings(self, max_num: int | None = None) -> CondorcetRankings[Participant]:
        """
        The rankings with the minimal penalty: all of them, or at most `max_num`. The
        result `is_truncated` if `max_num` cut off at least one more optimal ranking.
        """
        if max_num is not None and max_num < 1:
            raise ValueError(f"max_num must be at least 1, not {max_num}")
        everything = self._optimal_orders(BitMask.universe(self.matrix.num_items))
        limit = None if max_num is None else max_num + 1
        orders = ZVec(islice(everything, limit))
        is_truncated = max_num is not None and len(orders) > max_num
        return CondorcetRankings[Participant].of(
            penalty=self.penalties.optimal_penalty,
            rankings=(
                ZVec(self.matrix.items[i] for i in order) for order in orders[:max_num]
            ),
            is_truncated=is_truncated,
        )

    def splits(self, head_size: int) -> CondorcetSplits[Participant]:
        """
        The splits into a head of `head_size` items and a tail of the rest, with the
        minimal penalty of ranking the head ahead of the tail.
        """
        if not 0 <= head_size <= self.matrix.num_items:
            raise ValueError(
                f"head_size must be between 0 and {self.matrix.num_items}, "
                f"not {head_size}"
            )
        best = self.penalties.optimal_tails(self.matrix.num_items - head_size)
        return CondorcetSplits[Participant].of_tails(
            penalty=best.penalty,
            tails=(ZVec(tail.select(self.matrix.items)) for tail in best.tails),
            items=self.matrix.items,
        )

    def _optimal_orders(self, mask: BitMask) -> Iterator[ZVec[int]]:
        if not mask:
            yield ZVec[int]([])
            return
        for first in mask:
            rest = mask.without_item(first)
            if self._can_go_first(first, rest):
                for order in self._optimal_orders(rest):
                    yield ZVec((first, *order))

    def _can_go_first(self, first: int, rest: BitMask) -> bool:
        return self.penalties.optimal_penalty_of(rest.with_item(first)) == (
            self.penalties.optimal_penalty_of(rest)
            + self.penalties.incremental_penalty(first, rest)
        )
