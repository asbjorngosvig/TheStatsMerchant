import io
import json
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import check
import plan

ROOT = Path(__file__).resolve().parents[2]
ALL = {"backend", "website", "containers", "browser"}
SITE = {"shared", "website", "containers", "browser"}


@pytest.mark.parametrize("files, parts", [
    ([], set()),
    (["AGENTS.md", ".claude/agents/qa.md", "reports/NBA search audit.md"], set()),
    (["CLAUDE.md"], {"shared"}),
    (["README.md"], {"shared"}),
    (["docs/api.md"], {"shared"}),
    (["README.md", "docs/statistics.md", "CLAUDE.md"], {"shared"}),
    (["backend/tests/test_api.py"], {"backend"}),
    (["backend/tests/test_api.py", "README.md"], {"backend"}),  # which has the shared ones
    (["frontend/src/test/lib.test.ts"], {"shared", "website"}),
    (["frontend/browser/use.spec.ts"], {"shared", "website", "browser"}),
    (["frontend/src/pages/HomePage.tsx", "frontend/src/test/pages.test.tsx", "README.md"], SITE),
    (["frontend/public/photos/2544.webp"], SITE),
    # Statistics, database, API, server and the checks themselves, also together with something harmless.
    (["backend/nbastats/calc/bpm.py"], ALL),
    (["backend/nbastats/db.py", "README.md"], ALL),
    (["backend/nbastats/db.py", "docs/data.md"], ALL),
    (["backend/nbastats/api.py"], ALL),
    (["backend/plan.py"], ALL),
    (["backend/check.py"], ALL),
    (["backend/requirements.txt"], ALL),
    (["backend/tests/demo.py"], ALL),
    (["backend/tests/conftest.py"], ALL),
    (["backend/tests/bpm_example.csv"], ALL),
    (["deploy/deploy.py"], ALL),
    ([".github/workflows/ci.yml"], ALL),
    ([".githooks/pre-push"], ALL),
    (["frontend/package-lock.json"], ALL),
    (["frontend/vite.config.ts"], ALL),
    (["frontend/src/lib/leaderboards.json"], ALL),
    (["frontend/src/test/groups.json"], ALL),
    (["frontend/src/App.tsx", "backend/tests/test_api.py"], ALL),  # both sides
    (["README.md", "something/new.txt"], ALL),
    (["new.md"], ALL),
    (["deploy/README.md"], ALL),
    (["deploy/docs/new.md"], ALL),
])
def test_what_a_change_can_affect(files, parts):
    assert plan.needed(files) == parts
    assert plan.needed(files[::-1]) == parts


def test_every_file_of_the_website_gets_the_tests_that_read_it():
    """Those are test_rating.py, test_docs.py and the next test here, which all belong to the backend."""
    shared = set(check.SHARED["shared"]["shared tests"])
    assert {"tests/test_rating.py", "tests/test_docs.py", f"tests/{Path(__file__).name}"} <= shared
    files = [f.relative_to(ROOT).as_posix() for folder in ("src", "browser", "public")
             for f in (ROOT / "frontend" / folder).rglob("*") if f.is_file()]
    assert {"frontend/src/lib/pick.ts", "frontend/src/test/site.tsx", "frontend/browser/check.ts"} <= set(files)
    assert [f for f in files if not plan.needed([f]) & {"shared", "backend"}] == []


# The folder docs/ in a path, however that is put together, but not the address /api/docs.
DOCS = r"""(?<!api)["'/\\]docs["'/\\]"""


@pytest.mark.parametrize("code, reads", [
    ('(ROOT / "docs" / "api.md").read_text()', True), ("(ROOT / 'docs').glob('*.md')", True),
    ('open("docs/api.md")', True), ('open("../docs/api.md")', True), ('Path(f"{ROOT}/docs")', True),
    ('readFileSync("../../docs/website.md")', True), ('get("/api/docs")', False), ('DOCS = "off"', False)])
def test_reading_the_docs_is_noticed(code, reads):
    assert bool(re.search(DOCS, code)) is reads


