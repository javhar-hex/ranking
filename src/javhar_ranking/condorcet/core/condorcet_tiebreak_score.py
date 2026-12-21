from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable

from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrix
from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty
from javhar_ranking.condorcet.core.penalty_calculator import ranking_penalty
from javhar_ranking.dtypes.ranking import Ranking


@dc.dataclass(order=True, frozen=True, kw_only=True)
class CondorcetTiebreakScore:
    """
    Four penalties of a ranking under a Condorcet matrix $M$, used to break ties
    between rankings with the same penalty under $M$:

    1. `kemeny`: the penalty under $M$ (the Kemeny score);
    2. `borda`: the penalty under the Borda matrix of $M$;
    3. `sign_kemeny`: the penalty under the sign of $M$, which counts the pairs ranked
       against the majority in $M$;
    4. `sign_borda`: the penalty under the sign of the Borda matrix of $M$, which
       counts the pairs ranked against the Borda counts.

    Scores compare lexicographically, in that order: lower is better.
    """

    # `order=True` compares the fields in declaration order, so this order *is* the
    # tiebreak rule: reordering the fields changes which ranking wins.
    kemeny: CondorcetPenalty
    borda: CondorcetPenalty
    sign_kemeny: CondorcetPenalty
    sign_borda: CondorcetPenalty

    @classmethod
    def of[Participant: Hashable](
        cls, ranking: Ranking[Participant], matrix: CondorcetMatrix[Participant]
    ) -> CondorcetTiebreakScore:
        return cls(
            kemeny=ranking_penalty(ranking, matrix),
            borda=ranking_penalty(ranking, matrix.borda),
            sign_kemeny=ranking_penalty(ranking, matrix.sign),
            sign_borda=ranking_penalty(ranking, matrix.borda.sign),
        )
