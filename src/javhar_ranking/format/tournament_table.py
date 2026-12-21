from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable

from javhar_util.immutables import ZVec

from javhar_ranking.dtypes.ranking import Ranking
from javhar_ranking.format.ranked_outcome import RankedOutcome
from javhar_ranking.tournament.duel_score import DuelScore
from javhar_ranking.tournament.score_units import Matches
from javhar_ranking.tournament.tournament import Tournament


@dc.dataclass(frozen=True)
class TournamentTable[Participant: Hashable, ScoreUnit]:
    """
    A presentation-neutral cross table of a tournament: its sides in the order of a
    ranking, with the head-to-head score of every pair, and each side's match results
    and total score. Renderers turn it into a notebook table, JSON for a web app, and
    so on.
    """

    rows: ZVec[TournamentTableRow[Participant, ScoreUnit]]

    def __post_init__(self) -> None:
        if len({row.side for row in self.rows}) != len(self.rows):
            raise ValueError("Each side must have exactly one row.")
        for idx, row in enumerate(self.rows):
            if len(row.cells) != len(self.rows):
                raise ValueError(f"Row {row.side} does not have one cell per side.")
            for col, cell in enumerate(row.cells):
                if (cell is None) != (col == idx):
                    raise ValueError(
                        f"Row {row.side} must be empty on the diagonal only."
                    )

    @classmethod
    def of(
        cls, tournament: Tournament[Participant, ScoreUnit], order: Ranking[Participant]
    ) -> TournamentTable[Participant, ScoreUnit]:
        unknown = [side for side in order if side not in tournament.sides]
        if unknown:
            raise ValueError(f"Sides not in the tournament: {unknown}")
        return cls(
            rows=ZVec(
                TournamentTableRow[Participant, ScoreUnit].of(tournament, order, idx)
                for idx in range(len(order))
            )
        )

    @property
    def sides(self) -> ZVec[Participant]:
        return ZVec(row.side for row in self.rows)


@dc.dataclass(frozen=True, kw_only=True)
class TournamentTableRow[Participant: Hashable, ScoreUnit]:
    """
    One side's row. `cells` has one entry per column, and is None on the diagonal.
    """

    side: Participant
    cells: ZVec[TournamentTableCell[ScoreUnit] | None]
    match_results: DuelScore[Matches]
    total_score: DuelScore[ScoreUnit]

    @classmethod
    def of(
        cls,
        tournament: Tournament[Participant, ScoreUnit],
        order: Ranking[Participant],
        idx: int,
    ) -> TournamentTableRow[Participant, ScoreUnit]:
        side = order[idx]
        return cls(
            side=side,
            cells=ZVec(
                None
                if col == idx
                else TournamentTableCell[ScoreUnit].of(
                    tournament.score_or_zero(side, opponent), ranked_above=idx < col
                )
                for col, opponent in enumerate(order)
            ),
            match_results=tournament.match_results(side),
            total_score=tournament.total_score(side),
        )


@dc.dataclass(frozen=True, kw_only=True)
class TournamentTableCell[ScoreUnit]:
    """
    One off-diagonal cell: the row side's score against the column side.
    """

    score: DuelScore[ScoreUnit]
    outcome: RankedOutcome

    @classmethod
    def of(
        cls, score: DuelScore[ScoreUnit], *, ranked_above: bool
    ) -> TournamentTableCell[ScoreUnit]:
        return cls(
            score=score, outcome=RankedOutcome.of(score, ranked_above=ranked_above)
        )
