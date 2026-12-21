from __future__ import annotations

from collections.abc import Hashable
from typing import Protocol

from javhar_ranking.condorcet.core.matrix import Matrix
from javhar_ranking.condorcet.core.tied_rankings import TiedRankings


class Optima[Participant: Hashable](Protocol):
    """
    The optimal rankings of an irreducible Condorcet matrix, by some method.
    """

    def rankings(self, max_num: int | None = None) -> TiedRankings[Participant]: ...


class OptimaMethod[Participant: Hashable](Protocol):
    """
    A way to find the optima of an irreducible Condorcet matrix. An optima class whose
    constructor takes just the matrix, such as `ExactOptima`, is one.
    """

    def __call__(self, *, matrix: Matrix[Participant]) -> Optima[Participant]: ...
