# Statistics

How the project calculates its own numbers: season stats and careers, ranks, an estimate of three-point shooting,
and the custom ratings. [Data](data.md) describes what is downloaded.

## Calculated season stats

`calc_team` has one row per team and `calc_player` one row per player, per season and season type. Only finished games
count. Traded players have a single row: `TEAMS` lists their teams, and everything that depends on the team is
calculated per team and then combined. `calc_team_last_10` and `calc_player_last_10` are the same for the last ten
games, and only exist for seasons with game logs.

| Columns | Meaning and unit |
|---|---|
| `PTS`, `MIN` and other plain names | Season totals. A team's `MIN` counts all five players |
| `STOCKS` | Steals plus blocks, only for players |
| `*_PG`, `*_PER36`, `*_PER100` | Per game, per 36 minutes, per 100 team possessions |
| `OPP_*` | The opponents' stats against this team |
| `W_PCT`, `FG_PCT`, `FG3_PCT`, `FT_PCT`, `EFG_PCT`, `TS_PCT` | Fractions, 0.5 is 50% |
| `FG3A_RATE`, `FTA_RATE`, `FTM_RATE` | Per field goal attempt. `FTM_RATE` is the free throw factor of the four factors |
| `USG_PCT`, `AST_PCT`, `TOV_PCT`, `OREB_PCT`, `DREB_PCT`, `REB_PCT`, `STL_PCT`, `BLK_PCT` | **0-100**, unlike the downloaded tables |
| `POSS`, `PACE` | Estimated possessions, and possessions per 48 minutes |
| `ORTG`, `DRTG`, `NETRTG` | Points per 100 possessions. `ADJ_*` is corrected for the opponents |
| `MOV`, `SOS`, `SRS` | Points per game. SRS = MOV + SOS |
| `EXPECTED_W`, `EXPECTED_L` | From points scored and allowed, exponent 14 |
| `PER`, `OWS`, `DWS`, `WS`, `WS_PER48` | League average PER is 15. Win Shares are in wins |
| `OBPM`, `DBPM`, `BPM`, `VORP` | BPM is points per 100 possessions above average |
| `BPM_POSITION`, `BPM_ROLE` | Estimates used by BPM: 1 is point guard or creator, 5 is center or receiver |

`PTS_CREATED` is in the group `track_passing` instead, and only for players: their points per game plus
`AST_POINTS_CREATED`, the points that NBA.com counts from their assists. It is worked out when it is shown, and only
exists for seasons with tracking data.

A stat that cannot be calculated, such as FT% without attempts, is empty (`NULL`).

## Differences from other sites

The formulas are those published by Basketball Reference; each file in `calc/` links to its source. Results differ
slightly from that site:

- BPM is calculated over the season. Basketball Reference adds up single games, which its
  author says can differ by 0.5 or more, mostly for players who missed many games.
- NBA.com only lists players as guard, forward or center. BPM starts from those, which matters
  little after a few hundred minutes.
- Basketball Reference does not publish how it adjusts team ratings for opponents. `ADJ_*`
  applies the SRS method to points per 100 possessions.
- Minutes in the game logs are whole minutes, so a season total can be off by a few.

NBA.com counts possessions, and stats while a player is on the court, from play-by-play, and includes team rebounds
in rebound percentages. The calculated versions are box score estimates.

## Careers

