# Development

How to set up the project, run it on your own computer, test a change, and find your way in the code.

## Setup

You need Python 3.14 and Node.js 22 (the versions used in development). The commands are for Windows PowerShell. On
macOS and Linux, use `.venv/bin/python` instead of `.venv\Scripts\python`.

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
git config core.hooksPath .githooks
cd ..\frontend
npm ci
cd ..\backend
```

`requirements.txt` alone is enough to run the project without the tests. The `git config` line runs the quick checks
before every push.

## Running the site

The website needs the API, and the API needs data. There are two ways to get it:

- **A made-up league**, which needs no download. Run `.venv\Scripts\python tests/demo.py 8000` in `backend/`. It starts
  the API with invented players and results.
- **Real data.** [Download it](data.md#downloading-the-current-season), then [start the API](api.md#starting-it).

With the API running, start the website on http://localhost:5173 in another terminal, from the main folder:

```powershell
cd frontend
npm run dev
```

It sends requests for `/api` to http://127.0.0.1:8000, or to `API_URL` if that is set.

## Testing

Run everything a change must pass, from `backend/`. That is lint, tests and at least 90% coverage for the backend;
lint, types, tests, coverage and build for the website; the browser tests; and the containers for the server, which
need Docker:

```powershell
.venv\Scripts\python check.py
```

| Command | Runs |
|---|---|
| `check.py backend`, `website`, `browser` or `containers` | One part |
| `check.py quick` | The style of all code, and the types and build of the website. It runs before every push. Files that already passed are not checked again |
| `check.py shared` | The few backend tests that read the website, its tests, the README or `docs/` |

Tests use fake data and cannot reach the network.

The browser tests open the finished website in the Chrome that is installed, with a made-up league
(`backend/tests/demo.py`). They check that every page fits screens from phone to desktop, is accessible in dark and
light mode and gives no errors, the most important ways to use the site, and that it survives a "monkey" that clicks
around at random. A failure leaves a picture in `frontend/test-results`, and on GitHub also a recording.

The downloaded data has [checks of its own](data.md#checking-the-data).

### What GitHub runs

`backend/plan.py` decides which checks run for a push:

| Push | Checks |
|---|---|
| A branch that changed code of the backend, the server or the checks, packages, both sides, or anything not below | Everything |
| Only tests of the backend | `backend` |
| Only the website, in `frontend/src` or `frontend/public` | `website`, `browser`, `containers` and `shared`, the backend tests that read the website, its tests, the README or `docs/` |
| Only tests of the website | `website` and `shared`, and `browser` if they are browser tests |
| Only the README, `docs/` or `CLAUDE.md` | `shared` |
| Only the other rules for AI tools, or `reports/` | None |
| A merge into `main` with exactly the files of a branch that passed | None, because they passed already |
| Any other push to `main` | Everything |

Parts are only left out when the commit of `main` that the branch is compared with has passed. Pull requests, and
runs that are started again, always get everything, and so does a push when GitHub does not say what passed before.
So to check everything, choose "Re-run all jobs" on GitHub. Four computers share the browser tests
(`BROWSER_PART=1/4`).

GitHub also looks for weaknesses in the code and in the packages, on every change to `main` and every week, and
suggests new versions of the packages once a month (`.github/`).

## Workflow

Each task gets its own branch, must pass the automated checks, is reviewed by a QA agent if it is more than a small
change, and is merged into `main` once approved. See [CLAUDE.md](../CLAUDE.md).

## Project layout

### Backend

| Path | Contents |
|---|---|
| `backend/nbastats/datasets.py` | Catalog of everything that is downloaded |
| `backend/nbastats/source.py` | NBA.com access, the only file that uses `nba_api` |
| `backend/nbastats/update.py` | Download job |
| `backend/nbastats/db.py` | Database storage |
| `backend/nbastats/calculate.py` | Calculates season stats and stores them |
| `backend/nbastats/history.py` | Downloads and calculates earlier seasons |
| `backend/nbastats/trophies.py` | Downloads championships, MVPs and other honors |
| `backend/nbastats/periods.py` | Points per quarter, part of the download job |
| `backend/nbastats/game.py` | Team and player stats of one game |
| `backend/nbastats/profile_html.py`, `backend/nbastats/game_html.py` | The HTML of profiles and games before scripts run |
| `backend/nbastats/career.py` | Adds up careers |
| `backend/nbastats/calc/` | The formulas, without database access. `recent.py` is for the last ten games |
| `backend/nbastats/api.py` | The API |
| `backend/nbastats/nicknames.py` | Nicknames of teams and players, for the search |
| `backend/nbastats/lineup.py` | The order of the players in a lineup, from guard to center |
| `backend/nbastats/chances.py` | The chance of winning a game, from the scores of earlier games |
| `backend/nbastats/watch.py` | How worth watching a coming game is expected to be |
| `backend/nbastats/live.py` | The scores of games being played |
| `backend/nbastats/injuries.py`, `backend/nbastats/starters.py` | Injuries, and the starters and positions of every game, both part of the download job |
| `backend/nbastats/leaderboards.py` | The rankings in one stat |
| `backend/nbastats/rating.py` | The ratings of players and teams |
| `backend/nbastats/pairs.py`, `backend/nbastats/answers.py` | The pairs of Pick a player, and how many picked each player |
| `backend/nbastats/awards.py` | Who can still win season awards |
| `backend/nbastats/validate.py` | Data checks |
| `backend/nbastats/load.py` | Puts a database that was sent to the server in place |
| `backend/check.py` | Runs all code checks, also for the website |
| `backend/plan.py` | Which of them GitHub runs for a push |
| `backend/tests/` | Tests |

### Website

| Path | Contents |
|---|---|
| `frontend/src/lib/stats.ts` | The categories and columns of the stats tables |
| `frontend/src/lib/myteam.ts` | The team the visitor has chosen |
| `frontend/src/lib/pick.ts` | Pick a player: the next pair, sending the answer, and the visitor's results |
| `frontend/src/lib/period.ts` | The chosen season, and which stats exist for it |
| `frontend/src/lib/expected.ts` | Records beside the expected ones |
| `frontend/src/lib/diagram.ts`, `frontend/src/lib/picture.tsx`, `frontend/src/components/Diagrams.tsx` | The numbers, the image and the drawing of the diagrams |
| `frontend/src/lib/` | Loading from the API, dates, number formats, tiers, team colours |
| `frontend/public/logos/` | Our own drawings for the teams |
| `frontend/public/photos/`, `frontend/src/lib/photos.json` | Photos of players, and who took them under which license |
| `frontend/src/components/`, `frontend/src/pages/` | The parts of the site and its pages |
| `frontend/src/test/` | Website tests. `groups.json` lists the stats the API really offers, and where low is good |
| `frontend/browser/` | Tests of the finished website in Chrome, with the made-up league in `backend/tests/demo.py` |

### Everything else

| Path | Contents |
|---|---|
| `docs/` | The detailed documentation |
| `deploy/` | Everything for the server, see [Deployment](deployment.md). `publish.py` sends the data to it, and `deploy.py` puts new versions online. `test.py` starts it with the made-up league and checks it |
| `data/` | The database, and the answers in Pick a player. Not in git |
| `.github/`, `.githooks/` | Automatic checks on GitHub, quick ones before pushes, and suggested package updates |
| `.claude/launch.json` | Lets the Claude app start the API and the website |
| `AGENTS.md` | Leads other AI tools, such as OpenCode, to the same rules, and how to work here at the same time |
| `CLAUDE.md`, `.claude/agents/` | Workflow rules, the QA reviewer, and the monkey tester who tries to break the website |
