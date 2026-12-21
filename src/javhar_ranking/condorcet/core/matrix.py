from __future__ import annotations

import dataclasses as dc
import math
from collections.abc import Hashable, Iterable
from functools import cached_property
from typing import Self

import numpy as np
import numpy.typing as npt
from javhar_util.immutables import ZMap, ZVec

from javhar_ranking.condorcet.core.penalty import Penalty


@dc.dataclass(frozen=True, kw_only=True)
class Matrix[Participant: Hashable]:
    r"""
    Antisymmetric matrix of score margins between each pair of items: if $i$ scores
    $a$ against $j$'s $b$, then $M_{ij} = a - b$. So $M^\intercal = -M$, and in
    particular the diagonal is zero. The rows and columns are labelled by `items`, in
    order. A positive entry $M_{ij} > 0$ indicates that $i$ should preferably be ranked
    ahead of $j$. Conversely, if $M_{ij} < 0$ then ranking $i$ ahead of $j$ incurs a
    `penalty`.

    To build one entry by entry, use `MatrixBuilder`.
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
    def borda(self) -> Matrix[Participant]:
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
        return Matrix(items=self.items, entries=_to_zvec(row_sums + col_sums))

    @cached_property
    def sign(self) -> Matrix[Participant]:
        """
        The sign of this matrix: every positive entry becomes +1 and every negative
        entry -1.
        """
        return Matrix(items=self.items, entries=_to_zvec(np.sign(self._arr)))

    def entry(self, lhs: int, rhs: int) -> int:
        """
        The entry in row `lhs` and column `rhs`, both positions in `items`.
        """
        return self.entries[lhs][rhs]

    def penalty(self, lhs: int, rhs: int) -> Penalty:
        r"""
        Penalty of ranking `lhs` ahead of `rhs`, both positions in `items`: the number
        of votes that would have to change for `rhs` to no longer beat `lhs`. Changing
        one vote moves the margin by two, so the penalty of ranking $i$ ahead of $j$ is
        $\max(0, \lceil -M_{ij} / 2 \rceil)$. For example, a score of 3-4 has penalty 1,
        and a score of 1-6 has penalty 3.
        """
        return Penalty(value=max(0, math.ceil(-self.entry(lhs, rhs) / 2)))

    def restricted_to(self, items: Iterable[Participant]) -> Matrix[Participant]:
        """
        The submatrix of the given items, in the given order. Each must be one of
        `items`.
        """
        kept = ZVec(items)
        positions = [self.index[item] for item in kept]
        submatrix = self._arr[np.ix_(positions, positions)]
        return Matrix(items=kept, entries=_to_zvec(submatrix))

    @cached_property
    def _arr(self) -> npt.NDArray[np.int64]:
        # Cached, so marked read-only: a caller writing into it would silently
        # change what this immutable matrix reports.
        arr = np.array([list(row) for row in self.entries], dtype=np.int64)
        arr.flags.writeable = False
        return arr


class MatrixBuilder[Participant: Hashable]:
    """
    Builds a `Matrix` over the given items, starting from all zeros.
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

    def build(self) -> Matrix[Participant]:
        return Matrix(items=self._items, entries=_to_zvec(self._mx))


def _to_zvec(arr: npt.NDArray[np.int64]) -> ZVec[ZVec[int]]:
    return ZVec(ZVec(int(entry) for entry in row) for row in arr)
