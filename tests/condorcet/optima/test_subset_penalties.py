import pytest
from javhar_util.dtypes.bitmask import BitMask

from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrixBuilder
from javhar_ranking.condorcet.core.condorcet_penalty import CondorcetPenalty
from javhar_ranking.condorcet.optima.subset_penalties import CondorcetSubsetPenalties

ITEMS = "ABCDE"
NUM_MASKS = 1 << len(ITEMS)


def _penalties() -> CondorcetSubsetPenalties[str]:
    entries = {"AB": -4, "AC": 2, "AD": 1, "AE": -8, "BC": -128}
    entries |= {"BD": -32, "BE": 512, "CD": -16, "CE": 256, "DE": -64}
    builder = CondorcetMatrixBuilder[str](list(ITEMS))
    for pair, value in entries.items():
        builder.set_entry(pair[0], pair[1], value)
    return CondorcetSubsetPenalties[str](matrix=builder.build())


PENALTIES = _penalties()


def _table(*rows: str) -> list[int | None]:
    """One value per mask, 16 masks per row; `-` marks a mask with no value."""
    return [None if v == "-" else int(v) for row in rows for v in row.split()]


def _full_table(*rows: str) -> list[int]:
    return [int(v) for row in rows for v in row.split()]


SPLIT = _full_table(
    "0 3 516 515 384 385 772 769 48 50 532 530 416 416 772 768",
    "72 67 76 67 200 193 76 65 56 50 28 18 168 160 12 0",
)
OPTIMAL = _full_table(
    "0 0 0 0 0 0 0 2 0 0 0 1 0 0 0 3",
    "0 0 0 0 0 2 0 2 0 0 32 32 16 18 48 50",
)
INCREMENTAL = [
    _table("0 - 4 - 0 - 4 - 0 - 4 - 0 - 4 -", "8 - 12 - 8 - 12 - 8 - 12 - 8 - 12 -"),
    _table(
        "0 0 - - 128 128 - - 32 32 - - 160 160 - -",
        "0 0 - - 128 128 - - 32 32 - - 160 160 - -",
    ),
    _table("0 2 0 2 - - - - 16 18 16 18 - - - -", "0 2 0 2 - - - - 16 18 16 18 - - - -"),
    _table("0 1 0 1 0 1 0 1 - - - - - - - -", "64 65 64 65 64 65 64 65 - - - - - - - -"),
    _table(
        "0 0 512 512 256 256 768 768 0 0 512 512 256 256 768 768",
        "- - - - - - - - - - - - - - - -",
    ),
]


def test_items() -> None:
    assert "".join(PENALTIES.items) == ITEMS


def test_optimal_penalty_of() -> None:
    actual = [
        PENALTIES.optimal_penalty_of(BitMask.of(m)).value for m in range(NUM_MASKS)
    ]
    assert actual == OPTIMAL


def test_optimal_penalty() -> None:
    assert PENALTIES.optimal_penalty == CondorcetPenalty(value=50)


@pytest.mark.parametrize("idx", range(len(ITEMS)))
def test_incremental_penalty(idx: int) -> None:
    for mask, expected in enumerate(INCREMENTAL[idx]):
        if expected is not None:
            actual = PENALTIES.incremental_penalty(idx, BitMask.of(mask))
            assert actual == CondorcetPenalty(value=expected)


def test_incremental_penalty_rejects_item_in_mask() -> None:
    with pytest.raises(ValueError):
        PENALTIES.incremental_penalty(0, BitMask.of(1))


@pytest.mark.parametrize("tail_size", range(len(ITEMS) + 1))
def test_optimal_tails(tail_size: int) -> None:
    of_size = [m for m in range(NUM_MASKS) if m.bit_count() == tail_size]
    penalty = min(SPLIT[m] for m in of_size)
    best = PENALTIES.optimal_tails(tail_size)
    assert best.penalty == CondorcetPenalty(value=penalty)
    assert list(best.tails) == [BitMask.of(m) for m in of_size if SPLIT[m] == penalty]
