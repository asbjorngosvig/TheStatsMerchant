"""First response for a game, built from the same answer as the API. The website replaces it."""
from datetime import date
from html import escape

from . import profile_html

COLUMNS = ("MIN", "PTS", "REB", "AST", "STL", "BLK")


def day(text: str) -> str:
    d = date.fromisoformat(text)
    return f"{d:%B} {d.day}, {d.year}"


def is_known(game: dict) -> bool:
    """Games between teams that are not decided yet can't be told apart."""
    return bool(game["home"]["name"] and game["away"]["name"])


def heading(game: dict) -> str:
    return f"{game['away']['name'] or 'TBD'} {'vs.' if game['neutral'] else 'at'} {game['home']['name'] or 'TBD'}"


def table(caption: str, head: list[str], rows: list[list[str]]) -> str:
    """The first cell of a row is its name. The cells are HTML."""
    columns = "".join(f'<th scope="col" class="p-2">{h}</th>' for h in head)
    body = "".join(f'<tr><th scope="row" class="p-2 text-left">{first}</th>'
                   + "".join(f'<td class="p-2">{cell}</td>' for cell in rest) + "</tr>" for first, *rest in rows)
    return (f'<div class="overflow-x-auto"><table class="tabular-nums"><caption>{caption}</caption>'
            f"<thead><tr>{columns}</tr></thead><tbody>{body}</tbody></table></div>")


def number(value) -> str:
    return "–" if value is None else f"{value:.0f}"


def result(game: dict) -> str:
    """Scores are only known when a game is over. Those of games being played come from elsewhere."""
    away, home = game["away"], game["home"]
    if game["status"] == "final" and None not in (away["score"], home["score"]):
        return f"Final score: {away['name']} {away['score']:.0f}, {home['name']} {home['score']:.0f}."
    return "This game is postponed." if game["status"] == "postponed" else ""


def document(game: dict) -> str:
    sides = (game["away"], game["home"])
    url = f"{profile_html.ORIGIN}/games/{game['id']}"
    # The same words as in searchPages.ts.
    name = f"{heading(game)}, {day(game['date'])}"
    title = escape(f"{name} · TheStatsMerchant")
    description = escape(f"{name}: score, box score, team stats and recent games between the teams.")
    head = f'<title>{title}</title><meta name="description" content="{description}">'
    if is_known(game):
        head += (f'<link rel="canonical" href="{url}"><meta property="og:title" content="{title}">'
                 f'<meta property="og:description" content="{description}"><meta property="og:type" content="website">'
                 f'<meta property="og:url" content="{url}">')

    place = ", ".join(filter(None, (game["arena"], game["city"])))
    about = " · ".join(filter(None, (day(game["date"]), game["type"], game["label"], place)))
    parts = [f"<h1>{escape(heading(game))}</h1><p>{escape(about)}</p>"]
    if text := result(game):
        parts.append(f"<p>{escape(text)}</p>")
    records = [f"{s['name']} {s['wins']}-{s['losses']}" for s in sides
               if s["name"] and None not in (s["wins"], s["losses"])]
    if records:
        parts.append(f"<p>Records: {escape(', '.join(records))}</p>")
    if count := max(len(s["periods"]) for s in sides):
        names = [str(i + 1) if i < 4 else "OT" if i == 4 else f"{i - 3}OT" for i in range(count)]
        parts.append(table("Points per quarter", ["Team", *names, "Total"], [
            [escape(s["name"] or ""), *map(number, s["periods"]), *["–"] * (count - len(s["periods"])),
             number(s["score"])] for s in sides]))
    for s in sides:
        if s["players"]:
            rows = [[f'<a href="/players/{p["id"]}">{escape(p["name"] or "")}</a>',
                     *(number(p["stats"][c]) for c in COLUMNS)]
                    for p in s["players"]]
            parts.append(table(f"Box score of {escape(s['name'] or '')}", ["Player", *COLUMNS], rows))
    if game["meetings"]:
        parts.append("<h2>Recent games between the teams</h2><ul>" + "".join(
            f'<li><a href="/games/{escape(m["id"])}">{escape(heading(m))}, {day(m["date"])}</a>: '
            f"{number(m['away']['score'])}–{number(m['home']['score'])}</li>" for m in game["meetings"]) + "</ul>")
    teams = "".join(f'<a href="/teams/{s["id"]}">{escape(s["name"])}</a>' for s in sides if s["id"] and s["name"])
    parts.append(f'<nav class="flex flex-wrap gap-4">{teams}<a href="/schedule">NBA schedule and scores</a></nav>')
    return profile_html.SHELL.read_text(encoding="utf-8").replace("<title>TheStatsMerchant</title>", head).replace(
        '<div id="root"></div>',
        f'<div id="root"><main class="wrap py-5"><div id="profile-summary">{"".join(parts)}</div></main></div>')
