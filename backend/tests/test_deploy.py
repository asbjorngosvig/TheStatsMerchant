import importlib.util
import io
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

spec = importlib.util.spec_from_file_location("deploy", Path(__file__).parents[2] / "deploy" / "deploy.py")
deploy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deploy)


def git(folder, *command):
    return subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *command], cwd=folder,
                          check=True, text=True, capture_output=True).stdout.strip()


@pytest.fixture
def server(tmp_path, monkeypatch):
    """A real repository and its clone on the server, with a pretended Docker that knows the version of each image."""
    github, clone = tmp_path / "github", tmp_path / "server"
    github.mkdir()
    git(github, "init", "-q", "-b", "main")

    def commit(version):
        (github / "version").write_text(version)
        git(github, "add", ".")
        git(github, "commit", "-q", "-m", version)
        return git(github, "rev-parse", "HEAD")
    first = commit("one")
    git(tmp_path, "clone", "-q", str(github), str(clone))
    s = SimpleNamespace(commit=commit, first=first, tested=set(), running="one",
                        images={i: "one" for i in deploy.IMAGES}, broken={}, starts=0,
                        clone=clone, head=lambda: git(clone, "rev-parse", "HEAD"))

    def docker(*command, check=True):
        version, ok = (clone / "version").read_text(), True
        if command[:2] == ("compose", "build"):
            ok = s.broken.get(version) != "build"
            if ok:
                s.images |= {i: version for i in deploy.IMAGES}
        elif command[:2] == ("compose", "up"):
            s.running, s.starts = s.images[deploy.IMAGES[0]], s.starts + 1
            ok = s.broken.get(s.running) != "start"
        elif command[0] == "tag":
            s.images[command[2]] = s.images[command[1]]
        elif command[:2] == ("image", "inspect"):
            ok = command[-1] in s.images
        if check and not ok:
            raise subprocess.CalledProcessError(1, command)
        return ok
    monkeypatch.setattr(deploy, "REPO", clone)
    monkeypatch.setattr(deploy, "docker", docker)
    monkeypatch.setattr(deploy, "tests_passed", lambda c: c in s.tested)
    return s


def test_only_a_tested_version_goes_online_and_only_once(server):
    new = server.commit("two")
    assert deploy.deploy() == 0
    assert (server.running, server.head()) == ("one", server.first)
    server.tested.add(new)
    assert deploy.deploy() == 0
    assert (server.running, server.head()) == ("two", new)
    deploy.deploy()
    assert server.starts == 1


@pytest.mark.parametrize("problem", ["build", "start"])
def test_a_version_that_does_not_work_is_taken_back_and_not_tried_again(server, problem, capsys):
    server.broken["two"] = problem
    server.tested.add(server.commit("two"))
    assert deploy.deploy() == 1
    assert (server.running, server.head()) == ("one", server.first)
    assert set(server.images.values()) == {"one"}
    assert "FAILED" in capsys.readouterr().out
    starts = server.starts
    assert deploy.deploy() == 0  # waits
    assert server.starts == starts
    server.tested.add(server.commit("three"))  # the repaired one
    assert deploy.deploy() == 0
    assert server.running == "three"


@pytest.mark.parametrize("problem, tried", [("build", True), ("start", False)])
def test_only_a_failed_build_is_tried_again_later(server, monkeypatch, problem, tried):
    server.broken["two"] = problem
    server.tested.add(server.commit("two"))
    deploy.deploy()
    server.broken.clear()
    monkeypatch.setattr(deploy, "RETRY", -1)
    deploy.deploy()
    assert server.running == ("two" if tried else "one")


@pytest.mark.parametrize("problem", [KeyboardInterrupt(), subprocess.CalledProcessError(1, "docker"),
                                     subprocess.TimeoutExpired("docker", 1)])
def test_going_back_is_finished_by_the_next_run(server, monkeypatch, problem):
    server.broken["two"] = "start"
    server.tested.add(server.commit("two"))
    start, calls = deploy.start, []

    def second_fails():
        calls.append(1)
        if len(calls) == 2:
            raise problem
        start()
    monkeypatch.setattr(deploy, "start", second_fails)
    if isinstance(problem, KeyboardInterrupt):
        with pytest.raises(KeyboardInterrupt):
            deploy.deploy()
    else:
        assert deploy.deploy() == 1
    assert server.running == "two"
    deploy.deploy()
    assert (server.running, server.head()) == ("one", server.first)
    starts = server.starts
    assert deploy.deploy() == 0
    assert server.starts == starts


def test_without_github_nothing_changes(server, capsys):
    server.commit("two")
    (server.clone.parent / "github").rename(server.clone.parent / "gone")
    assert deploy.deploy(now=True) == 1
    assert (server.running, server.head()) == ("one", server.first)
    assert "did not answer" in capsys.readouterr().out


