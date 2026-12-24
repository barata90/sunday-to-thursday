"""The Saturday run without a cloud account: the steps of the state machine in aws/, one after the other. GitHub starts it.

It writes a note for the person who decides, and tells GitHub how it ended: `same`, `stopped` or `new`.
"""

import gzip
import json
import os
import tempfile
from datetime import date
from pathlib import Path

from . import quality
from .claims import PUBLISHED, changes
from .paths import ROOT
from .sources import SOURCES, download, fetch_all

WEEKLY = ("property_deals", "licences")
NOTE = ROOT / "data" / "build" / "saturday.md"


def fresh_files() -> dict[str, bytes]:
    """Only the files that are different from the ones in the repository."""
    today = {name: download(SOURCES[name].url) for name in WEEKLY}
    return {name: body for name, body in today.items() if body != gzip.decompress(SOURCES[name].path.read_bytes())}


def inspect(files: dict[str, bytes]) -> list[quality.Finding]:
    if "property_deals" not in files:
        return []
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "new.csv.gz"
        path.write_bytes(gzip.compress(files["property_deals"]))
        return quality.inspect(quality.read(path), quality.read(SOURCES["property_deals"].path))


def note(state: str, findings: list[quality.Finding], moved: list[tuple[str, str, str]]) -> str:
    day = date.today().isoformat()
    if state == "same":
        return f"Week of {day}: nothing new\n"
    if state == "stopped":
        head = [f"Week of {day}: the new file was refused", "", "Nothing was changed. The runbook says what to do: docs/runbook.md", ""]
    else:
        count = f"{len(moved)} published number{'s' if len(moved) != 1 else ''} changed" if moved else "no published number changed"
        head = [f"Week of {day}: {count}", ""]
        if moved:
            head += ["| Number | Before | Now |", "| --- | --- | --- |", *(f"| {label} | {before} | {now} |" for label, before, now in moved), ""]
            head += [
                "The numbers were worked out by the pipeline. The sentences around them were written by a person, so please read them again before you merge.",
                "",
            ]
    if findings:
        head += ["Please look at this:", "", *(f"* {f.message}" for f in findings), ""]
    return "\n".join(head)


def run() -> str:
    files = fresh_files()
    findings = inspect(files)
    moved: list[tuple[str, str, str]] = []
    if not files:
        state = "same"
    elif not quality.may_build(findings):
        state = "stopped"
    else:
        from .build import build

        state, before = "new", json.loads(PUBLISHED.read_text())
        for name, body in files.items():
            SOURCES[name].path.write_bytes(gzip.compress(body, mtime=0))
        fetch_all()  # brings the manifest up to date
        build()
        moved = changes(before, json.loads(PUBLISHED.read_text()))
    NOTE.parent.mkdir(parents=True, exist_ok=True)
    NOTE.write_text(note(state, findings, moved))
    if "GITHUB_OUTPUT" in os.environ:
        with Path(os.environ["GITHUB_OUTPUT"]).open("a") as out:
            out.write(f"state={state}\n")
    print(NOTE.read_text())
    return state
