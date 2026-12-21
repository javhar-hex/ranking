import pytest
from javhar_util.immutables import ZMap, ZVec

from javhar_ranking.condorcet.core.condorcet_matrix import (
    CondorcetMatrix,
    CondorcetMatrixBuilder,
)

ABC = ["A", "B", "C"]
ENTRIES = [[0, 1, -2], [-1, 0, 4], [2, -4, 0]]


def _matrix(items: list[str], entries: list[list[int]]) -> CondorcetMatrix[str]:
    return CondorcetMatrix(items=ZVec(items), entries=_zvec(entries))


def _zvec(entries: list[list[int]]) -> ZVec[ZVec[int]]:
    return ZVec(ZVec(row) for row in entries)


def test_fields() -> None:
    matrix = _matrix(ABC, ENTRIES)
    assert matrix.items == ZVec(ABC)
    assert matrix.entries == _zvec(ENTRIES)
    assert matrix.num_items == 3


@pytest.mark.parametrize(
    ("items", "entries"),
    [
        (["A", "A"], [[0, 1], [-1, 0]]),
        (["A", "B"], [[0, 1]]),
        (["A", "B"], [[0, 1, 0], [-1, 0, 0]]),
        (["A", "B"], [[0, 1], [1, 0]]),
        (["A", "B"], [[1, 1], [-1, 0]]),
    ],
)
def test_invalid_matrices_are_rejected(
    items: list[str], entries: list[list[int]]
) -> None:
    with pytest.raises(ValueError):
        _matrix(items, entries)


def test_index() -> None:
    assert _matrix(ABC, ENTRIES).index == ZMap({"A": 0, "B": 1, "C": 2})


def test_entry() -> None:
    matrix = _matrix(ABC, ENTRIES)
    assert (matrix.entry(0, 1), matrix.entry(1, 0), matrix.entry(2, 1)) == (1, -1, -4)


def test_penalty() -> None:
    matrix = _matrix(ABC, ENTRIES)
    assert [matrix.penalty(0, col).value for col in range(3)] == [0, 0, 2]


def test_borda() -> None:
    borda = _matrix(ABC, ENTRIES).borda
    assert borda == _matrix(ABC, [[0, -4, 1], [4, 0, 5], [-1, -5, 0]])


def test_sign() -> None:
    sign = _matrix(ABC, ENTRIES).sign
    assert sign == _matrix(ABC, [[0, 1, -1], [-1, 0, 1], [1, -1, 0]])


def test_builder() -> None:
    matrix = (
        CondorcetMatrixBuilder[str](["A", "B", "C", "D"])
        .set_entry("A", "B", 3)
        .set_entry("B", "C", 5)
        .set_entry("D", "A", 8)
        .build()
    )
    expected = [[0, 3, 0, -8], [-3, 0, 5, 0], [0, -5, 0, 0], [8, 0, 0, 0]]
    assert matrix == _matrix(["A", "B", "C", "D"], expected)


def test_builder_set_entry_replaces() -> None:
    matrix = (
        CondorcetMatrixBuilder[str](ABC).set_entry("A", "B", 3).set_entry("B", "A", 2)
    )
    assert matrix.build().entry(0, 1) == -2


def test_builder_unknown_item() -> None:
    with pytest.raises(ValueError):
        CondorcetMatrixBuilder[str](ABC).set_entry("A", "E", 3)


def test_builder_rejects_self_entry() -> None:
    with pytest.raises(ValueError):
        CondorcetMatrixBuilder[str](ABC).set_entry("A", "A", 3)


def test_builder_rejects_duplicate_items() -> None:
    with pytest.raises(ValueError):
        CondorcetMatrixBuilder[str](["A", "B", "A"])


def test_built_matrix_is_unaffected_by_later_builder_calls() -> None:
    builder = CondorcetMatrixBuilder[str](ABC).set_entry("A", "B", 3)
    first = builder.build()
    builder.set_entry("A", "C", 5)
    assert first == _matrix(ABC, [[0, 3, 0], [-3, 0, 0], [0, 0, 0]])


def test_restricted_to() -> None:
    restricted = _matrix(ABC, ENTRIES).restricted_to(["C", "A"])
    assert restricted == _matrix(["C", "A"], [[0, 2], [-2, 0]])


def test_restricted_to_rejects_unknown_item() -> None:
    with pytest.raises(KeyError):
        _matrix(ABC, ENTRIES).restricted_to(["A", "E"])
