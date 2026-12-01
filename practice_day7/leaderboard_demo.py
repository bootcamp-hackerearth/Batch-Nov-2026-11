"""Leaderboard built with collections.namedtuple and sorted()."""

from collections import namedtuple
from operator import attrgetter

Player = namedtuple("Player", ["name", "score", "completed_labs"])


def rank_leaderboard(players: list[Player]) -> list[Player]:
    """Sort players by score descending, then completed_labs descending, then name."""
    return sorted(
        sorted(players, key=attrgetter("name")),
        key=attrgetter("score", "completed_labs"),
        reverse=True,
    )


if __name__ == "__main__":
    board = [
        Player("Edwin", 94, 7),
        Player("Adwaid", 96, 7),
        Player("Althaf", 94, 6),
        Player("Maya", 89, 7),
    ]
    for idx, p in enumerate(rank_leaderboard(board), start=1):
        print(f"#{idx} {p.name} - score={p.score}, labs={p.completed_labs}")
