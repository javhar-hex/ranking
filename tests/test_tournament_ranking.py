from javhar_util.immutables import ZSet

from javhar_ranking.condorcet.optima.exact_optima import CondorcetExactOptima
from javhar_ranking.dtypes.clustered_ranking import ClusteredRanking
from javhar_ranking.tournament.score_units import Votes
from javhar_ranking.tournament.tournament import Tournament, TournamentBuilder
from javhar_ranking.tournament_ranking import tournament_ranking

VOTES = ["abcde", "acdbe", "adbce", "ba", "ce"]


def _tournament(paths: list[str]) -> Tournament[str, Votes]:
    return TournamentBuilder[str, Votes]().add_paths(list(p) for p in paths).build()


def _ranking(
    tournament: Tournament[str, Votes], *, tiebreak: bool
) -> ClusteredRanking[str]:
    return tournament_ranking(tournament, optima=CondorcetExactOptima, tiebreak=tiebreak)


def _only_cluster_orders(ranking: ClusteredRanking[str]) -> list[set[str]]:
    (cluster,) = ranking.clusters
    return [
        {"".join(order) for order in segment.rankings} for segment in cluster.segments
    ]


def test_without_tiebreak() -> None:
    ranking = _ranking(_tournament(VOTES), tiebreak=False)
    assert _only_cluster_orders(ranking) == [{"a"}, {"bcd", "cdb", "dbc"}, {"e"}]
    assert ranking.unplaced == ZSet[str]([])


def test_with_tiebreak() -> None:
    ranking = _ranking(_tournament(VOTES), tiebreak=True)
    assert _only_cluster_orders(ranking) == [{"a"}, {"bcd"}, {"e"}]


def test_participant_with_only_ties_is_unplaced() -> None:
    ranking = _ranking(_tournament(["ab", "ac", "xb", "bx"]), tiebreak=False)
    assert _only_cluster_orders(ranking) == [{"a"}, {"b"}, {"c"}] or (
        _only_cluster_orders(ranking) == [{"a"}, {"c"}, {"b"}]
    )
    assert ranking.unplaced == ZSet("x")
