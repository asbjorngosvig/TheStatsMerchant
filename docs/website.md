# Website

What each page does, the choices behind it, and how the pages are served. The code is in `frontend/`, and
[Development](development.md#running-the-site) tells how to start it.

## Pages

| Address | Contents |
|---|---|
| `/` | Search, my team, the five leaders in points, assists and rebounds per game, and the standings of both conferences |
| `/players`, `/teams` | Tables divided into categories. Players start with the highest points per game first. The address holds the category, sorting and filters, so a view can be shared. The back button goes to the category before, as with the tabs of leaders and diagrams. Players can be filtered by position, conference, team and age |
| `/players/{id}`, `/teams/{id}` | This season, the career and the trophies of a player, with a table of all seasons where each leads to its page. Percentile bars, for a player of every stat in the tables in the same categories, games, shot zones, play types, on/off, for players season highs, and for teams lineups, players and injuries |
| `/players/directory` | Current and former players by surname. Jump to a letter or filter by name. The initial HTML links to every player in the profile sitemap. |
| `/leaders/players`, `/leaders/teams` | The five best in twelve stats, and in every stat of a category. Searching for a stat shows the twenty best in it, with the same filters |
| `/leaders/players/per`, `/leaders/teams/defensive-rating/2024-25` | Leaders in one stat. Omit the season for the latest rankings. |
| `/compare/players?ids=1,2`, `/compare/teams?ids=1,2` | Up to four side by side, two of them with the stats between them, and with the best number in each row marked. The names stay at the top, and on phones the cards are small so that the numbers start on the first screen. Players with too few minutes also get bars. Two players have a link to a graphic of them |
| `/diagrams` | Make a diagram of players or teams: scatter plot, bars, radar, the trend of a stat through the season, careers side by side, or two players against each other. The address holds everything that is chosen |
| `/pick-a-player` | Two players without their names. Pick the better one, and see who they are and what others picked. `/blind-test`, its old address, leads there |
| `/glossary` | Every stat in plain words |
| `/privacy` | What is saved about visitors, why and for how long |
| `/standings`, `/schedule` | Both conferences or, with `view=expected`, the record of each team beside the one expected from its points, and a week of games with the top scorers of finished ones, the watchability of those in the next seven days, and a button for more |
| `/games/{id}` | One game. Every place that shows a game leads here |

The tables, leaders, comparison, diagrams and the pages of players and teams have a choice of season: this one, the
last ten games, or an earlier one. The address holds it as `season=2015-16` or `season=last-10`, and links between
these pages keep it. Stats that don't exist for the choice are left out, and so are the filters for conference and
age in earlier seasons.

### Player and team pages

The page of a player has the choice of season as buttons above the categories of stats, with a menu of the earlier
seasons in which that player played. The category is in the address as `view=scoring`, as in the tables, and stays
when the season changes. The games and minutes are on top of the numbers of the season. On a phone the size, age,
school and draft come after the numbers.

Player and team pages show the last five results, and the next game of the team with the day, time and channel, but
not when an earlier season is chosen. Both have a bar that scrolls to the parts of the page: stats, games, shots,
seasons and game log for a player, and stats, schedule, injuries, roster and game log for a team. A part that is not
there has no button. The schedule has two weeks and a button for more.

This season is also shown at a glance, with every game of the regular season in order:

- **A team** has a bar for each game: up and green for a win, down and red for a loss, and full from 30 points, with a
  line for the games that are left.
- **A player** has a square for each game with the Game Score, stronger from 5, 12, 20 and 30. An empty square is a game
  that the player missed. Those before the first one played are left out, and so are all of them for a player who has
  had several teams, because the day of the trade is not in the data.

Each game opens with a press, and the arrow keys go through them. On a phone the first press on a bar only shows
which game it is.

Season highs are the most points, rebounds, assists, steals and blocks and the best TS% in a game of this season,
where TS% needs at least 10 shots, and each leads to that game. Of equal games it is the latest. They are not shown
for the last ten games, for seasons without a game log, or for a player with a single game.

### Games

The page of a game compares the leaders of both teams in points, assists, rebounds and stocks, and has the last five
games between them.

The bar at the top of the site has a box for every game of a day, with the score or the start and the records. The
arrows go a day back or forward, and the day opens a calendar.

All days and times are in the visitor's own time zone, also in the game logs, and times are shown with AM and PM.
The API has American days, so the website asks for a day more at both ends and sorts the games into days itself. The
best games on the front page are from the latest of these days.

### Lists, explanations and colours

Every list with stats of players, games, lineups, plays or shots can be sorted by pressing the name of a stat: in
tables, box scores, and on player and team pages.

Elsewhere, pressing the name of a stat opens a small box with its full name, what it means and a link to the
glossary. On the pages of players and teams, in the comparison and in the preview of a game it also has the number,
its rank, the average, and everyone in the league as a dot, the best to the right. The average of players is that of
those who are ranked. A career has no rank or average, and a single game only the explanation. In Pick a player the
numbers come after the choice.

In tables a press on a name sorts, so there the box opens when the name is held, or with Shift and Enter, and in the
tables of all players and teams also when a number is pressed. For the Tab key each group of names is one stop, and
the arrows go through them.

The colours of individual stats follow their percentiles. Differences without a percentile, such as plus/minus, the
net rating in the standings and a team with and without a player, are green above zero and red below it, like wins
and losses. Stats that are neither good nor bad, such as pace and minutes, have no colour.

### While a page loads

While a profile loads, the footer stays below the first screen. The home page leaves room for the best games until
they arrive, then fits the list to the number of performances available.

## My team

A visitor can choose one team, with the star on the page of the team or with "Choose my team" on the front page,
which can be dismissed for good. The front page then has the record and the place of the team, and its most
important game: the one being played with the score, or else the next one. A result stays until twelve hours after
the start of the game, and the last one is there when no games are left. Postponed games are skipped until they have
a new day. The game of the team comes first in its day in the bar at the top, and its row is marked in the
standings.

The choice is kept in the visitor's own browser, as `my-team` and `my-team-dismissed`, without an account, and not
part of any request for data: the page loads the games of all teams and finds those of the chosen one. A logo that
is not in the browser yet is asked for, though, which can hint at it. Other open tabs follow at once. If the browser
stores nothing, it is kept until the page is closed.

## Pick a player

Two players are shown without their names, and the visitor picks the better one.

The pairs are players with at least 24 minutes per game, whose [ratings](statistics.md#custom-ratings) are 2 to 6
points apart, where neither is ahead in everything that is shown. Those with the same main position come first. `pairs.py`
makes a list of up to 200, and everyone gets the same ones in the same order, so that the first pairs quickly have
answers from others. A new list begins every second Monday. The list is not saved, because it follows from the date
and the stats: after new data most pairs are still there, in about the same order.

PTS, REB, AST and STOCKS are always shown. The last two stats change from pair to pair: one about shooting (TS%, eFG%,
3P% or FT%) and one about impact or role (BPM, PER, WS/48, USG% or TOV). They follow from the pair itself, so everyone
sees the same two, also in a later list. 3P% and FT% are only used when both players have made enough to be ranked in
them, and a stat that one of them does not have is replaced by another. Fewer turnovers are better, and USG% does not count when deciding who is ahead. If the API does not
say which two to show, the website shows TS% and BPM.

The website takes the first pair that the visitor has not seen, and nobody is in two pairs in a row if that can be
avoided. When all are played, they come again from the beginning. The names are in the answer from the API, but not
in the page before the choice. What others picked is only asked for after it.

The pick count and last 1,000 pairs are kept in the visitor's browser as `pick-a-player`. A pair that is there is
not counted again, also after a reload. If the browser stores nothing, it is kept until the page is closed.

The server only saves totals: the season, the pair, the two changing stats, and how many picked each player
(`answers.py`). New data can change the two stats of a pair, so the answers are counted apart for each two that were
shown. To make it hard
to vote many times, an address counts once for each pair and for at most 150 pairs, until the memory of that is
cleared, which is an hour after the first answer in it. It is never written to disk. An address that belongs to
nobody, such as one from Docker's own network, can answer the same pair again, but all of those together only 600
times in an hour. Other websites can't send answers from the browsers of their visitors. If the answer can't be
saved, the game goes on without the numbers.

## Privacy

`/privacy` tells visitors what is saved. Whoever changes that must change the page too. A test fails when another
file uses the storage of the browser, sends requests or has an address of another site.

The [server](deployment.md#logs-and-privacy) keeps no list of visits.

## Diagrams

Each type starts with an example of the best players or teams, until some are chosen. A click on a dot, a bar or a
game keeps it open with links, and the address can be shared with a button.

The stats of a diagram are chosen in a box that opens a list of them in their categories. Typing searches the short
names, the whole names and the explanations, so "ts", "true shooting", "3pt" and "ppg" all work. `StatSearch.tsx` is the
box, and `statsearch.ts` decides what fits best.

| Type | Shows |
|---|---|
| Scatter plot | Two stats for the whole league with the averages. Teams are their logos, and up to ten players or teams are pointed out |
| Head to head | Two players facing each other in eight stats: all-round, scoring, defense or impact. The one who is ahead has the colour and a box around the number. Only players |
| Bars | One stat, for the 5 to 30 highest or lowest, with the chosen ones pointed out. Those further down come after them with their place. Or only the chosen ones, up to 20 |
| Radar | Up to three in 3 to 10 stats. In each stat the edge is the best of those who are ranked, the ring halfway their average and the center the worst, so the distance between two players follows their numbers. Those with too few minutes are placed by their numbers too, but never past the edge |
| Trend | One stat in every game, for up to three, with the average of the last 5, 10 or 20 games. Percentages are made shots through attempts in all of those games. Only for this season |
| Careers | One stat in every season of up to four players, with the first season of all of them beside each other. Box score stats per game or added up through the career. Only players |

The careers start with James, Durant, Curry and Dončić. The first season is the first one with a game, so someone
who was injured in all of the first year begins the year after. A season that is missed later is a gap in the line,
and still counts in the number of the season. A traded player has one number for the whole season. The dashed end is
the season that is not over yet. Our seasons begin with 2003-04, so players who came to the league before that, or
whose first year is not known, get no line, and the page says so.

The bars of two players start at zero, and the longer one of a stat is always as long as there is room. A number
below zero has no bar. Nobody is ahead when the shown numbers are equal, when one is missing, or when only one of
the two has enough minutes or shots to be ranked. The same goes for the best number on the comparison page. All of
the stats are calculated, so every season and the last ten games have them.

Where a low number is good, the scatter plot turns the axis around, and the radar has it further out and says so. The scatter plot and the lists of the highest and lowest leave out players with too few minutes
to be ranked, but the scatter plot can show everyone.

"Download image" gives a PNG that is 1600 pixels wide, in the light or dark colours of the page, with the title or
the names of the two players, the season and the site's logo and name. It is made in the browser. `Diagrams.tsx`
draws both the page and the image, and `picture.tsx` makes the PNG.

## Logos of teams

The logos are the project's own drawings, never the real team logos or copies of them.

Teams have a logo in front of their abbreviation, except beside the names of players in lists, where there are only
the letters. The 30 custom badges use team colors and symbols from the team or city. Each is a square, path-only SVG
in `frontend/public/logos/<abbreviation>.svg`. Each has a white edge, so that it can be seen on dark backgrounds
too. Teams that no longer exist, in earlier seasons, only have their letters. `TeamMark` shows the logo and the
letters, and `TeamLogo` only the logo.

`logoUrl` in `frontend/src/lib/teams.ts` sets the badge version for the website and charts. Bump it when replacing
artwork because browsers cache the SVG files for a day.

## Photos of players

Most player pages have a photo. They come from Wikimedia Commons and are public domain, CC0, CC BY or CC BY-SA,
never from NBA.com or photo agencies. The page shows the photographer and the license, with links to both, and says
that the photo is cropped. Players without a photo get a panel with their number.

**One exception:** Cooper Flagg's Montverde portrait is the only photo that is not from Wikimedia Commons. It links
to the original Instagram post. The photographer and reuse rights are unverified.

The pictures are `frontend/public/photos/<player id>.webp`, 400 x 440 pixels and at most 60 KB, with the face a
little left of the middle in the upper part. `frontend/src/lib/photos.json` has the credit (`by`), `license`,
`license_url` and source `page` of each one.

- **Replace** a photo: put the new picture in place of the old one and change its entry in `photos.json`. Only use the licenses above.
- **Remove** a photo: delete the picture and its entry.

The tests check the files against their entries, the exact Flagg crop and disclosure, and the photographer, Commons
page and license for every other photo. The photos keep their own licenses, so anyone who uses them elsewhere must
follow those. For CC BY-SA photos, the cropped version has the same license as the original.

## How pages are served

`npm run build` puts the finished site in `frontend/dist`. No data is copied into it. `deploy/Caddyfile` routes `/api`
to the API, serves the main pages from `_pages`, and returns 404 for unknown paths. Custom views use `index.html`.

### Players, teams and games

For direct player and team links, FastAPI uses the same built `index.html` to send a first table before React loads
the interactive profile. If the interactive page fails to load, the first table stays with a button to try again.

- `backend/nbastats/profile_html.py` formats regular-season stats, including earlier seasons for players. Profiles
  include Person or SportsTeam data. A retired player's page says which seasons it covers, because those before the
  first stored one are missing.
- `backend/nbastats/game_html.py` does the same for games: the score, the quarters, the box score and the latest games
  between the teams.

Missing profiles and games return 404. The player page loads the chart library separately when it has games.

### Leaderboards

`backend/nbastats/leaderboards.py` uses the same `frontend/src/lib/leaderboards.json` catalog as the site. The API
caches rankings until the database changes. The initial HTML includes the results, breadcrumbs and matching JSON-LD.
Exact ties share a rank; the table stops after 50 rows. Player leaderboards of earlier seasons link to that season of
each player, and to the page with all seasons.

### Search engines

`frontend/src/lib/searchPages.ts` lists the public destinations. `frontend/searchBuild.tsx` builds their HTML,
`/robots.txt` and `/sitemap.xml` without a database. The glossary definitions are readable without JavaScript.

| Sitemap | Contents |
|---|---|
| `/sitemap.xml` | The public destinations |
| `/profiles.xml` | The player directory, this season's profiles with games and scoring data, and players without games this season who have at least two earlier regular seasons and 82 games in them. Cached until the database changes |
| `/leaderboards.xml` | Regular seasons with at least five qualified players or three teams for that stat |

These pages can be opened and shared, but are kept out of search results with `noindex`:

- Custom views of the core routes, with `X-Robots-Tag: noindex`.
- Single seasons and custom views of a profile, which also stay outside the sitemap.
- Players without games this season who are not in `/profiles.xml`, with `X-Robots-Tag: noindex`.
- Games with an undecided team. Other games have their own canonical address, but are not in a sitemap.

For a new destination, update the route list, React router and browser tests, then run `python check.py containers`
from `backend/` to test the public addresses. Verify the domain in Google Search Console and submit
`https://thestatsmerchant.com/sitemap.xml`, `https://thestatsmerchant.com/profiles.xml` and
`https://thestatsmerchant.com/leaderboards.xml` after deployment. No visitor tracking is required.
