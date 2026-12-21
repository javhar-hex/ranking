from __future__ import annotations

from collections.abc import Hashable
from typing import Protocol

from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrix
from javhar_ranking.condorcet.core.condorcet_rankings import CondorcetRankings


class CondorcetOptima[Participant: Hashable](Protocol):
    """
    The optimal rankings of an irreducible Condorcet matrix, by some method.
    """

    def rankings(self, max_num: int | None = None) -> CondorcetRankings[Participant]: ...


class CondorcetOptimaMethod[Participant: Hashable](Protocol):
    """
    A way to find the optima of an irreducible Condorcet matrix. An optima class whose
    constructor takes just the matrix, such as `CondorcetExactOptima`, is one.
    """

    def __call__(
        self, *, matrix: CondorcetMatrix[Participant]
    ) -> CondorcetOptima[Participant]: ...
