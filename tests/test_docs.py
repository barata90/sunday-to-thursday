"""The documents say what is true today: links lead somewhere, every column is described, and every amount is a published one."""

import json
import re
from pathlib import Path

import pytest

from week.export import TABLES
from week.paths import ROOT
from week.quality import RULES

from .test_site import typescript

SKIP = {"node_modules", ".venv", ".next", "build", "raw", ".pytest_cache", "cdk.out"}
DOCUMENTS = [p for p in ROOT.rglob("*.md") if not SKIP & set(p.parts)]
by_name = pytest.mark.parametrize("document", DOCUMENTS, ids=lambda p: str(p.relative_to(ROOT)))

# Amounts that belong to a method or a setting, and not to the results
EVERYWHERE = {"95%"}  # the usual width of a range
KNOWN = {
    "bi/README.md": {"QAR 0.4 billion"},  # what a mistake was worth before it was corrected
    "docs/decisions.md": {"80%"},
    "docs/methods/sunday.md": {"40%"},
    "docs/methods/monday.md": {"5%", "80%"},
    "docs/methods/thursday.md": {"5%"},
}


@by_name
def test_links_between_documents_lead_somewhere(document: Path):
    links = re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)", document.read_text())
    assert [link for link in links if not (document.parent / link).exists()] == []


def test_the_dictionary_describes_every_column(warehouse):
    text = (ROOT / "docs" / "data-dictionary.md").read_text()
    parts = re.split(r"^## (\S+)$", text, flags=re.M)[1:]
    described = {name: set(re.findall(r"^\| `(\w+)`", body, re.M)) for name, body in zip(parts[::2], parts[1::2], strict=True)}
    actual = {t.lower(): {c.lower() for c in warehouse.frame(f"SELECT * FROM {t} LIMIT 1").columns} for t in TABLES}
    assert described == actual


@by_name
def test_every_amount_in_a_document_is_a_published_number(document: Path):
    """Money and percentages only. The tool on the Saturday page reads the text and names what no query supports."""
    code = "import { checkText } from './src/lib/check-text.ts'; console.log(JSON.stringify(checkText(input).filter((f) => f.verdict === 'unknown').map((f) => f.text)));"
    unknown = {t for t in typescript(code, document.read_text()) if re.search(r"QAR|£|\$|%", t)}
    assert unknown - EVERYWHERE - KNOWN.get(str(document.relative_to(ROOT)), set()) == set()


def test_the_runbook_knows_every_rule_that_stops_the_run():
    text = (ROOT / "docs" / "runbook.md").read_text()
    assert [name for name, level, _ in RULES if level == "stop" and f"`{name}`" not in text] == []


def test_the_reading_list_names_real_queries():
    names = set(re.findall(r"`([a-z0-9_]+)`", (ROOT / "README.md").read_text().split("## Where to look")[0]))
    assert names <= set(json.loads((ROOT / "site" / "src" / "data" / "claims.json").read_text()))
