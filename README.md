# javhar-ranking

Condorcet rankings of tournaments. Feed in pairwise results (votes, ballots or match
wins), and get back the rankings that disagree with the fewest pairwise majorities,
grouped into clusters where the majorities leave the order open.

[Try the Condorcet ranking app](https://tools.javhar.net/condorcet/) to paste ballots,
inspect head-to-head scores and compare optimal rankings in your browser.

## Example

```python
from javhar_ranking.condorcet.optima.exact_optima import ExactOptima
from javhar_ranking.tournament.score_units import Votes
from javhar_ranking.tournament.tournament import TournamentBuilder
from javhar_ranking.tournament_ranking import tournament_ranking

ballots = ["abcde", "acdbe", "adbce", "ba", "ce"]
tournament = TournamentBuilder[str, Votes]().add_paths(list(b) for b in ballots).build()
ranking = tournament_ranking(tournament, optima=ExactOptima, tiebreak=True)
```

## Packages

- `javhar_ranking.tournament`: `Tournament`, a set of pairwise duels and their scores,
  built with `TournamentBuilder`.
- `javhar_ranking.condorcet.core`: the Condorcet matrix of a tournament, its
  decomposition into clusters, and the penalty of a ranking against it.
- `javhar_ranking.condorcet.optima`: ways to find a cluster's optimal rankings, such as
  `ExactOptima`.
- `javhar_ranking.dtypes`: rankings, segmented rankings and clustered rankings.
- `javhar_ranking.format`: a tournament as a table, and a pandas `Styler` for it.

## Installation

```
pip install "javhar-ranking @ git+https://github.com/javhar-hex/ranking"
```

Requires Python 3.12 or later. Depends on
[javhar-util](https://github.com/javhar-hex/util) with its `graphs` extra,
NumPy and SciPy. Ranking and `TournamentTable` work with the base install.
For `TournamentTableStyler`, include pandas and Jinja2 with the `styling` extra.

```
pip install "javhar-ranking[styling] @ git+https://github.com/javhar-hex/ranking"
```

## Development

```
pip install -e ".[styling,dev]"
pytest
mypy src tests
ruff check && ruff format --check
```

## Licence

Apache License 2.0; see `LICENSE`.