def test_goes_back_to_the_latest_that_worked(server):
    server.tested.add(two := server.commit("two"))
    deploy.deploy()
    server.broken["three"] = "start"
    server.tested.add(server.commit("three"))
    assert deploy.deploy() == 1
    assert (server.running, server.head()) == ("two", two)


def test_an_interrupted_deployment_is_done_again(server, monkeypatch):
    server.tested.add(new := server.commit("two"))

    def stopped():
        raise KeyboardInterrupt
    with monkeypatch.context() as m:
        m.setattr(deploy, "start", stopped)
        with pytest.raises(KeyboardInterrupt):
            deploy.deploy()
    assert (server.running, server.head()) == ("one", new)
    server.broken["two"] = "start"
    assert deploy.deploy() == 1  # and still knows what worked before
    assert (server.running, server.head()) == ("one", server.first)
    del server.broken["two"]
    assert deploy.deploy(now=True) == 0
    assert server.running == "two"


def test_now_does_not_wait_for_the_tests(server):
    server.commit("two")
    assert deploy.deploy(now=True) == 0
    assert server.running == "two"


@pytest.mark.parametrize("answer, passed", [
    ([{"head_sha": "abc", "conclusion": "success"}], True),
    ([{"head_sha": "abc", "conclusion": "success"}, {"head_sha": "abc", "conclusion": "failure"}], True),
    ([{"head_sha": "abc", "conclusion": None}, {"head_sha": "abc", "conclusion": "success"}], False),
    ([{"head_sha": "abc", "conclusion": "failure"}], False),
    ([{"head_sha": "other", "conclusion": "success"}], False),
    ([], False),
    ("rate limit", False),
    ("broken", False),
    ("offline", False),
])
def test_what_github_says(answer, passed):
    def opened(address, timeout):
        assert address.endswith("head_sha=abc")
        if answer == "offline":
            raise OSError("no connection")
        texts = {"rate limit": '{"message": "API rate limit exceeded"}', "broken": "<html>"}
        return io.StringIO(texts[answer] if isinstance(answer, str) else json.dumps({"workflow_runs": answer}))
    assert deploy.tests_passed("abc", opened) is passed

@pytest.fixture
def minutes(server, monkeypatch):
    """Runs the script once a minute, as cron does. Gives the minutes in which GitHub was asked."""
    s = SimpleNamespace(now=1_000_000.0, asked=[], answer=lambda commit: False)

    def tests_passed(commit):
        s.asked.append(commit)
        return s.answer(commit)

    def run(count):
        found = []
        for minute in range(count):
            before = len(s.asked)
            deploy.deploy()
            found += [minute] * (len(s.asked) - before)
            s.now += 60 + (0.5 if minute % 2 else -0.5)  # not exact
        return found
    s.run = run
    monkeypatch.setattr(deploy, "tests_passed", tests_passed)
    monkeypatch.setattr(deploy.time, "time", lambda: s.now)
    return s


def test_github_is_asked_every_minute_at_first_and_then_seldom(server, minutes, monkeypatch):
    assert minutes.run(2) == []  # nothing new, so no question
    server.commit("two")
    minutes.run(1)
    with monkeypatch.context() as m:  # an hour of real git would be slow
        m.setattr(deploy, "git", lambda *command: "newer")
        asked = minutes.run(60)
    assert asked[:10] == list(range(10))
    assert len(asked) <= 22  # of the 60 that GitHub allows
    assert all(b - a <= 5 for a, b in zip(asked, asked[1:], strict=False))
    server.commit("three")  # the repaired one is asked about at once
    assert minutes.run(3) == [0, 1, 2]


def test_a_version_that_passes_late_still_goes_online(server, minutes):
    new = server.commit("two")
    minutes.run(1)
    minutes.now += 30 * 60
    minutes.run(2)
    assert server.running == "one"
    minutes.answer = lambda commit: commit == new
    minutes.run(6)
    assert (server.running, server.head(), server.starts) == ("two", new, 1)
    assert minutes.run(2) == []


@pytest.mark.parametrize("text", ["", "abc", "{new} x y", "{new} 0 99999999999"])
def test_a_damaged_note_or_a_wrong_clock_does_not_stop_deployments(server, minutes, text):
    new = server.commit("two")
    (server.clone / ".git" / "deploy-asked").write_text(text.replace("{new}", new))
    minutes.answer = lambda commit: True
    minutes.run(1)
    assert server.running == "two"


def test_only_one_deployment_at_a_time(server, monkeypatch, capsys):
    def flock(lock, how):
        raise BlockingIOError
    monkeypatch.setitem(sys.modules, "fcntl", SimpleNamespace(flock=flock, LOCK_EX=1, LOCK_NB=2))
    server.tested.add(server.commit("two"))
    assert deploy.main([]) == 0
    assert capsys.readouterr().out == ""  # every minute, so not in the log
    assert deploy.main(["--now"]) == 1
    assert "Another deployment is running" in capsys.readouterr().out
    assert server.starts == 0
