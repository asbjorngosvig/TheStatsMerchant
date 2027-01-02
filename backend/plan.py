"""Decides which parts of check.py GitHub runs for a push. Whenever something is unclear, all of them.

A green run of CI means that every part passes for those files, and deploy.py relies on that. So parts are only left out

- on main, when the merged branch has exactly the same files and is green itself
- on a branch, when nothing that changed since a green commit of main can affect them

It runs with the Python of GitHub's computers, before anything is installed.
"""
import json
import os
import subprocess
import sys
import urllib.request
from fnmatch import fnmatchcase

PARTS = ("backend", "shared", "website", "containers", "browser")
# `shared` has the few backend tests that read the website, its tests, the README or docs/. `backend` has them too.
EVERYTHING = frozenset(PARTS) - {"shared"}
# The first match counts, and * also matches folders. A file that is not here, such as all code of the backend, needs
# everything. test_plan.py fails when a test begins to read files that it did not read before.
RULES = [
    ("frontend/src/lib/leaderboards.json", EVERYTHING),  # the API reads it
    ("frontend/src/test/groups.json", EVERYTHING),  # the made-up league reads it
    ("README.md", {"shared"}),
    ("docs/*", {"shared"}),  # also checks the links, such as the one to CLAUDE.md
    ("CLAUDE.md", {"shared"}),
    ("AGENTS.md", set()),
    (".claude/agents/*.md", set()),
    ("reports/*.md", set()),
    ("backend/tests/test_*.py", {"backend"}),
    ("frontend/src/test/*", {"shared", "website"}),
    ("frontend/browser/*", {"shared", "website", "browser"}),
    ("frontend/src/*", {"shared", "website", "containers", "browser"}),
    ("frontend/public/*", {"shared", "website", "containers", "browser"}),
]


def needed(files: list[str]) -> frozenset[str]:
    """The parts that these files can affect."""
    parts = set()
    for file in files:
        parts |= next((found for pattern, found in RULES if fnmatchcase(file, pattern)), EVERYTHING)
    if {"backend", "website"} <= parts:  # changes on both sides
        return EVERYTHING
    return frozenset(parts - {"shared"} if "backend" in parts else parts)


def git(*command) -> str:
    return subprocess.run(["git", *command], check=True, text=True, encoding="utf-8", capture_output=True,
                          timeout=120).stdout.strip()


def green(commit: str, env, opened=urllib.request.urlopen) -> bool:
    """Whether CI passed for a commit that was pushed to this repository. Pull requests, which can come from anyone,
    don't count. Neither does a commit with any other run that failed, was stopped or is not done."""
    repo = env["GITHUB_REPOSITORY"]
    ask = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/actions/workflows/ci.yml/runs?event=push&per_page=100&head_sha={commit}",
        headers={"Authorization": f"Bearer {env['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
    with opened(ask, timeout=20) as answer:
        runs = json.load(answer)["workflow_runs"]
    runs = [run for run in runs if str(run["id"]) != env["GITHUB_RUN_ID"]]
    return bool(runs) and all(
        run["head_sha"] == commit and run["event"] == "push" and run["head_repository"]["full_name"] == repo
        and run["status"] == "completed" and run["conclusion"] == "success" for run in runs)


def plan(env, green=green) -> tuple[frozenset[str], str]:
    """The parts to run, and why."""
    ref = env["GITHUB_REF"]
    if env["GITHUB_EVENT_NAME"] != "push" or not ref.startswith("refs/heads/"):
        return EVERYTHING, "this is not a push to a branch"
    if env["GITHUB_RUN_ATTEMPT"] != "1":
        return EVERYTHING, "somebody asked for the checks again"
    if ref == "refs/heads/main":
        parents = git("rev-list", "--parents", "-1", "HEAD").split()[1:]
        if len(parents) != 2 or git("rev-parse", "HEAD^{tree}") != git("rev-parse", f"{parents[1]}^{{tree}}"):
            return EVERYTHING, "main is not the same as a merged branch"
        if not green(parents[1], env):
            return EVERYTHING, f"the merged branch {parents[1][:7]} is not green"
        return frozenset(), f"all checks passed for exactly these files in {parents[1][:7]}"
    base = git("merge-base", "HEAD", "origin/main")
    if not green(base, env):
        return EVERYTHING, f"{base[:7]}, which this branch is compared with, is not green"
    # Without renames, so that a file that moved counts in both places.
    files = [f for f in git("diff", "--name-only", "--no-renames", "-z", base, "HEAD").split("\0") if f]
    return needed(files), f"files changed since {base[:7]}, which is green: {len(files)}"


def main(env=os.environ, green=green) -> int:
    try:
        parts, why = plan(env, green)
    except Exception as e:  # whatever it is, the answer is to check everything
        parts, why = EVERYTHING, f"no plan could be made: {type(e).__name__}: {e}"
    print(f"Runs {', '.join(p for p in PARTS if p in parts) or 'nothing'}, because {why}")
    with open(env["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
        out.writelines(f"{part}={str(part in parts).lower()}\n" for part in PARTS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