def test_only_known_tests_read_files_of_other_parts():
    """When this fails, a test reads something new: see that plan.py runs it when that changes, then add it here."""
    def found(folder, names, words):
        return {f.name for name in names for f in (ROOT / folder).rglob(name)
                if "node_modules" not in f.parts and re.search(words, f.read_text(encoding="utf-8"))}
    here = Path(__file__).name
    outside = r"frontend|README|CLAUDE|AGENTS|reports/|\.claude|\.github|" + DOCS
    assert found("backend/tests", ["*.py"], outside) - {here} == {
        "test_rating.py", "test_docs.py",  # in `shared`
        "demo.py", "test_leaderboard_parity.py"}  # groups.json and leaderboards.json, which need everything
    assert found("backend/nbastats", ["*.py"], r"frontend|read_text\(.*README|" + DOCS) == {"leaderboards.py"}
    # Code of the backend and the server needs everything, but its tests, documents and the rules do not.
    outside = r"backend/tests/|README|CLAUDE|AGENTS|reports/|\.claude|" + DOCS
    for folder in ("frontend/src", "frontend/browser"):
        assert found(folder, ["*.ts", "*.tsx"], outside) == set()
    # And nothing of the website itself needs its tests, which don't run the browser tests.
    assert {f.name for f in (ROOT / "frontend/src").rglob("*.ts*") if "test" not in f.parts
            and re.search(r"""from ["'][^"']*/test/""", f.read_text(encoding="utf-8"))} == set()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    """A branch of a main with one commit. `green` has the commits that passed."""
    def git(*command):
        return subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *command],
                              cwd=tmp_path, check=True, text=True, capture_output=True).stdout.strip()

    def commit(**files):
        for name, text in files.items():
            path = tmp_path / {"readme": "README.md", "api": "backend/nbastats/api.py",
                               "page": "frontend/src/Æ page.tsx"}[name]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        git("add", ".")
        git("commit", "-q", "--allow-empty", "-m", "x")
        return git("rev-parse", "HEAD")

    def made(ref="refs/heads/feature/x", **env):
        asked = []

        def green(commit, env):
            asked.append(commit)
            return commit in r.green
        r.asked = asked
        return plan.plan({"GITHUB_EVENT_NAME": "push", "GITHUB_REF": ref, "GITHUB_RUN_ATTEMPT": "1", **env}, green)[0]
    git("init", "-q", "-b", "main")
    monkeypatch.chdir(tmp_path)
    r = SimpleNamespace(git=git, commit=commit, plan=made, green=set())
    r.base = commit(readme="one", api="one", page="one")
    git("update-ref", "refs/remotes/origin/main", r.base)
    git("switch", "-q", "-c", "feature/x")
    return r


def merge(repo, *options):
    repo.git("switch", "-q", "main")
    repo.git("merge", "-q", "--no-ff", "-m", "merge", *options, "feature/x")


def test_main_does_not_repeat_the_checks_of_the_same_files(repo):
    branch = repo.commit(api="two")
    merge(repo)
    repo.green = {branch}
    assert repo.plan("refs/heads/main") == set()
    assert repo.asked == [branch]


def test_main_checks_everything_when_the_branch_is_not_green(repo):
    repo.commit(readme="two")
    merge(repo)
    repo.green = {repo.base}
    assert repo.plan("refs/heads/main") == ALL


def test_main_checks_everything_when_the_files_are_not_the_same(repo):
    branch = repo.commit(readme="two")
    repo.git("switch", "-q", "main")
    other = repo.commit(api="two")
    merge(repo)
    repo.green = {repo.base, branch, other}
    assert repo.plan("refs/heads/main") == ALL
    assert repo.asked == []


def test_main_checks_everything_after_a_change_during_the_merge(repo):
    repo.green = {repo.base, repo.commit(readme="two")}
    merge(repo)
    (Path("README.md")).write_text("three")
    repo.git("commit", "-qa", "--amend", "--no-edit")
    assert repo.plan("refs/heads/main") == ALL


def test_main_checks_everything_without_a_merge(repo):
    repo.git("switch", "-q", "main")
    repo.green = {repo.base, repo.commit(readme="two")}
    assert repo.plan("refs/heads/main") == ALL


def test_a_branch_counts_all_its_commits_since_main(repo):
    repo.green = {repo.base}
    repo.commit(readme="two")
    assert repo.plan() == {"shared"}
    repo.commit(page="two")
    assert repo.plan() == SITE
    repo.commit(api="two")
    repo.commit(readme="three")
    assert repo.plan() == ALL


def test_a_moved_file_counts_in_both_places(repo):
    repo.green = {repo.base}
    repo.git("mv", "backend/nbastats/api.py", "reports.md")
    repo.git("mv", "reports.md", "CLAUDE.md")
    repo.commit()
    assert repo.plan() == ALL


def test_a_branch_with_the_newest_main_is_compared_with_that(repo):
    repo.commit(readme="two")
    repo.git("switch", "-q", "main")
    newer = repo.commit(api="two")
    repo.git("update-ref", "refs/remotes/origin/main", newer)
    repo.git("switch", "-q", "feature/x")
    repo.git("merge", "-q", "-m", "merge", "main")
    repo.green = {repo.base}
    assert repo.plan() == ALL  # what came from main has not passed
    repo.green = {newer}
    assert repo.plan() == {"shared"}


def test_a_branch_from_a_main_that_is_not_green_checks_everything(repo):
    repo.commit(readme="two")
    assert repo.plan() == ALL


@pytest.mark.parametrize("env", [
    {"GITHUB_EVENT_NAME": "pull_request", "ref": "refs/pull/1/merge"}, {"GITHUB_EVENT_NAME": "pull_request"},
    {"GITHUB_EVENT_NAME": "workflow_dispatch"}, {"GITHUB_RUN_ATTEMPT": "2"}, {"ref": "refs/tags/v1"},
    {"GITHUB_RUN_ATTEMPT": "2", "ref": "refs/heads/main"}])
