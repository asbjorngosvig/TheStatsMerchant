"""The links in README.md and docs/ lead to files and headings that exist. Addresses of other sites are not tried."""
import re
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parents[2]


def prose(path: Path) -> str:
    """Without blocks of code, where # is a comment."""
    return re.sub(r"^```.*?^```", "", path.read_text(encoding="utf-8"), flags=re.M | re.S)


def anchors(path: Path) -> set[str]:
    """What GitHub calls the headings. A heading that is there twice gets a number."""
    found = []
    for heading in re.findall(r"^#{1,6} +(.+?)\s*$", prose(path), re.M):
        shown = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
        found.append(re.sub(r"[^\w\- ]", "", shown.lower()).replace(" ", "-"))
    return {name + (f"-{found[:i].count(name)}" if name in found[:i] else "") for i, name in enumerate(found)}


def links(path: Path) -> list[str]:
    text = re.sub(r"`[^`]*`", "", prose(path))
    return re.findall(r"\]\(\s*([^)\s]+)", text) + re.findall(r"^\[[^\]]+\]:\s*(\S+)", text, re.M) \
        + re.findall(r"""(?:href|src)=["']([^"']+)""", text)


def broken(root: Path) -> list[str]:
    wrong = []
    for file in [root / "README.md", *sorted((root / "docs").glob("**/*.md"))]:
        for link in links(file):
            if re.match(r"[a-z][a-z+.-]*:", link, re.I):
                continue
            name, _, anchor = unquote(link).partition("#")
            target = (file.parent / name).resolve() if name else file
            there = target.is_relative_to(root.resolve()) and target.exists()
            if not there or anchor and (target.suffix != ".md" or anchor not in anchors(target)):
                wrong.append(f"{file.relative_to(root).as_posix()}: {link}")
    return wrong


def test_all_links_lead_somewhere():
    assert broken(ROOT) == []


def test_the_front_page_leads_to_every_document():
    documents = {f"docs/{file.name}" for file in (ROOT / "docs").glob("*.md")}
    assert "docs/statistics.md" in documents
    assert documents <= set(links(ROOT / "README.md"))


@pytest.mark.parametrize("text, wrong", [
    ("[a](docs/a.md) [b](docs/a.md#two-words) [c](#top) [d](docs) [e](https://example.com/x#y)", []),
    ("[a](docs/a.md#real-3p) [b](docs/a.md#same) [c](docs/a.md#same-1) [d](docs/a%2Emd)", []),
    ("`[a](gone.md)`\n```\n[a](gone.md)\n```", []),
    ("[a](gone.md)", ["gone.md"]),
    ("[a](docs/a.md#gone)", ["docs/a.md#gone"]),
    ("[a](#gone)", ["#gone"]),
    ("[a](docs/a.md#same-2)", ["docs/a.md#same-2"]),
    ("[a](docs/a.md#in-code)", ["docs/a.md#in-code"]),
    ("[a](docs#top)", ["docs#top"]),
    ("[a](../outside.md)", ["../outside.md"]),
    ("[![a](gone.png)](docs/a.md)", ["gone.png"]),
    ('<img src="gone.png">', ["gone.png"]),
    ("[a][b]\n\n[b]: gone.md", ["gone.md"]),
])
def test_broken_links_are_found(tmp_path, text, wrong):
    root = tmp_path / "project"
    (root / "docs").mkdir(parents=True)
    (tmp_path / "outside.md").write_text("# Top")
    (root / "docs" / "a.md").write_text("# A\n## Two words\n## Real 3P%\n## Same\n## Same\n```\n# In code\n```\n")
    (root / "README.md").write_text(f"# Top\n{text}\n")
    assert broken(root) == [f"README.md: {link}" for link in wrong]


def test_links_in_docs_start_from_there(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "README.md").write_text("# Top")
    (tmp_path / "docs" / "a.md").write_text("[a](../README.md#top) [b](README.md)")
    assert broken(tmp_path) == ["docs/a.md: README.md"]
