"""The weekly job on GitHub, with a portal that says what the test wants."""

import gzip
import json
import shutil

import pandas as pd
import pytest

from week import claims, saturday, sources


@pytest.fixture
def shelf(tmp_path, monkeypatch):
    """The snapshots in a folder of their own, a portal that repeats them, and a build that does nothing."""
    copies, answers = {}, {}
    for name in saturday.WEEKLY:
        source = sources.SOURCES[name]
        path = tmp_path / source.path.name
        shutil.copy(source.path, path)
        copies[name] = sources.Source(**{**source.__dict__, "path": path})
        answers[source.url] = gzip.decompress(path.read_bytes())
    monkeypatch.setattr(saturday, "SOURCES", copies)
    monkeypatch.setattr(sources, "download", lambda url: answers[url])
    monkeypatch.setattr(saturday, "NOTE", tmp_path / "note.md")
    monkeypatch.setattr(saturday, "fetch_all", lambda: None)
    monkeypatch.setenv("GITHUB_OUTPUT", str(tmp_path / "output"))
    return copies, answers, tmp_path


def deliver(shelf, change) -> None:
    copies, answers, folder = shelf
    source = copies["property_deals"]
    frame = pd.read_csv(source.path)
    old = frame[~(pd.to_datetime(frame["registration_date"]) > pd.to_datetime(frame["registration_date"]).max() - pd.Timedelta(days=28))]
    source.path.write_bytes(gzip.compress(old.to_csv(index=False).encode()))
    answers[source.url] = change(frame).to_csv(index=False).encode()


def test_nothing_new_means_nothing_to_do(shelf, capsys):
    assert saturday.run() == "same"
    assert (shelf[2] / "output").read_text() == "state=same\n"


def test_the_same_rows_in_another_order_are_not_news(shelf):
    """The portal shuffles the rows on every request. The first real run on GitHub took that for a new file."""
    copies, answers, _ = shelf
    source = copies["property_deals"]
    head, *rows = answers[source.url].splitlines(keepends=True)
    answers[source.url] = b"".join([head, *reversed(rows)])
    assert saturday.run() == "same"


def test_a_refused_file_leaves_everything_as_it_was(shelf):
    deliver(shelf, lambda f: f.rename(columns={"property_value": "value"}))
    before = shelf[0]["property_deals"].path.read_bytes()
    assert saturday.run() == "stopped"
    assert shelf[0]["property_deals"].path.read_bytes() == before
    text = (shelf[2] / "note.md").read_text()
    assert "was refused" in text and "property_value" in text


def test_a_good_file_is_built_and_the_note_names_what_changed(shelf, monkeypatch):
    deliver(shelf, lambda f: f)
    published = shelf[2] / "claims.json"
    old = json.loads(claims.PUBLISHED.read_text())
    published.write_text(json.dumps(old))
    before = old["rows_property"]["display"]
    monkeypatch.setattr(saturday, "PUBLISHED", published)

    def build():
        old["rows_property"]["display"] = "99,999"
        published.write_text(json.dumps(old))

    monkeypatch.setattr("week.build.build", build)
    assert saturday.run() == "new"
    text = (shelf[2] / "note.md").read_text()
    assert "1 published number changed" in text
    assert f"| Rows in the property register | {before} | 99,999 |" in text
    assert "Please look at this" in text  # the real file has silent weeks
