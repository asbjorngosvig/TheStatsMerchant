# Data

Where the numbers come from, how they are downloaded and how they are stored. For what is calculated from them, see
[Statistics](statistics.md).

The commands are run from `backend/` in Windows PowerShell, after the [setup](development.md#setup).

## What is downloaded

Everything comes from NBA.com, through the Python package nba_api.

| Area | Teams | Players |
|---|---|---|
| Standings and game logs | Yes | Game logs |
| Schedule: dates, times, arenas, national TV, results | Yes | |
| Points per quarter and overtime | Yes | One request for each day with games |
| Base, advanced, misc, scoring, defense | Yes | Yes |
| Four factors and opponent stats | Yes | - |
| Usage | - | Yes |
| Clutch, shot zones, hustle | Yes | Yes |
| Tracking (drives, passing, touches, speed and more) | Yes | Yes |
| Play types, offense and defense | Yes | Yes, where NBA.com publishes them |
| Shot defense, on/off | - | Yes |
| Five-man lineups | Yes | - |

EPM, LEBRON and DARKO belong to their creators and are not included. RAPM needs play-by-play data, which is not
downloaded yet.

## Downloading the current season

The first run makes about 200 requests with a pause before each one, so expect it to take several minutes:

```powershell
.venv\Scripts\python -m nbastats.update
```

The database is created at `data/nba.sqlite`. Only datasets that are out of date are refreshed, so the job is safe
to run often and continues where it stopped.

| Option | Effect |
|---|---|
| `--force` | Refresh everything, to pick up stat corrections |
| `--allow-fewer` | Save answers with far fewer rows than before, when the smaller number is right |
| `--season 2025-26` | Use another season |
| `--season-type Playoffs` | Use another part of the season (`Regular Season`, `PlayIn`, `Playoffs`) |
| `--only shot_zones` | Only datasets whose name contains this text |
| `--db path\to\file.sqlite` | Use another database file |

The job also gets injuries and starters, and ends with the calculated stats.

### Injuries

The job reads the NBA's public injury report, a PDF that comes every 15 minutes. It has the teams that play today or
tomorrow, so each team keeps its last list until there is a newer one. A team in a game that is not on the report
itself has nobody injured. The first run also reads the last report of each of the seven days before. If a report
can't be read, the old lists stay and say from which day they are. `--only injuries` gets nothing else.

### Starters and positions

The job gets the starters of every finished game and their positions, one file for each day (`--only starters`). The
first run gets this season and the one before, and `--force` asks again for games without starters.

The site shows the position a player starts at the most, and a second one with at least 30% of the starts, from the
last season or two with at least 5 starts. Only starts that agree with NBA.com's list of players count, because a
third guard is called a small forward in a lineup. The others have the position from that list, which is only guard,
forward or center.

### Calculated stats

The job then calculates season stats from the game logs, which takes a few seconds. If that fails, the download is
kept, the previous calculated stats stay, and the next run tries again. To calculate without downloading:

```powershell
.venv\Scripts\python -m nbastats.calculate
```

It uses the latest season in the database and every part of it, unless you pass `--season`, `--season-type` or
`--db`.

## Earlier seasons and careers

The website can show earlier seasons, and the career on the page of a player. Both need the earlier seasons.
Download them once, after the first download of the current season:

```powershell
.venv\Scripts\python -m nbastats.history
```

It goes back to the season where the longest career in the league began. That is 23 seasons, 47 requests and about
four minutes. Each season is calculated in memory from its game logs, and only the season stats of teams and players
are stored, not the games. The whole database is then about 30 MB.

It can be stopped and started again, skips seasons that are done, and refuses a season where games or players are
missing. `--season 2012-13` repeats one season, `--allow-fewer` accepts a season with fewer games than expected, and
`--db` works as above.

After that the download job keeps the seasons complete by itself: it gets a season that is over when a new one
begins, and older seasons if someone returns who began before all others. Without the earlier seasons, only rookies
have a career.

A database from before the stats of earlier seasons were kept only has careers. Run the command again, or let the
download job do it: it gets every season again once.

### Honors

Championships, MVPs and other honors are downloaded one player at a time, which takes about 15 minutes for the
league, and about an hour with `--everyone`, which also gets those who only played in earlier seasons:

```powershell
.venv\Scripts\python -m nbastats.trophies --everyone
```

It continues where it stopped. After that the download job asks again for 40 players every time, so new honors
appear within about six weeks.

## Checking the data

Check that the downloaded data itself is complete and consistent:

```powershell
.venv\Scripts\python -m nbastats.validate
```

It compares game logs, schedule, standings, player totals, calculated stats and careers with each other, and looks
for missing, failed, incomplete or outdated datasets. It exits with code 1 if the data has errors.

## Replacing the database

To put another database in place, such as a backup, first stop the API and all jobs. Then delete `nba.sqlite-wal`
and `nba.sqlite-shm` if they exist, or SQLite may mix them with the new file.

## Scores of games being played

The scores of games being played are not saved. While a game is on and somebody has the website open, the API asks
for NBA.com's scoreboard, at most once a minute for everybody together, and less often after failures. NBA.com only
makes a new one about every ten minutes, so the website shows the time of the score. Without an answer it says "In
progress".

Games are asked for until 16 hours after the start. The API keeps a final score in memory after that, until the
database has the result. When the API restarts it asks again, but not for games that are older, which say "Result to
come" until the next update.

These scores are missing on the public website, because [NBA.com does not answer the server](deployment.md).

## Notes on the tables

- Every stats table has `SEASON` and `SEASON_TYPE` columns. `dataset_status` shows when
  each dataset was last refreshed, and any error.
- Most tables are per game. `*_totals` and `*_per100_possessions` are what they say; shot
  zones, lineups and basic clutch stats are totals.
- `MIN` is a season total in these otherwise per-game or rate tables: `team_advanced`,
  `team_four_factors`, `team_clutch_advanced`, `player_usage` and `player_on_off`. It is
  per game in `player_advanced` and `player_clutch_advanced`.
- `MIN` counts the minutes of all five players together (about 240 per game) in
  `team_games` and the `team_track_*` tables.
- If a response has less than half the previous rows, it is rejected and the previous data
  is kept. If the smaller number is right, `--allow-fewer` saves it. Empty responses are rejected
  too, except for player defensive play types that never had any rows, because NBA.com does not
  publish all of them.
- NBA.com's season totals can disagree with its own game logs. Game logs agree with the
  standings, so `calc_team` and `calc_player` are calculated from those.
- NBA.com's `*_RANK` columns are dropped, because ranks can be calculated. `standings`
  keeps its own rank columns.
- Points per quarter are only saved when they add up to the final score. Other games are asked for again on the next run, and
  `validate` warns about them. Preseason games and the NBA Cup final have quarters, but no player or team stats.
- The schedule is downloaded again on every run, because games are moved. A game is `live` in the
  database if it was being played during the last run.