`player_history` has one row per player for each earlier regular season: games, minutes, possessions, box score totals
and BPM. It has everyone who played, so that a player who returns to the league has a career at once. The seasons are
also in `calc_team` and `calc_player`, where `FORM` is what the [rating](#custom-ratings) of a team needs from its last
ten games. `all_players` has the name, position, size and draft of everyone who ever played.

Careers are regular season only and are added up when they are shown: percentages come from the total number of
shots, and BPM is the average weighted by possessions. If one of a player's seasons is missing, no career is shown.
Career minutes can differ from NBA.com's by a few, because the game logs have whole minutes.

## Ranks and percentiles

A rank of 1 is best, so for stats such as `DRTG` and `TOV` the lowest number ranks first. The percentile is the
share of others that are worse.

Players are ranked when they average at least 10 minutes per team game. Some stats need more:

- `FG_PCT`, `EFG_PCT`, `TS_PCT`, `FG3_PCT` and `FT_PCT` also need a pace for the NBA's minimum number of made shots: 300
  field goals, 82 threes or 125 free throws in 82 games.
- `REAL_3P_PCT` needs a pace of 230 attempts instead, which is about 82 threes at the league average, so that nobody
  drops out by missing.
- Percentages for one kind of shot, such as `DRIVE_FG_PCT`, need one attempt per team game.

With `last_10` the same minimums count for ten games: 100 minutes, and for example 37 field goals.
`/api/players/{id}` gives players with too few minutes `would_be` instead: the percentile they would have next to
the ranked players.

## Season awards

MVP, Defensive Player of the Year, Most Improved Player, All-NBA and All-Defense need 65 games of at least 20
minutes, where two games of 15 to 20 minutes also count. Rookie and Sixth Man of the Year don't have the rule.

`award_eligible_only` in the [API](api.md) leaves out players who can't reach that anymore, or won't if they keep
missing games as often as so far. It always looks at the whole season, also with `last_10`, and needs the game log, so
it does not work for earlier seasons. It uses the whole minutes of the game log. It does not know the exception for
injuries that end a season after 62 games.

## Real 3P%

`REAL_3P_PCT`, shown as Real 3P%, is how well a player probably shoots threes. A few hundred shots say little, so it
adds half of the player's shots from earlier regular seasons, and 300 shots at the league average of this and last
season:

```
(makes + earlier makes / 2 + 300 x league average) / (attempts + earlier attempts / 2 + 300)
```

In 3,539 pairs of seasons since 2003-04 with at least 100 attempts in both, it missed the next season's 3P% by 2.9
points on average, against 3.7 for the season's own 3P% and 3.3 for the league average. The method is this project's
own, and its numbers were chosen on the same seasons.

It is empty without a three this season, and until at least 100 shots count. Shots from before the first stored
season, 2003-04, are missing. Like the ratings, it is calculated when the API reads the data, so it is not in the
database, and it is not a part of any rating.

## Custom ratings

**The website no longer shows these ratings.** The API still calculates and returns them, and uses them to order
search results, to choose the pairs in [Pick a player](website.md#pick-a-player), and to judge how worth watching a
coming game is.

Players get three ratings and teams one, from 0 to 100, where 50 is average: `OFFENSE_RATING`, `DEFENSE_RATING` and
`RATING`, which for players is 75% offense and 25% defense. For each part, the distance from the average is measured
in standard deviations, and these are added with a weight:

| Offense | Weight | Defense | Weight | Teams | Weight |
|---|---|---|---|---|---|
| Points plus 1.15 per assist, per game | 30% | DBPM\* | 35% | Net rating adjusted for opponents | 50% |
| Points per game beyond what a poor shooter, six points of true shooting below average, makes of the same shots | 15% | Points opponents lose on shots with the player closest\* | 25% | Share of games won | 35% |
| OBPM\* | 20% | Defensive Win Shares | 20% | Margin in the last ten games, adjusted for opponents | 15% |
| Offensive Win Shares | 15% | Points the team allows without minus with the player\* | 20% | | |
| Points the team scores with minus without the player\* | 20% | | | | |

\* pulled towards average for players with few minutes.

As a last step, every finished rating above 50 is stretched towards 100, so that the very best get above 90: 80
becomes 85.8, for example. This keeps the order. `RATING` is combined first and stretched afterwards, so it can
differ a little from 75% and 25% of the other two as they are shown.

The method and weights are this project's own judgement. The API calculates the ratings when it reads the data, so
they are not in the database. In the first 15 games of a season they stay closer to 50. Only players who play enough
to be ranked get them.
