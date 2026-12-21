"""
Phantom unit types for `DuelScore[ScoreUnit]`. They are never instantiated: they exist only so
that the type checker can tell apart scores that count different things.
"""

from typing import final


@final
class Votes:
    """
    Pairwise preferences: one per ballot that ranks one participant above the other.
    """


@final
class Matches:
    """
    Head-to-head matchups won and lost.
    """
