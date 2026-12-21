from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterator
from functools import cached_property

import numpy as np
from javhar_util.dtypes.bitmask import BitMask, num_masks
from javhar_util.immutables import ZVec
from numpy.typing import NDArray

from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrix
from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty


@dc.dataclass(frozen=True, kw_only=True)
class CondorcetSubsetPenalties[Participant: Hashable]:
    r"""
    The penalties of arranging each subset of a Condorcet matrix's items, from which the
    optimal Condorcet rankings and splits follow. A subset $S$ of the $n$ items is
    represented by a `BitMask`. All penalties are computed lazily, on first use.
    """

    matrix: CondorcetMatrix[Participant]

    @property
    def items(self) -> ZVec[Participant]:
        return self.matrix.items

    @property
    def optimal_penalty(self) -> CondorcetPenalty:
        """
        Minimal penalty of arranging all the items.
        """
        return self.optimal_penalty_of(BitMask.universe(self.matrix.num_items))

    def optimal_penalty_of(self, mask: BitMask) -> CondorcetPenalty:
        r"""
        Minimal penalty of arranging the items in $S$: the minimum over $s \in S$ of the
        optimal penalty of $S \setminus \{s\}$ plus the incremental penalty of $s$ ahead of it.
        """
        return _penalty(self._optimal_penalties[mask])

    def incremental_penalty(self, idx: int, mask: BitMask) -> CondorcetPenalty:
        """
        Penalty of arranging the item at `idx` ahead of the items in `mask`, which must
        not contain `idx`.
        """
        if idx in mask:
            raise ValueError(f"item {idx} must not be in {mask}")
        return _penalty(self._incremental_penalties[idx, mask])

    def optimal_tails(self, tail_size: int) -> OptimalTails:
        """
        The tails of `tail_size` items with the minimal split penalty, where the split
        penalty of a tail is the penalty of arranging every other item ahead of it.
        """
        of_size = self._mask_sizes == tail_size
        penalty = self._split_penalties[of_size].min()
        tails = np.flatnonzero(of_size & (self._split_penalties == penalty))
        return OptimalTails(
            penalty=_penalty(penalty), tails=ZVec(BitMask.of(t) for t in tails)
        )

    @cached_property
    def _incremental_penalties(self) -> NDArray[np.float64]:
        r"""
        Shape $(n, 2^n)$. Entry $(i, S)$ is the penalty of arranging $i$ ahead of $S$, or
        `nan` if $i \in S$.
        """
        return _read_only(_incremental_penalties(self.matrix))

    @cached_property
    def _optimal_penalties(self) -> NDArray[np.float64]:
        return _read_only(_optimal_penalties(self._incremental_penalties))

    @cached_property
    def _split_penalties(self) -> NDArray[np.float64]:
        return _read_only(np.nansum(self._incremental_penalties, axis=0))

    @cached_property
    def _mask_sizes(self) -> NDArray[np.int64]:
        sizes = [m.bit_count() for m in range(num_masks(self.matrix.num_items))]
        return _read_only(np.array(sizes, dtype=np.int64))


@dc.dataclass(frozen=True, kw_only=True)
class OptimalTails:
    penalty: CondorcetPenalty
    tails: ZVec[BitMask]


def _incremental_penalties[Participant: Hashable](
    matrix: CondorcetMatrix[Participant],
) -> NDArray[np.float64]:
    penalties = np.zeros(
        (matrix.num_items, num_masks(matrix.num_items)), dtype=np.float64
    )
    for idx in range(matrix.num_items):
        for mask in _nonempty_masks(matrix.num_items):
            if idx in mask:
                penalties[idx, mask] = np.nan
            else:
                previous = penalties[idx, mask.without_lsb]
                penalties[idx, mask] = (
                    previous + matrix.penalty(idx, mask.lsb_index).value
                )
    return penalties


def _optimal_penalties(
    incremental_penalties: NDArray[np.float64],
) -> NDArray[np.float64]:
    num_items = incremental_penalties.shape[0]
    penalties = np.zeros(num_masks(num_items), dtype=np.float64)
    for mask in _nonempty_masks(num_items):
        penalties[mask] = _best_penalty(mask, penalties, incremental_penalties)
    return penalties


def _best_penalty(
    mask: BitMask,
    optimal_penalties: NDArray[np.float64],
    incremental_penalties: NDArray[np.float64],
) -> float:
    best = np.inf
    for idx in mask:
        rest = mask.without_item(idx)
        best = min(
            best, float(optimal_penalties[rest] + incremental_penalties[idx, rest])
        )
        # Penalties are never negative, so nothing can beat zero: stop searching early.
        if best == 0.0:
            break
    return best


def _nonempty_masks(num_items: int) -> Iterator[BitMask]:
    return (BitMask.of(m) for m in range(1, num_masks(num_items)))


def _penalty(penalty: np.float64) -> CondorcetPenalty:
    # The tables are float only so that `nan` can mark impossible entries; every
    # actual penalty is a sum of integer matrix entries, so this conversion is exact.
    return CondorcetPenalty(value=int(penalty))


def _read_only[Scalar: np.generic](arr: NDArray[Scalar]) -> NDArray[Scalar]:
    arr.flags.writeable = False
    return arr
