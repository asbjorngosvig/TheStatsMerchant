"""The pairs of Pick a player: two players who are hard to choose between.

Everyone gets the same pairs in the same order. So the first ones collect answers quickly, and a visitor really sees
what others chose. A new list begins every second Monday. It is not saved, because it follows from the date and the
stats. New data only moves the pairs whose players changed.

Four stats are always shown, and two change from pair to pair. Those follow from the pair, not from the list or the
visitor, so that the answers of a pair can be added up. New data can still change them, when one of the two players is
no longer ranked in a percentage. So the answers are counted apart for each two stats, see answers.py.
"""
import hashlib
import math
from collections import Counter
from collections.abc import Callable
from datetime import UTC, date, datetime
from itertools import combinations

ALWAYS = ("PTS_PG", "REB_PG", "AST_PG", "STOCKS_PG")  # what the visitor sees of both, and one of each of CHANGING
# Win Shares per 48 minutes and not their total, which mostly tells who has played the most games.
CHANGING = (("TS_PCT", "EFG_PCT", "FG3_PCT", "FT_PCT"), ("BPM", "PER", "WS_PER48", "USG_PCT", "TOV_PG"))
# Every regular has the first of each, so there is always one to show. The website uses them if it is told nothing.
USUAL = tuple(stats[0] for stats in CHANGING)
STATS = (*ALWAYS, *(stat for stats in CHANGING for stat in stats))
FEW_SHOTS = {"FG3_PCT", "FT_PCT"}  # a regular may hardly take any, and then the percentage says nothing
LOW_IS_GOOD = {"TOV_PG"}
NEUTRAL = {"USG_PCT"}  # a large role is neither good nor bad, so it does not count as being ahead
RATING = "RATING"
MINUTES = 24  # per game, for a regular
CLOSEST, FURTHEST = 2, 6  # points of rating between the two. Less makes no real difference, and more is too easy.
MOST = 200  # pairs in a list, far more than anyone plays in two weeks
DAYS = 14
MONDAY = date(2026, 1, 5)

Enough = Callable[[dict, str], bool]  # whether a player has the shots to be ranked in a percentage


def period(now: datetime | None = None) -> int:
    """The number of the list. A new one begins every second Monday, at midnight UTC."""
    return ((now or datetime.now(UTC)).astimezone(UTC).date() - MONDAY).days // DAYS


def regulars(players: list[dict]) -> list[dict]:
    return [p for p in players if all(p.get(c) is not None for c in (*ALWAYS, *USUAL, RATING, "MIN_PG"))
            and p["MIN_PG"] >= MINUTES]


def lot(what: str) -> int:
    """Chance, but always with the same result."""
    return int.from_bytes(hashlib.sha256(what.encode()).digest()[:6])


def changing(a: dict, b: dict, enough: Enough) -> tuple[str, ...]:
    """The two stats that are only shown for some pairs: the first ones drawn that say something about both players."""
    ids = "{}-{}".format(*sorted(p["PLAYER_ID"] for p in (a, b)))

    def usable(stat):
        return all(p.get(stat) is not None and (stat not in FEW_SHOTS or enough(p, stat)) for p in (a, b))
    return tuple(min(filter(usable, stats), key=lambda stat: lot(f"{ids}:{stat}")) for stats in CHANGING)


def similar(a: dict, b: dict) -> bool:
    return CLOSEST <= abs(a[RATING] - b[RATING]) <= FURTHEST


def unclear(a: dict, b: dict, stats: tuple[str, ...]) -> bool:
    """Nobody is ahead in everything that is shown."""
    def ahead(x, y):
        return all(x[c] <= y[c] if c in LOW_IS_GOOD else x[c] >= y[c] for c in stats if c not in NEUTRAL)
    return not ahead(a, b) and not ahead(b, a)


def same_kind(a: dict, b: dict) -> bool:
    """The first position is the main one: a G-F is mostly a guard."""
    return bool(a.get("POSITION") and b.get("POSITION")) and a["POSITION"][0] == b["POSITION"][0]


def choose(players: list[dict], number: int, enough: Enough) -> dict[tuple[int, int], tuple[str, ...]]:
    """List `number` in its order: the ids with the smaller one first, and the two stats that change. Pairs with the
    same kind of position come before others."""
    sides = combinations(sorted(regulars(players), key=lambda p: p["PLAYER_ID"]), 2)
    drawn = [(a, b, changing(a, b, enough)) for a, b in sides if similar(a, b)]
    found = [(a, b) for a, b, stats in drawn if unclear(a, b, (*ALWAYS, *stats))]
    shown = {(a["PLAYER_ID"], b["PLAYER_ID"]): stats for a, b, stats in drawn}
    pairs_of = Counter(p["PLAYER_ID"] for pair in found for p in pair)

    def order(pair):
        # Drawn by lot, always with the same result. The weight makes a pair as likely as if a player was drawn first
        # and then one of that player's pairs. Otherwise the best, who have few like them, would hardly come.
        ids = [p["PLAYER_ID"] for p in pair]
        chance = (lot(f"{number}:{ids[0]}-{ids[1]}") + 1) / 2**48
        return not same_kind(*pair), -math.log(chance) / sum(1 / pairs_of[i] for i in ids), ids
    ids = [(a["PLAYER_ID"], b["PLAYER_ID"]) for a, b in sorted(found, key=order)[:MOST]]
    return {pair: shown[pair] for pair in ids}
