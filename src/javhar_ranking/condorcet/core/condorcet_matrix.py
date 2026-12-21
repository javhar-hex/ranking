from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterable
from functools import cached_property
from typing import Self

import numpy as np
import numpy.typing as npt
from javhar_util.immutables import ZMap, ZVec

from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty


@dc.dataclass(frozen=True, kw_only=True)
class CondorcetMatrix[Participant: Hashable]:
    r"""
    Antisymmetric matrix of scores between each pair of items: $M^\intercal = -M$, so
    in particular the diagonal is zero. The rows and columns are labelled by `items`,
    in order. A positive entry $M_{ij} > 0$ indicates that $i$ should preferably be
    ranked ahead of $j$. Conversely, if $M_{ij} < 0$ then $-M_{ij}$ is the penalty
    incurred by ranking $i$ ahead of $j$.

    To build one entry by entry, use `CondorcetMatrixBuilder`.
    """

    items: ZVec[Participant]
    entries: ZVec[ZVec[int]]

    def __post_init__(self) -> None:
        if len(set(self.items)) != len(self.items):
            raise ValueError(f"The items must be distinct: {list(self.items)}")
        size = len(self.items)
        if len(self.entries) != size or any(len(row) != size for row in self.entries):
            raise ValueError(f"The entries must form a {size} x {size} matrix.")
        if not np.array_equal(self._arr.T, -self._arr):
            raise ValueError("The entries must form an antisymmetric matrix.")

    @property
    def num_items(self) -> int:
        return len(self.items)

    @cached_property
    def index(self) -> ZMap[Participant, int]:
        """
        The position of each item in `items`, which is its row and column index.
        """
        return ZMap({item: idx for idx, item in enumerate(self.items)})

    @cached_property
    def borda(self) -> CondorcetMatrix[Participant]:
        r"""
        The Borda transform of this matrix.

        For each item, the Borda count is the sum of the entries in its row. For a
        pair of items, the corresponding entry in the Borda matrix is the difference
        of their Borda counts.

        If $M$ is a Condorcet matrix, so $M^\intercal = -M$, then the Borda transform
        is: $M \mathbf{1} + \mathbf{1} M$, in which $\mathbf{1}$ is the all-1 matrix.
        """
        row_sums = self._arr.sum(axis=1, keepdims=True)
        col_sums = self._arr.sum(axis=0, keepdims=True)
        return CondorcetMatrix(items=self.items, entries=_to_zvec(row_sums + col_sums))

    @cached_property
    def sign(self) -> CondorcetMatrix[Participant]:
        """
        The sign of this matrix: every positive entry becomes +1 and every negative
        entry -1.
        """
        return CondorcetMatrix(items=self.items, entries=_to_zvec(np.sign(self._arr)))

    def entry(self, lhs: int, rhs: int) -> int:
        """
        The entry in row `lhs` and column `rhs`, both positions in `items`.
        """
        return self.entries[lhs][rhs]

    def penalty(self, lhs: int, rhs: int) -> CondorcetPenalty:
        r"""
        Penalty of ranking `lhs` ahead of `rhs`, both positions in `items`. If $M$
        is the Condorcet matrix, the penalty of ranking $i$ ahead of $j$ is
        $\max(0, -M_{ij})$.
        """
        return CondorcetPenalty(value=max(-self.entry(lhs, rhs), 0))

    def restricted_to(
        self, items: Iterable[Participant]
    ) -> CondorcetMatrix[Participant]:
        """
        The submatrix of the given items, in the given order. Each must be one of
        `items`.
        """
        kept = ZVec(items)
        positions = [self.index[item] for item in kept]
        submatrix = self._arr[np.ix_(positions, positions)]
        return CondorcetMatrix(items=kept, entries=_to_zvec(submatrix))

    @cached_property
    def _arr(self) -> npt.NDArray[np.int64]:
        # Cached, so marked read-only: a caller writing into it would silently
        # change what this immutable matrix reports.
        arr = np.array([list(row) for row in self.entries], dtype=np.int64)
        arr.flags.writeable = False
        return arr


class CondorcetMatrixBuilder[Participant: Hashable]:
    """
    Builds a `CondorcetMatrix` over the given items, starting from all zeros.
    """

    def __init__(self, items: Iterable[Participant]) -> None:
        self._items = ZVec(items)
        if len(set(self._items)) != len(self._items):
            raise ValueError(f"The items must be distinct: {list(self._items)}")
        self._item_idx = {item: idx for idx, item in enumerate(self._items)}
        self._mx = np.zeros((len(self._items), len(self._items)), dtype=np.int64)

    def set_entry(self, lhs: Participant, rhs: Participant, value: int) -> Self:
        r"""
        Set $M_{\mathrm{lhs},\mathrm{rhs}} =$ `value` and
        $M_{\mathrm{rhs}, \mathrm{lhs}} =$ `-value`, replacing any earlier value. Raise
        a `ValueError` if `lhs` or `rhs` is not one of the items.
        """
        if lhs not in self._item_idx or rhs not in self._item_idx:
            raise ValueError(f"Unknown item in {lhs}, {rhs}; items are {self._items}")
        if lhs == rhs:
            raise ValueError(f"An item has no entry against itself: {lhs}")
        row, col = self._item_idx[lhs], self._item_idx[rhs]
        self._mx[row, col] = value
        self._mx[col, row] = -value
        return self

    def build(self) -> CondorcetMatrix[Participant]:
        return CondorcetMatrix(items=self._items, entries=_to_zvec(self._mx))


def _to_zvec(arr: npt.NDArray[np.int64]) -> ZVec[ZVec[int]]:
    return ZVec(ZVec(int(entry) for entry in row) for row in arr)
