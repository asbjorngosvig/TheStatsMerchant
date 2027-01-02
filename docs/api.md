# API

The website gets all its numbers from a FastAPI application, `backend/nbastats/api.py`. This page lists its
addresses and the choices they share. [Statistics](statistics.md) explains the numbers.

## Starting it

After the [setup](development.md#setup), start the API on http://localhost:8000 from `backend/`:

```powershell
.venv\Scripts\python -m uvicorn nbastats.api:app --reload
```

It needs a [database](data.md#downloading-the-current-season), and only reads from it. The answers in
[Pick a player](website.md#pick-a-player) are saved in a file of their own, `answers.sqlite` beside the database, or
where `ANSWERS_DB` says. Tables stay in memory until a job saves something, so edits made by hand only show after a
restart.

http://localhost:8000/api/docs shows every option and lets you try it out. It is turned off online with
`API_DOCS=off`, because it gets files from other sites.

## Addresses

| Address | Contents |
|---|---|
| `/api/status` | Seasons in the database, number of games, last update. `complete` seasons have everything, others only the calculated stats. `last_10` says whether the last ten games can be chosen |
| `/api/groups` | The groups of stats and the stats in each |
| `/api/schedule` | Upcoming and played games, by date, team or status, with the top scorers of finished games and, for the next seven days, how worth watching a game is expected to be (`watch.py`) |
| `/api/games/{id}` | One game: points per quarter, records, team stats and everyone who played, or before it the chance of winning |
| `/api/best-games` | The best performances by Game Score in each game of the latest days, with its start, so that the website can pick the visitor's own latest day |
| `/api/live` | The scores of games being played, each with the time it is from, and final scores until the database has them |
| `/api/standings` | Both conferences |
| `/api/search?q=jokic` | Teams and players by name, accents optional, the highest rated first |
| `/api/player-directory` | Players in the profile sitemap by surname, with first and last regular seasons on file |
| `/api/leaderboards/{kind}/{metric}` | Up to 50 qualified players or teams, with the definition, qualification rules and available seasons. Append `/2024-25` for an earlier season. |
| `/api/teams`, `/api/players` | Everyone with their stats. Can be sorted and filtered, for tables and leaderboards, with `percentiles=true` for the percentile of every stat, `award_eligible_only=true` for players on pace for season awards, and `conference`, `min_age` and `max_age` for this season |
| `/api/pairs` | The pairs of Pick a player in their order, the two stats that change for each pair (`stats`), and the players with their stats |
| `POST /api/pairs/answers` | Counts an answer, `{"pair": [1, 2], "choice": 1, "stats": ["TS_PCT", "BPM"]}` with the two changing stats that were shown, and tells how many picked each of the two. Without `choice` it only tells. The only address that saves anything |
| `/api/compare/players?ids=1,2` | Two to ten players, or `teams`, side by side |
| `/api/spread/teams?stat=DRTG` | One stat of all teams, or of the `players` who are ranked, the best first, with the average. `group` for stats of another group |
| `/api/careers?ids=2544,1629029&columns=PTS_PG,GP` | Every season of up to ten players, the first one first. `began` is when the career began, and without `complete` seasons since then are missing |
| `/api/teams/{id}`, `/api/players/{id}` | Details and calculated stats, and for players the career until this season and `seasons`, those with stats. A player who did not play in the season has empty `stats` |
| `/api/players/{id}/stats/{group}` | Another group, such as `shot_zones` or `track_drives`. Also for teams |
| `/api/players/{id}/games`, `/play-types`, `/on-off` | Game log, for players with the Game Score of each game, play types and on/off, the last two with the place in the league. Also for teams |
| `/api/players/{id}/seasons` | One row for every season of a player, the latest first, with the teams and the main stats. The same whichever season is chosen |
| `/api/players/{id}/shot-defense` | How opponents shoot against a player |
| `/api/teams/{id}/injuries` | Injured players, their status and injury, and when the list is from |
| `/api/teams/{id}/lineups` | Five-man lineups, each from guard to center |

## Seasons and dates

Every address except `/api/status`, `/api/pairs`, `/api/schedule`, `/api/best-games`, `/api/live` and
`/api/games/{id}` takes `season` and `season_type`, by default the latest regular season. The schedule covers the
whole season, starting from today unless you ask for other dates. Stats have the same names and units as in the
database.

## The last ten games

The same addresses take `last_10=true`, for the last ten games: those of each team, and for a player the last ten
that this player played, also when others played in between or the player has changed teams. The team's numbers that
a player's stats need are from the same games. How strong the opponents are, and what an average player does, still
come from the whole season.

`last_10` works for seasons with game logs. What exists depends on the choice:

| | This season | Last ten games | Earlier seasons |
|---|---|---|---|
| Calculated stats, ranks, percentiles | Yes | Yes | Yes |
| Ratings of teams | Yes | No | Yes |
| Ratings of players | Yes | No | No, on/off and shot defense are missing |
| Real 3P% | Yes | No | Yes, from what was known then |
| Game log | Yes | Those ten | No |
| Shot zones, tracking, play types, on/off, lineups and other stats from NBA.com | Yes | No | No |
| Standings | Yes | No | No |

"Ratings" are the [custom ratings](statistics.md#custom-ratings), which the API still returns but the website does
not show.

## Ranks and awards

Ranks, percentiles and `would_be` are explained in [Ranks and percentiles](statistics.md#ranks-and-percentiles), and
`award_eligible_only` in [Season awards](statistics.md#season-awards).
