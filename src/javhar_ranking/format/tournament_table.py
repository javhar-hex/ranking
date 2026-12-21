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
    A presentation-neutral cross table of a tournament: its participants in the order
    of a ranking, with the head-to-head score of every pair, and each participant's match
    results and total score. Renderers turn it into a notebook table, JSON for a web app,
    and so on.

    `order` may leave out participants of the tournament. Those get no row or column,
    but still count towards the match results and total scores of the others.
    """

    tournament: Tournament[Participant, ScoreUnit]
    order: Ranking[Participant]

    def __post_init__(self) -> None:
        tournament_participants = self.tournament.participants
        unknown = [
            participant
            for participant in self.order
            if participant not in tournament_participants
        ]
        if unknown:
            raise ValueError(f"Participants not in the tournament: {unknown}")

    @property
    def participants(self) -> ZVec[Participant]:
        return self.order.items

    @cached_property
    def rows(self) -> ZVec[TournamentTableRow[Participant, ScoreUnit]]:
        return ZVec(self._row(idx) for idx in range(len(self.order)))

    def _row(self, idx: int) -> TournamentTableRow[Participant, ScoreUnit]:
        participant = self.order[idx]
        return TournamentTableRow(
            participant=participant,
            cells=ZVec(
                None
                if col == idx
                else TournamentTableCell(
                    score=self.tournament.score_or_zero(participant, opponent),
                    ranked_above=idx < col,
                )
                for col, opponent in enumerate(self.order)
            ),
            match_results=self.tournament.match_results(participant),
            total_score=self.tournament.total_score(participant),
        )


@dc.dataclass(frozen=True, kw_only=True)
class TournamentTableRow[Participant: Hashable, ScoreUnit]:
    """
    One participant's row. `cells` has one entry per column, and is None on the diagonal.
    """

    participant: Participant
    cells: ZVec[TournamentTableCell[ScoreUnit] | None]
    match_results: DuelScore[Matches]
    total_score: DuelScore[ScoreUnit]


@dc.dataclass(frozen=True, kw_only=True)
class TournamentTableCell[ScoreUnit]:
    """
    One off-diagonal cell: the row participant's score against the column participant,
    and whether the row participant is ranked above the column participant.
    """

    score: DuelScore[ScoreUnit]
    ranked_above: bool

    @property
    def outcome(self) -> RankedOutcome:
        return RankedOutcome.of(self.score, ranked_above=self.ranked_above)
