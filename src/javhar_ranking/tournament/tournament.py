from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable, Iterable, Iterator, Sequence
from typing import (
    Self,
)

from javhar_util.immutables import ZMap, ZSet

from javhar_ranking.tournament.duel import Duel
from javhar_ranking.tournament.duel_score import DuelScore
from javhar_ranking.tournament.score_units import Matches


@dc.dataclass(frozen=True)
class Tournament[Participant: Hashable, ScoreUnit]:
    """
    An immutable matrix of `DuelScore`s, accessible as a two-level map `lhs` → `rhs` →
    `DuelScore`. Every score is stored twice, once from the point of view of each
    participant, and no participant has a score against itself.

    Not all `(lhs, rhs)` pairs are guaranteed to be in the `scores` map. Use the
    provided `score_or_zero()` method that returns a 0-0 score if the pair is not in the
    map.

    To build a tournament in this mirrored state, use the provided `TournamentBuilder`.
    """

    scores: ZMap[Participant, ZMap[Participant, DuelScore[ScoreUnit]]]

    def __post_init__(self) -> None:
        for lhs, inner in self.scores.items():
            for rhs, score in inner.items():
                if lhs == rhs:
                    raise ValueError(
                        f"A participant cannot have a score against itself: {lhs}"
                    )
                mirror = self.scores.get(rhs)
                if mirror is None or mirror.get(lhs) != score.swapped:
                    raise ValueError(
                        f"The score of {lhs} against {rhs} is not mirrored by the "
                        f"score of {rhs} against {lhs}."
                    )

    @property
    def participants(self) -> ZSet[Participant]:
        return ZSet(self.scores.keys())

    def score_or_zero(self, lhs: Participant, rhs: Participant) -> DuelScore[ScoreUnit]:
        try:
            return self.scores[lhs][rhs]
        except KeyError:
            return DuelScore[ScoreUnit](lhs=0, rhs=0)

    def duels(self) -> Iterator[Duel[Participant, ScoreUnit]]:
        """
        Iterator over all the head-to-head duels in this tournament. Each head-to-head
        duel appears twice in this iteration: once from the perspective of each
        participant.
        """
        for lhs, inner in self.scores.items():
            for rhs, score in inner.items():
                yield Duel(lhs=lhs, rhs=rhs, score=score)

    def match_results(self, participant: Participant) -> DuelScore[Matches]:
        """
        Number of wins and losses for `participant` in head-to-head matchups.
        """
        wins = losses = 0
        for opponent in self.participants:
            score = self.score_or_zero(participant, opponent)
            if score.lhs > score.rhs:
                wins += 1
            elif score.lhs < score.rhs:
                losses += 1
        return DuelScore[Matches](lhs=wins, rhs=losses)

    def total_score(self, participant: Participant) -> DuelScore[ScoreUnit]:
        """
        Aggregate score for `participant` against all opponents.
        """
        score = DuelScore[ScoreUnit](lhs=0, rhs=0)
        for opponent in self.participants:
            score += self.score_or_zero(participant, opponent)
        return score

    def select(
        self, participants: Iterable[Participant]
    ) -> Tournament[Participant, ScoreUnit]:
        """
        Tournament restricted to just the `participants`, retaining the head-to-head
        scores.
        """
        return self._select(set(participants))

    def drop(
        self, participants: Iterable[Participant]
    ) -> Tournament[Participant, ScoreUnit]:
        """
        Tournament with `participants` removed, retaining the head-to-head scores of the
        remaining participants.
        """
        return self._select(set(self.participants) - set(participants))

    def _select(
        self, participants: set[Participant]
    ) -> Tournament[Participant, ScoreUnit]:
        d = {
            lhs: ZMap(
                {rhs: score for rhs, score in inner.items() if rhs in participants}
            )
            for lhs, inner in self.scores.items()
            if lhs in participants
        }
        return Tournament(scores=ZMap(d))


class TournamentBuilder[Participant: Hashable, ScoreUnit]:
    """
    Builder to construct a `Tournament` in a consistent and normalized state. The
    normalized state includes each head-to-head score twice: Once from the perspective
    of each participant.
    """

    def __init__(self) -> None:
        self._scores: dict[Participant, dict[Participant, DuelScore[ScoreUnit]]] = {}

    def add_paths(self, paths: Iterable[Sequence[Participant]]) -> Self:
        """
        Add a collection of paths. Each path encodes a full ranking of the participants
        in it. For each ordered pair in the path, a single win is recorded for the left
        hand side over the right hand side.
        """
        for path in paths:
            self.add_path(path)
        return self

    def add_path(self, path: Sequence[Participant]) -> Self:
        """
        Add one path, encoding a full ranking. For each ordered pair in the path, a
        single win is recorded for the left hand side over the right hand side.
        """
        for idx, rhs in enumerate(path):
            for lhs in path[:idx]:
                self.add_win(lhs, rhs)
        return self

    def add_win(self, lhs: Participant, rhs: Participant) -> Self:
        """
        Record a win of `lhs` against `rhs`, and a loss of `rhs` against `lhs`.
        """
        return self._add_score(lhs, rhs, DuelScore[ScoreUnit](lhs=1, rhs=0))._add_score(
            rhs, lhs, DuelScore[ScoreUnit](lhs=0, rhs=1)
        )

    def _add_score(
        self, lhs: Participant, rhs: Participant, score: DuelScore[ScoreUnit]
    ) -> Self:
        inner = self._scores.setdefault(lhs, {})
        inner[rhs] = inner.get(rhs, DuelScore[ScoreUnit](lhs=0, rhs=0)) + score
        return self

    def build(self) -> Tournament[Participant, ScoreUnit]:
        return Tournament(
            scores=ZMap({lhs: ZMap(inner) for lhs, inner in self._scores.items()})
        )
