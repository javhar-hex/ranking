from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable
from functools import cached_property

from javhar_util.immutables import ZVec

from javhar_ranking.dtypes.ranking import Ranking
from javhar_ranking.format.ranked_outcome import RankedOutcome
from javhar_ranking.tournament.duel_score import DuelScore
from javhar_ranking.tournament.score_units import Matches
from javhar_ranking.tournament.tournament import Tournament


@dc.dataclass(frozen=True, kw_only=True)
class TournamentTable[Participant: Hashable, ScoreUnit]:
    """
    A presentation-neutral cross table of a tournament: its sides in the order of a
    ranking, with the head-to-head score of every pair, and each side's match results
    and total score. Renderers turn it into a notebook table, JSON for a web app, and
    so on.

    `order` may leave out sides of the tournament. Those get no row or column, but still
    count towards the match results and total scores of the others.
    """

    tournament: Tournament[Participant, ScoreUnit]
    order: Ranking[Participant]

    def __post_init__(self) -> None:
        tournament_sides = self.tournament.sides
        unknown = [side for side in self.order if side not in tournament_sides]
        if unknown:
            raise ValueError(f"Sides not in the tournament: {unknown}")

    @property
    def sides(self) -> ZVec[Participant]:
        return self.order.items

    @cached_property
    def rows(self) -> ZVec[TournamentTableRow[Participant, ScoreUnit]]:
        return ZVec(self._row(idx) for idx in range(len(self.order)))

    def _row(self, idx: int) -> TournamentTableRow[Participant, ScoreUnit]:
        side = self.order[idx]
        return TournamentTableRow(
            side=side,
            cells=ZVec(
                None
                if col == idx
                else TournamentTableCell(
                    score=self.tournament.score_or_zero(side, opponent),
                    ranked_above=idx < col,
                )
                for col, opponent in enumerate(self.order)
            ),
            match_results=self.tournament.match_results(side),
            total_score=self.tournament.total_score(side),
        )


@dc.dataclass(frozen=True, kw_only=True)
class TournamentTableRow[Participant: Hashable, ScoreUnit]:
    """
    One side's row. `cells` has one entry per column, and is None on the diagonal.
    """

    side: Participant
    cells: ZVec[TournamentTableCell[ScoreUnit] | None]
    match_results: DuelScore[Matches]
    total_score: DuelScore[ScoreUnit]


@dc.dataclass(frozen=True, kw_only=True)
class TournamentTableCell[ScoreUnit]:
    """
    One off-diagonal cell: the row side's score against the column side, and whether the
    row side is ranked above the column side.
    """

    score: DuelScore[ScoreUnit]
    ranked_above: bool

    @property
    def outcome(self) -> RankedOutcome:
        return RankedOutcome.of(self.score, ranked_above=self.ranked_above)
