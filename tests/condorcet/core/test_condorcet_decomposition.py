from javhar_util.immutables import ZSet

from javhar_ranking.condorcet.core.condorcet_decomposition import CondorcetDecomposition
from javhar_ranking.condorcet.core.condorcet_matrix import CondorcetMatrixBuilder


def _decomposition(entries: dict[str, int]) -> CondorcetDecomposition[str]:
    builder = CondorcetMatrixBuilder[str](list("abcdxyz"))
    for pair, value in entries.items():
        builder.set_entry(pair[0], pair[1], value)
    return CondorcetDecomposition[str](matrix=builder.build())


CYCLE_THEN_D_AND_XY = {"ab": 1, "bc": 1, "ca": 1, "cd": 2, "xy": 1}


def _component_items(decomposition: CondorcetDecomposition[str]) -> set[str]:
    return {
        " ".join("".join(component.items) for component in cluster.components)
        for cluster in decomposition.clusters
    }


def test_unplaced_have_no_decisive_entry() -> None:
    assert _decomposition(CYCLE_THEN_D_AND_XY).unplaced == ZSet("z")


def test_clusters_list_components_in_order() -> None:
    assert _component_items(_decomposition(CYCLE_THEN_D_AND_XY)) == {"abc d", "x y"}


def test_negative_entry_points_the_other_way() -> None:
    assert "y x" in _component_items(_decomposition({"xy": -1, "ab": 1, "bc": 1}))


def test_ties_do_not_connect() -> None:
    decomposition = _decomposition({"ab": 0, "xy": 1})
    assert decomposition.unplaced == ZSet("abcdz")


def test_component_keeps_its_entries() -> None:
    (cluster,) = _decomposition({"ab": 3, "bc": 1, "ca": 1}).clusters
    (component,) = cluster.components
    assert "".join(component.items) == "abc"
    assert component.entries[0][1] == 3
