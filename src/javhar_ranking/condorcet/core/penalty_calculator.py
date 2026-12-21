"""
The Condorcet penalty of a ranking and of a split under a Condorcet matrix: the sum of
`Matrix.penalty` over the pairs that the ranking or split puts in order.
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Iterator
from itertools import combinations, product

from javhar_ranking.condorcet.core.matrix import Matrix
from javhar_ranking.condorcet.core.penalty import NO_PENALTY, Penalty
from javhar_ranking.dtypes.ranking import Ranking
from javhar_ranking.dtypes.split import Split


def ranking_penalty[Participant: Hashable](
    ranking: Ranking[Participant], matrix: Matrix[Participant]
) -> Penalty:
    """
    The sum of the penalties of all ordered pairs in the ranking. Every item of the
    ranking must be in the matrix.
    """
    return _pairs_penalty(combinations(_indices(ranking, matrix), 2), matrix)


def split_penalty[Participant: Hashable](
    split: Split[Participant], matrix: Matrix[Participant]
) -> Penalty:
    """
    The sum of the penalties over the Cartesian product of the head and tail of the
    split. Every item of the split must be in the matrix.
    """
    pairs = product(_indices(split.head, matrix), _indices(split.tail, matrix))
    return _pairs_penalty(pairs, matrix)


def _indices[Participant: Hashable](
    items: Iterable[Participant], matrix: Matrix[Participant]
) -> Iterator[int]:
    return (matrix.index[item] for item in items)


def _pairs_penalty[Participant: Hashable](
    pairs: Iterator[tuple[int, int]], matrix: Matrix[Participant]
) -> Penalty:
    return sum((matrix.penalty(lhs, rhs) for lhs, rhs in pairs), start=NO_PENALTY)
