from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterable, Sequence

from javhar_util.immutables import ZSet

from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty
from javhar_ranking.dtypes.ranking import Ranking


@dc.dataclass(frozen=True, kw_only=True)
class CondorcetRankings[Participant: Hashable]:
    r"""
    A non-empty set of rankings of the same items, all having the same Condorcet penalty.

    For a given Condorcet matrix $M$, the penalty of a pair $(i, j)$ of the items is
    $\max(0, -M_{ij}) = \max(0, M_{ji})$. It is the Condorcet penalty of ranking $i$
    ahead of $j$.

    The penalty of a ranking is the sum of the penalties over all ordered pairs in the
    ranking.

    If `is_truncated` is True, then there exist more rankings with the same penalty; if
    not, then this set is complete.
    """

    penalty: CondorcetPenalty
    rankings: ZSet[Ranking[Participant]]
    is_truncated: bool

    def __post_init__(self) -> None:
        if len(self.rankings) == 0:
            raise ValueError("There must be at least one ranking.")
        if len({frozenset(ranking) for ranking in self.rankings}) != 1:
            raise ValueError("All rankings must be of the same items.")

    @classmethod
    def of(
        cls,
        *,
        penalty: CondorcetPenalty,
        rankings: Iterable[Sequence[Participant]],
        is_truncated: bool,
    ) -> CondorcetRankings[Participant]:
        return cls(
            penalty=penalty,
            rankings=ZSet(Ranking[Participant].of(ranking) for ranking in rankings),
            is_truncated=is_truncated,
        )

    def __str__(self) -> str:
        rankings_str = "{" + ", ".join(map(str, self.rankings)) + "}"
        return (
            f"CondorcetRankings(penalty={self.penalty}, "
            f"rankings={rankings_str}, "
            f"is_truncated={self.is_truncated})"
        )
