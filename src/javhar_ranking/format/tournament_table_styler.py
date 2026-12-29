from __future__ import annotations

import dataclasses as dc
from collections.abc import Hashable

from javhar_ranking.format.ranked_outcome import (
    LOSS,
    TIE,
    VIOLATING_LOSS,
    VIOLATING_WIN,
    WIN,
    RankedOutcome,
)
from javhar_ranking.format.tournament_table import TournamentTable, TournamentTableRow
from javhar_ranking.tournament.duel_score import DuelScore

try:
    import pandas as pd
    import pandas.io.formats.style as pstyle
    from pandas.io.formats.style_render import CSSDict, CSSStyles
except ModuleNotFoundError as exc:
    if exc.name not in ("pandas", "jinja2"):
        raise
    raise ImportError("Install javhar-ranking[styling] to use this module.") from exc


@dc.dataclass(frozen=True, kw_only=True)
class TournamentTableStyler:
    """
    Renders a `TournamentTable` as a styled pandas dataframe, for display in a
    notebook.
    """

    win_colour: str
    loss_colour: str
    tie_colour: str
    violating_win_colour: str
    violating_loss_colour: str
    score_text_colour: str
    diagonal_colour: str
    diagonal_text_colour: str
    diagonal_text_length: int
    index_text_colour: str
    show_column_headers: bool = True
    show_match_results: bool = True
    show_total_scores: bool = True

    @classmethod
    def classic(cls) -> TournamentTableStyler:
        """
        The palette of the original notebook tables: pastel greens and reds for wins
        and losses, darker shades for violating ones, and grey diagonal labels.
        """
        return cls(
            win_colour="#dcffdc",
            loss_colour="#ffeeee",
            tie_colour="#fffde7",
            violating_win_colour="#c8e9c8",
            violating_loss_colour="#ffcdd2",
            score_text_colour="#000000",
            diagonal_colour="#b7b7b7",
            diagonal_text_colour="#ffffff",
            diagonal_text_length=3,
            index_text_colour="#000088",
        )

    @property
    def _table_styles(self) -> CSSStyles:
        hidden_headers = [] if self.show_column_headers else _HIDDEN_HEADER_STYLES
        return [
            _CELL_STYLE,
            self._heading_style("th.col_heading", "center"),
            self._heading_style("th.row_heading", "left"),
            _style(
                f"td.{_DIAGONAL_CLASS}",
                ("background-color", self.diagonal_colour),
                ("color", self.diagonal_text_colour),
            ),
            *(
                _style(
                    f"td.{outcome.value}",
                    ("background-color", colour),
                    ("color", self.score_text_colour),
                )
                for outcome, colour in self._outcome_colours.items()
            ),
            *hidden_headers,
        ]

    @property
    def _outcome_colours(self) -> dict[RankedOutcome, str]:
        return {
            WIN: self.win_colour,
            LOSS: self.loss_colour,
            TIE: self.tie_colour,
            VIOLATING_WIN: self.violating_win_colour,
            VIOLATING_LOSS: self.violating_loss_colour,
        }

    def style[Participant: Hashable, ScoreUnit](
        self, table: TournamentTable[Participant, ScoreUnit]
    ) -> pstyle.Styler:
        index = [str(participant) for participant in table.participants]
        content = pd.DataFrame(
            [self._content_row(row) for row in table.rows],
            index=index,
            columns=self._columns(len(index)),
        )
        classes = pd.DataFrame(
            [self._class_row(row) for row in table.rows],
            index=index,
            columns=content.columns,
        )
        styler = content.style.set_td_classes(classes)
        return styler.set_table_styles(self._table_styles)

    def _columns(self, num_participants: int) -> list[str]:
        columns = [str(col) for col in range(1, num_participants + 1)]
        if self.show_match_results:
            columns += ["M", "MD"]
        if self.show_total_scores:
            columns += ["T", "TD"]
        return columns

    def _content_row[Participant: Hashable, ScoreUnit](
        self, row: TournamentTableRow[Participant, ScoreUnit]
    ) -> list[str]:
        diagonal = str(row.participant)[: self.diagonal_text_length]
        entries = [diagonal if cell is None else str(cell.score) for cell in row.cells]
        if self.show_match_results:
            entries += [str(row.match_results), _difference(row.match_results)]
        if self.show_total_scores:
            entries += [str(row.total_score), _difference(row.total_score)]
        return entries

    def _heading_style(self, selector: str, align: str) -> CSSDict:
        return _style(
            selector,
            ("text-align", align),
            ("border", "2px solid #e6e6e6"),
            ("background-color", "#fafafa"),
            ("color", self.index_text_colour),
        )

    def _class_row[Participant: Hashable, ScoreUnit](
        self, row: TournamentTableRow[Participant, ScoreUnit]
    ) -> list[str]:
        classes = [
            _DIAGONAL_CLASS if cell is None else cell.outcome.value for cell in row.cells
        ]
        num_score_columns = 2 * (self.show_match_results + self.show_total_scores)
        return classes + [""] * num_score_columns


def _difference[ScoreUnit](score: DuelScore[ScoreUnit]) -> str:
    margin = score.lhs - score.rhs
    return "=" if margin == 0 else f"{margin:+}"


def _style(selector: str, *props: tuple[str, str]) -> CSSDict:
    return {"selector": selector, "props": list(props)}


_DIAGONAL_CLASS = "diag"
_CELL_STYLE = _style("td", ("text-align", "center"), ("border", "2px solid #ffffff"))
_HIDDEN_HEADER_STYLES = [
    _style("thead", ("display", "none")),
    _style("th.blank", ("display", "none")),
]
