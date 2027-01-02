# TheStatsMerchant

Public, non-commercial NBA stats site. `README.md` introduces it to strangers, and `docs/` has the details.
See [docs/development.md](docs/development.md) for layout and commands.

## Workflow

Every task, however small:

1. Branch from an up-to-date `main`: `feature/<name>`, `fix/<name>` or `chore/<name>`.
2. Do the work, with tests, update `README.md` and `docs/` (see below), and commit it on the branch.
3. Push the branch, and run the tests for what changed while GitHub checks it. The pre-push hook runs the quick checks
   (`check.py quick`), and GitHub Actions runs every part that the change can affect (`backend/plan.py`). Never bypass
   them (`--no-verify`, skipped tests, lower thresholds) to get a change through.
4. Have a QA reviewer follow `.claude/agents/qa.md` on the committed branch. Give it the
   task description, not a sales pitch.
   QA is for changes that need it, and the main session decides which: normally data,
   ratings, API, larger features and anything risky. Small changes skip steps 4 and 5.
5. On `CHANGES REQUESTED`, fix the blockers, commit, and have QA review again.
6. On `APPROVED` (or without QA for a small change), with your own tests done and CI green for that commit,
   merge into `main` with `git merge --no-ff`, push `main`, and check that CI is green there too. If `main` has moved,
   merge it into the branch first: CI on `main` takes seconds when the files are exactly those that passed. New commits
   after an approval need a new review, except small fixes of points that QA itself raised, with a test.

To save time: your own tests and QA run while CI does, not before or after it. Finished branches that are ready at about the same time are merged
into one branch, which is checked and merged as one. Nobody waits for CI on `main` before starting on something else.

## Tests

- Every new behaviour gets a test, and every bug fix a test that fails without the fix.
- Test results, failure paths and edge cases (empty, partial, malformed, repeated,
  interrupted), not implementation details. Calculated stats need hand-computed cases.
- Tests use fake data and temporary databases, never NBA.com or `data/nba.sqlite`.
- New data or tables get checks in `nbastats/validate.py`. Run
  `python -m nbastats.validate` after changes to downloading or calculating.
- `check.py` covers the backend, the website (lint, types, tests, build) and the finished site in a
  real browser. New pages are added to `PAGES` in `frontend/browser/check.ts`. New parts of the
  project add their checks to `check.py` and to CI in the same change.
- A file that some check cannot be affected by may get a rule in `backend/plan.py`. Without one, everything runs. When a
  test begins to read files from another part of the project, look at the rules again.

Never force-push or commit straight to `main`.

`README.md` and `docs/` must be true for `main` after every merge: status, plans, commands, options,
layout and data notes. Describe a feature only when it works. Details belong in `docs/`, so that `README.md` stays a
short front page for somebody who has never seen the project. A test checks the links between these files.

The main session coordinates parallel work. Give each subagent separate files to edit.
Run only one heavy test suite at a time.

## Constraints

- Stack: Python, nba_api, pandas, SQLite, FastAPI; React, TypeScript, Vite, TanStack Table,
  Recharts, Tailwind; Docker Compose.
- Only `backend/nbastats/source.py` may know about `nba_api`, so the source can be replaced.
- The server is small (about 1 GB of free memory) and shared with another project.
- Be gentle with NBA.com: one request at a time, with a pause.
- Never commit the database, secrets, server addresses or personal information.
- No ads or play-by-play pages.
- Never the real team logos, or drawings that copy them. Our own drawings are in `frontend/public/logos/`.
- Player photos only with a free license (public domain, CC0, CC BY or CC BY-SA) from Wikimedia Commons, stored in
  `frontend/public/photos/`, always with the photographer and license shown on the page. Never from NBA.com or agencies.
  The only exception is the existing Cooper Flagg Montverde crop documented in `docs/website.md`. Replacements follow the usual rule.
