import pytest
from javhar_util.immutables import ZVec

from javhar_ranking.dtypes.ranking import Ranking
from javhar_ranking.format.ranked_outcome import TIE, VIOLATING_LOSS, VIOLATING_WIN, WIN
from javhar_ranking.format.tournament_table import (
    TournamentTable,
    TournamentTableCell,
    TournamentTableRow,
)
from javhar_ranking.tournament.duel_score import DuelScore
from javhar_ranking.tournament.score_units import Matches, Votes
from javhar_ranking.tournament.tournament import Tournament, TournamentBuilder


def _abc() -> Tournament[str, Votes]:
    return TournamentBuilder[str, Votes]().add_win("A", "B").add_win("C", "B").build()


def _table(order: list[str]) -> TournamentTable[str, Votes]:
    return TournamentTable.of(_abc(), Ranking[str].of(order))


def _cell(lhs: int, rhs: int) -> DuelScore[Votes]:
    return DuelScore[Votes](lhs=lhs, rhs=rhs)


def test_rows_follow_the_order() -> None:
    assert _table(["B", "A", "C"]).sides == ZVec(["B", "A", "C"])


def test_cells_carry_score_and_outcome() -> None:
    row = _table(["B", "A", "C"]).rows[0]
    assert row.cells == ZVec(
        [
            None,
            TournamentTableCell(score=_cell(0, 1), outcome=VIOLATING_LOSS),
            TournamentTableCell(score=_cell(0, 1), outcome=VIOLATING_LOSS),
        ]
    )


def test_win_and_tie_outcomes() -> None:
    cells = _table(["A", "C", "B"]).rows[0].cells
    assert [cell.outcome if cell else None for cell in cells] == [None, TIE, WIN]


def test_lower_side_beating_higher_is_a_violating_win() -> None:
    cell = _table(["B", "A", "C"]).rows[1].cells[0]
    assert cell is not None and cell.outcome == VIOLATING_WIN


def test_row_totals() -> None:
    row = _table(["A", "B", "C"]).rows[1]
    assert row.match_results == DuelScore[Matches](lhs=0, rhs=2)
    assert row.total_score == _cell(0, 2)


def test_unknown_side_is_rejected() -> None:
    with pytest.raises(ValueError):
        _table(["A", "B", "Z"])


def test_row_with_wrong_number_of_cells_is_rejected() -> None:
    row = _table(["A", "B"]).rows[0]
    with pytest.raises(ValueError):
        TournamentTable(rows=ZVec([row]))


def test_cell_on_the_diagonal_is_rejected() -> None:
    row = _table(["A", "B"]).rows[0]
    bad = TournamentTableRow(
        side=row.side,
        cells=ZVec([row.cells[1], row.cells[1]]),
        match_results=row.match_results,
        total_score=row.total_score,
    )
    with pytest.raises(ValueError):
        TournamentTable(rows=ZVec([bad, _table(["A", "B"]).rows[1]]))