def test_everything_else_checks_everything(repo, env):
    branch = repo.commit(readme="two")
    merge(repo)
    repo.green = {repo.base, branch}
    assert repo.plan(**env) == ALL


ENV = {"GITHUB_REPOSITORY": "me/site", "GITHUB_TOKEN": "secret", "GITHUB_RUN_ID": "9"}
GOOD = {"id": 1, "head_sha": "abc", "event": "push", "status": "completed", "conclusion": "success",
        "head_repository": {"full_name": "me/site"}}


@pytest.mark.parametrize("runs, passed", [
    ([GOOD], True),
    ([GOOD, {**GOOD, "id": 2}], True),
    ([GOOD, {**GOOD, "id": 9, "status": "in_progress", "conclusion": None}], True),  # the run that asks
    ([{**GOOD, "id": 9}], False),
    ([], False),
    ([{**GOOD, "conclusion": "failure"}], False),
    ([{**GOOD, "conclusion": "cancelled"}], False),
    ([{**GOOD, "conclusion": "skipped"}], False),
    ([{**GOOD, "status": "in_progress", "conclusion": None}], False),
    ([GOOD, {**GOOD, "id": 2, "conclusion": "failure"}], False),
    ([{**GOOD, "head_sha": "other"}], False),
    ([{**GOOD, "event": "pull_request"}], False),
    ([{**GOOD, "head_repository": {"full_name": "stranger/site"}}], False),
])
def test_what_github_says(runs, passed):
    def opened(ask, timeout):
        assert ask.full_url.startswith("https://api.github.com/repos/me/site/actions/workflows/ci.yml/runs?")
        assert "event=push" in ask.full_url and ask.full_url.endswith("head_sha=abc")
        return io.StringIO(json.dumps({"workflow_runs": runs}))
    assert plan.green("abc", ENV, opened) is passed


@pytest.mark.parametrize("answer", ['{"message": "rate limit"}', "<html>", '{"workflow_runs": [{}]}',
                                    '{"workflow_runs": null}', None])
def test_without_a_clear_answer_everything_is_checked(repo, tmp_path, answer, capsys):
    def opened(ask, timeout):
        if answer is None:
            raise OSError("no connection")
        return io.StringIO(answer)
    repo.commit(readme="two")
    env = {**ENV, "GITHUB_EVENT_NAME": "push", "GITHUB_REF": "refs/heads/x", "GITHUB_RUN_ATTEMPT": "1",
           "GITHUB_OUTPUT": str(tmp_path / "out")}
    assert plan.main(env, lambda commit, env: plan.green(commit, env, opened)) == 0
    assert (tmp_path / "out").read_text().split() == [
        "backend=true", "shared=false", "website=true", "containers=true", "browser=true"]
    said = capsys.readouterr().out
    assert "no plan could be made" in said and "secret" not in said


def test_the_answer_for_github(repo, tmp_path):
    repo.commit(readme="two")
    env = {**ENV, "GITHUB_EVENT_NAME": "push", "GITHUB_REF": "refs/heads/x", "GITHUB_RUN_ATTEMPT": "1",
           "GITHUB_OUTPUT": str(tmp_path / "out")}
    plan.main(env, lambda commit, env: True)
    assert (tmp_path / "out").read_text().split() == [
        "backend=false", "shared=true", "website=false", "containers=false", "browser=false"]


def test_every_job_follows_the_plan_and_runs_without_one():
    text = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    assert "\non:\n  push:\n  pull_request:\n" in text  # every push, whatever changed
    assert "continue-on-error" not in text
    names = re.split(r"^  (\w+):\n", text.split("\njobs:\n")[1], flags=re.M)[1:]
    jobs = dict(zip(names[::2], names[1::2], strict=True))
    assert set(plan.PARTS) == set(check.CHECKS) | {"shared"}
    assert jobs.keys() == {"plan", *plan.PARTS}
    planned = jobs.pop("plan")
    for name, job in jobs.items():
        assert f"      {name}: ${{{{ steps.plan.outputs.{name} }}}}\n" in planned
        assert f"    needs: plan\n    if: ${{{{ !cancelled() && needs.plan.outputs.{name} != 'false' }}}}\n" in job
        assert re.search(rf"check\.py {name}$", job, re.M)


def test_shared_checks_are_not_run_twice(monkeypatch):
    ran = []
    monkeypatch.setattr(check.subprocess, "run", lambda c, **_: ran.append(c) or SimpleNamespace(returncode=0))
    monkeypatch.setattr(check, "WEBSITE", ROOT)  # has no node_modules
    check.main(["shared"])
    assert ran == [[sys.executable, "-m", "pytest", "-q", "tests/test_rating.py", "tests/test_plan.py",
                    "tests/test_docs.py"]]
    ran.clear()
    check.main(["backend"])
    assert ran == list(check.CHECKS["backend"].values())
    with pytest.raises(SystemExit):
        check.main(["shared", "nonsense"])
