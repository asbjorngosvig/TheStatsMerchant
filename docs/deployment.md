# Deployment

How https://thestatsmerchant.com is run: what is on the server, how data gets there, and how new versions go online.
Everything for it is in `deploy/`.

## Overview

Two containers run on the server: `api`, and `web` with the finished website, which sends `/api` to the first.
Neither has a port of its own. In front is a Caddy that all websites on the server share. It gets the HTTPS
certificates, and reaches `web` through the Docker network `web`, or the one in `SHARED_NETWORK`. The API may use
512 MB of memory and the website 96 MB.

The volume `thestatsmerchant-data` has the database and, in `answers.sqlite`, the answers in
[Pick a player](website.md#pick-a-player). The API makes that file by itself, and new data does not touch it.

NBA.com does not answer the server, probably because of where it is. So your own computer downloads the data, and
sends the finished database to the server, where visitors see it at once. For the same reason the scores of games
being played are missing online.

## Setting up a server

The first time, on a server with Docker, that Caddy, and the domain pointing at it:

```sh
git clone https://github.com/asbjorngosvig/TheStatsMerchant.git ~/thestatsmerchant
cd ~/thestatsmerchant/deploy
docker compose build
```

Then [send the data](#sending-data) from your own computer. Last, on the server, start it with
`docker compose up -d --wait`. Copy `deploy/site.caddy` to where the shared Caddy reads its sites, and reload that.
It expects shared settings there called `common`.

## Sending data

Your own computer must be able to log in with an SSH key. Write the server in `deploy/.env`, which is not in git, as
`DEPLOY_HOST=user@server`. Then run this from the main folder of the project:

```powershell
backend\.venv\Scripts\python deploy\publish.py
```

It downloads what is new, checks it and sends it. `--no-download` only sends what is there, and other options, such
as `--force`, go to the [download job](data.md#downloading-the-current-season). Run `python -m nbastats.history`
once before, as described in [Earlier seasons and careers](data.md#earlier-seasons-and-careers), or the earlier
seasons are missing online.

Data with errors is not sent, and the server refuses a database that is damaged, older, or has fewer games, seasons
or tables than its own. To send one anyway, for example an old backup, pipe it to
`python -m nbastats.load --allow-older` in the container, as `publish.py` does.

## New versions

New versions go online by themselves: every minute the server looks for a new `main`, and takes it when the checks
on GitHub have passed. If they take more than ten minutes or fail, it asks GitHub only every five minutes, which
allows 60 questions an hour. While a version is being put online, other runs do nothing.

If it does not build or start, the version before it comes back. The server then waits for the next one, but tries a
failed build again every hour, because a download may have failed.

To turn this on, make the folder with `mkdir -p ~/logs`, and add this line with `crontab -e`:

```
* * * * * $HOME/thestatsmerchant/deploy/deploy.py >> $HOME/logs/thestatsmerchant.log 2>&1
```

The line is not part of the code, so a server that still has `*/5` at the start keeps looking every five minutes
until it is changed by hand.

Only the code comes this way. A version that needs new data shows it after the next `publish.py`.

| Command on the server, in `~/thestatsmerchant` | Effect |
|---|---|
| `deploy/deploy.py --now` | Puts the newest `main` online at once, without waiting for its tests on GitHub, also one that failed before |
| `tail ~/logs/thestatsmerchant.log` | Which versions went online, and why one did not |
| `cd deploy && docker compose logs api` | Messages of the API |

## Logs and privacy

The containers keep no list of visits. Only errors are in their logs, without addresses of visitors. The shared
Caddy tells `web` who a visitor is. It keeps no list of ordinary visits either, but a request that fails there is
logged with the visitor's address, in a log that is limited by size and not by time. The
[page about privacy](website.md#privacy) says so, and must change if this does.
