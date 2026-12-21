import pytest
from javhar_util.immutables import ZMap

from javhar_ranking.tournament.duel import Duel
from javhar_ranking.tournament.duel_score import DuelScore
from javhar_ranking.tournament.score_units import Matches, Votes
from javhar_ranking.tournament.tournament import Tournament, TournamentBuilder

ZERO = DuelScore[Votes](lhs=0, rhs=0)


def _votes(lhs: int, rhs: int) -> DuelScore[Votes]:
    return DuelScore[Votes](lhs=lhs, rhs=rhs)


def _matches(lhs: int, rhs: int) -> DuelScore[Matches]:
    return DuelScore[Matches](lhs=lhs, rhs=rhs)


def _duel(lhs: str, rhs: str, score: DuelScore[Votes]) -> Duel[str, Votes]:
    return Duel(lhs=lhs, rhs=rhs, score=score)


def _mirrored(lhs: str, rhs: str, score: DuelScore[Votes]) -> set[Duel[str, Votes]]:
    return {_duel(lhs, rhs, score), _duel(rhs, lhs, score.swapped)}


def _abc() -> Tournament[str, Votes]:
    #  A   2-1  0-0
    # 1-2   B   1-0
    # 0-0  0-1   C
    return (
        TournamentBuilder[str, Votes]()
        .add_win("A", "B")
        .add_win("A", "B")
        .add_win("B", "A")
        .add_win("B", "C")
        .build()
    )


def _five_sides() -> Tournament[str, Votes]:
    paths = [["A", "B", "C", "D", "E"], ["B", "D", "A", "E", "C"]]
    return TournamentBuilder[str, Votes]().add_paths(paths).build()


def test_mirrored_scores_are_accepted() -> None:
    scores = ZMap({"A": ZMap({"B": _votes(3, 2)}), "B": ZMap({"A": _votes(2, 3)})})
    assert Tournament(scores=scores).score_or_zero("A", "B") == _votes(3, 2)


def test_unmirrored_score_is_rejected() -> None:
    with pytest.raises(ValueError):
        Tournament(scores=ZMap({"A": ZMap({"B": _votes(3, 2)})}))


def test_wrongly_mirrored_score_is_rejected() -> None:
    scores = ZMap({"A": ZMap({"B": _votes(3, 2)}), "B": ZMap({"A": _votes(3, 2)})})
    with pytest.raises(ValueError):
        Tournament(scores=scores)


def test_score_against_oneself_is_rejected() -> None:
    with pytest.raises(ValueError):
        Tournament(scores=ZMap({"A": ZMap({"A": ZERO})}))


def test_sides() -> None:
    assert set(_abc().sides) == {"A", "B", "C"}


def test_score_or_zero() -> None:
    tournament = _abc()
    assert tournament.score_or_zero("A", "B") == _votes(2, 1)
    assert tournament.score_or_zero("B", "A") == _votes(1, 2)
    assert tournament.score_or_zero("A", "C") == ZERO


def test_duels() -> None:
    expected = _mirrored("A", "B", _votes(2, 1)) | _mirrored("B", "C", _votes(1, 0))
    assert set(_abc().duels()) == expected


@pytest.mark.parametrize(
    ("side", "expected"),
    [("A", _matches(1, 0)), ("B", _matches(1, 1)), ("C", _matches(0, 1))],
)
def test_match_results(side: str, expected: DuelScore[Matches]) -> None:
    assert _abc().match_results(side) == expected


@pytest.mark.parametrize(
    ("side", "expected"), [("A", _votes(2, 1)), ("B", _votes(2, 2)), ("C", _votes(0, 1))]
)
def test_total_score(side: str, expected: DuelScore[Votes]) -> None:
    assert _abc().total_score(side) == expected


def test_select() -> None:
    _assert_restriction(_five_sides().select(["A", "B", "C"]), {"A", "B", "C"})


def test_drop() -> None:
    _assert_restriction(_five_sides().drop({"A", "B"}), {"C", "D", "E"})


def _assert_restriction(restricted: Tournament[str, Votes], sides: set[str]) -> None:
    full = _five_sides()
    assert set(restricted.sides) == sides
    for lhs in sides:
        for rhs in sides - {lhs}:
            assert restricted.score_or_zero(lhs, rhs) == full.score_or_zero(lhs, rhs)


def test_builder_empty() -> None:
    tournament = TournamentBuilder[str, Votes]().build()
    assert set(tournament.sides) == set()
    assert set(tournament.duels()) == set()


def test_builder_add_path() -> None:
    tournament = TournamentBuilder[str, Votes]().add_path(["A", "B", "C"]).build()
    assert set(tournament.duels()) == (
        _mirrored("A", "B", _votes(1, 0))
        | _mirrored("A", "C", _votes(1, 0))
        | _mirrored("B", "C", _votes(1, 0))
    )


def test_builder_add_paths() -> None:
    paths = [("A", "B", "C"), ("C", "D", "B")]
    tournament = TournamentBuilder[str, Votes]().add_paths(paths).build()
    assert set(tournament.duels()) == (
        _mirrored("A", "B", _votes(1, 0))
        | _mirrored("A", "C", _votes(1, 0))
        | _mirrored("B", "C", _votes(1, 1))
        | _mirrored("C", "D", _votes(1, 0))
        | _mirrored("D", "B", _votes(1, 0))
    )


def test_builder_path_with_repeated_side_fails_to_build() -> None:
    builder = TournamentBuilder[str, Votes]().add_path(["A", "B", "A"])
    with pytest.raises(ValueError):
        builder.build()


def test_built_tournament_is_unaffected_by_later_builder_calls() -> None:
    builder = TournamentBuilder[str, Votes]()
    tournament = builder.build()
    builder.add_win("A", "B")
    assert set(tournament.sides) == set()
