# TheStatsMerchant

[![CI](https://github.com/asbjorngosvig/TheStatsMerchant/actions/workflows/ci.yml/badge.svg)](https://github.com/asbjorngosvig/TheStatsMerchant/actions/workflows/ci.yml)

A free, non-commercial website for NBA team and player stats, from box scores to advanced metrics.

**Visit it at [thestatsmerchant.com](https://thestatsmerchant.com).**

> Unofficial project, not affiliated with or endorsed by the NBA. Statistics come from
> [NBA.com](https://www.nba.com/stats).

## What you can do there

- **Look up** any team or player: this season, the last ten games, or regular seasons back to 2003-04.
- **Sort and filter** the whole league, or see the leaders in 30 player stats and 20 team stats.
- **Compare** up to four players or teams side by side.
- **Make diagrams**, such as scatter plots, trends and careers, and download them as images.
- **Follow the season** with the schedule, standings and box scores, and the chances of winning before each game.
- **Play Pick a player:** choose the better of two players without seeing their names, and see what others picked.

If a stat is new to you, press its name to see what it means, or look in the
[glossary](https://thestatsmerchant.com/glossary). There are no ads and no accounts.

## How it works

```mermaid
flowchart LR
    NBA[NBA.com] -->|download job| DB[(SQLite)]
    DB --> Calc[Calculated stats]
    Calc --> DB
    DB --> API[FastAPI]
    API --> Site[React website]
```

1. A **download job** in Python gets game logs, schedules and season stats from NBA.com, and saves them in one SQLite
   file.
2. The **calculations** turn the game logs into season averages and advanced stats, which are saved in the same file.
3. The **API** reads that file and answers the website.
4. The **website** shows the numbers as tables, charts and pages for each player, team and game.

The download runs on an ordinary computer, because NBA.com does not answer the server. The finished database is checked
and then sent to the server.

## What is interesting in the code

- **The advanced stats are calculated here**, not copied. PER, Win Shares, BPM, VORP and SRS follow the formulas that
  Basketball Reference has published, and the tests compare them with published examples and ones worked out by hand. See
  [Statistics](docs/statistics.md).
- **Real 3P%** is the project's own estimate of how well a player shoots threes, because a few hundred shots say little.
  Over 3,539 pairs of seasons it came closer to the next season's 3P% than this season's 3P% did.
  [How it is calculated](docs/statistics.md#real-3p).
- **Bad data is kept out.** The job rejects answers that are suddenly much smaller than before, continues where it
  stopped, and a separate check compares the tables with each other.
- **Pages work before JavaScript has loaded.** The server sends player, team and game pages with the most important
  numbers in the HTML, and React takes over from there.
- **It runs on a small server.** Two containers use at most about 600 MB of memory. New versions go online by themselves
  when the tests have passed, and the old one comes back if the new one does not start.
- **A "monkey" tests the site.** Besides the ordinary tests, a program clicks around at random in a real browser to see
  if anything breaks.

## Tech stack

| Part | Technology |
|---|---|
| Data download | Python, [nba_api](https://github.com/swar/nba_api) |
| Database | SQLite |
| Calculated stats | pandas |
| API | FastAPI |
| Website | React, TypeScript, Vite, TanStack Table, Recharts, Tailwind CSS |
| Tests and checks | pytest, Ruff, Vitest, Playwright, Oxlint, GitHub Actions |
| Deployment | Docker Compose, Caddy |

## Try it yourself

You need Python 3.14 and Node.js 22. This starts the site with a small made-up league, so nothing has to be downloaded
from NBA.com. The commands are for Windows PowerShell. On macOS and Linux, use `.venv/bin/python` instead of
`.venv\Scripts\python`.

Start the API:

```powershell
git clone https://github.com/asbjorngosvig/TheStatsMerchant.git
cd TheStatsMerchant/backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python tests/demo.py 8000
```

Then start the website in a second terminal, from the `TheStatsMerchant` folder:

```powershell
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. To use real stats instead, see
[Downloading the current season](docs/data.md#downloading-the-current-season). To change the code, see
[Development](docs/development.md).

## Find your way around

| Folder | Contents |
|---|---|
| [`backend/`](backend) | The download job, the calculations and the API in `nbastats/`, and their tests |
| [`frontend/`](frontend) | The website and its tests |
| [`deploy/`](deploy) | The containers, and the scripts that send data and new versions to the server |
| [`docs/`](docs) | The detailed documentation |
| `reports/` | A review of how easy the site is to find in search engines |

| Read more about | |
|---|---|
| [Data](docs/data.md) | What is downloaded, the commands and their options, and notes on the tables |
| [Statistics](docs/statistics.md) | Formulas, ranks, Real 3P% and the custom ratings |
| [API](docs/api.md) | Every address, and the choices they share |
| [Website](docs/website.md) | What each page does, privacy, and the rules for logos and photos |
| [Deployment](docs/deployment.md) | The server, sending data and new versions |
| [Development](docs/development.md) | Setup, tests, workflow and the most important files |

## Status

The site is online and still in development. New code goes online automatically, but new data is sent by hand.

Planned next:

- Playoffs on the website
- Automatic updates after games

RAPM, a stat that needs play-by-play data, may come later.

## Data and terms

[NBA.com's terms](https://www.nba.com/termsofuse) require attribution, and require the NBA's consent for sites that
feature a regularly updated stats database. Read them before publishing anything built with this project.

Player photos have licenses of their own, see [Photos of players](docs/website.md#photos-of-players). The team logos are
the project's own drawings, not the real ones.
