"""One definition per key figure, checked in every language it is written in.

SQL and LookML run on the warehouse, the Tableau formulas run on the extract inside the packaged workbook. The DAX runs in the
NusaBI report, which site/tests/live.spec.ts opens in a browser. All have to give the number that the site publishes.
"""

import functools
import json
import re
import urllib.request
import zipfile
from pathlib import Path

import lkml
import pyarrow.parquet as pq
import pytest
from lxml import etree

from bi.kpis import catalogue, dax, sql
from week.paths import ROOT, SITE_DATA

TABLES, KPIS = catalogue()
CLAIMS = json.loads((SITE_DATA / "claims.json").read_text())
POWER_BI, TABLEAU, LOOKER = ROOT / "bi" / "power-bi", ROOT / "bi" / "tableau", ROOT / "bi" / "looker"
every_kpi = pytest.mark.parametrize("kpi", KPIS.values(), ids=KPIS)


def published(kpi) -> float:
    return CLAIMS[kpi.id]["value"] * kpi.per


@every_kpi
def test_sql_gives_the_published_number(warehouse, kpi):
    assert float(warehouse.value(sql(kpi))) == pytest.approx(published(kpi), rel=1e-5)


# ---------------------------------------------------------------- Looker


@functools.cache
def views() -> dict[str, dict]:
    found = {}
    for path in (LOOKER / "views").glob("*.lkml"):
        (view,) = lkml.load(path.read_text())["views"]
        found[view["name"]] = view
    return found


@every_kpi
def test_lookml_gives_the_published_number(warehouse, kpi):
    (view,) = [v for v in views().values() if any(m["name"] == kpi.id for m in v["measures"])]
    dimensions = {d["name"]: d["sql"].strip() for d in view["dimensions"]}
    (measure,) = [m for m in view["measures"] if m["name"] == kpi.id]
    query = re.sub(r"\$\{(\w+)\}", lambda m: m[0] if m[1] == "TABLE" else dimensions[m[1]], measure["sql"]).replace("${TABLE}", "t")
    assert float(warehouse.value(f"SELECT {query} FROM {view['sql_table_name'].strip()} AS t")) == pytest.approx(published(kpi), rel=1e-5)


def test_looker_model_and_dashboard_name_real_fields():
    model = lkml.load((LOOKER / "models" / "week.model.lkml").read_text())
    assert {e["name"] for e in model["explores"]} == set(views())
    fields = set(re.findall(r"fields: \[(\w+)\.(\w+)\]", (LOOKER / "dashboards" / "the_week.dashboard.lookml").read_text()))
    assert len(fields) == len(KPIS)
    for view, field in fields:
        assert field in {m["name"] for m in views()[view]["measures"]}


# ---------------------------------------------------------------- Tableau


def to_hyper(formula: str) -> str:
    """The few functions of Tableau's language that the key figures use, in the SQL of its extract engine."""
    text = re.sub(r'"([^"]*)"', lambda m: "'" + m[1].replace("'", "''") + "'", formula)
    text = re.sub(r"\[([^\]]+)\]", r'"\1"', text)
    text = re.sub(r"\bIF (.+?) THEN (.+?) END\b", r"CASE WHEN \1 THEN \2 END", text)
    text = re.sub(r'\bYEAR\(("[^"]+")\)', r"EXTRACT(YEAR FROM \1)", text)
    text = re.sub(r"\bMEDIAN\((CASE .+? END|\"[^\"]+\")\)", r"PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY \1)", text)
    # Tableau divides whole numbers as decimals. Text and field names stay as they are.
    return re.sub(r"""('[^']*(?:''[^']*)*'|"[^"]*")|(?<![\w.])(\d+)(?![\w.])""", lambda m: m[1] or f"{m[2]}::DOUBLE PRECISION", text)


@pytest.fixture(scope="module")
def extract(tmp_path_factory):
    hyper = pytest.importorskip("tableauhyperapi")
    folder = tmp_path_factory.mktemp("tableau")
    with zipfile.ZipFile(TABLEAU / "week.twbx") as package:
        package.extractall(folder)
    with (
        hyper.HyperProcess(hyper.Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU, parameters={"log_config": ""}) as process,
        hyper.Connection(process.endpoint, folder / "Data" / "week.hyper") as connection,
    ):
        yield connection, etree.parse(folder / "week.twb")


@every_kpi
def test_tableau_gives_the_published_number(extract, kpi):
    connection, workbook = extract
    (field,) = workbook.xpath(f"/workbook/datasources/datasource/column[@name='[Calculation_{kpi.id}]']")
    table = field.getparent().get("caption")
    value = connection.execute_scalar_query(f'SELECT {to_hyper(field.find("calculation").get("formula"))} FROM "Extract"."{table}"')
    assert float(value) == pytest.approx(published(kpi), rel=1e-5)


def test_tableau_dashboard_shows_every_sheet(extract):
    workbook = extract[1]
    sheets = workbook.xpath("/workbook/worksheets/worksheet/@name")
    assert set(sheets) == set(workbook.xpath("//dashboard//zone/@name")) == set(workbook.xpath("//viewpoint/@name"))
    assert {k.name for k in KPIS.values()} <= set(sheets)


@pytest.mark.online
def test_tableau_workbook_matches_the_schema_of_tableau(tmp_path):
    address = "https://raw.githubusercontent.com/tableau/tableau-document-schemas/main/schemas/2026_1/twb_2026.1.0.xsd"
    with urllib.request.urlopen(address, timeout=60) as answer:  # noqa: S310
        text = answer.read()
    # The schema leaves two other namespaces open without saying where they are defined, so the few names it uses are declared here.
    xs = "http://www.w3.org/2001/XMLSchema"
    open_ends = {
        "http://www.tableausoftware.com/xml/user": '<xs:attributeGroup name="UserAttributes-AG"><xs:anyAttribute namespace="##any" processContents="lax"/></xs:attributeGroup>',
        "http://www.w3.org/XML/1998/namespace": '<xs:attribute name="base" type="xs:anyURI"/>',
    }
    schema = etree.fromstring(text)
    for i, node in enumerate(schema.findall(f"{{{xs}}}import")):
        stub = tmp_path / f"{i}.xsd"
        stub.write_text(f'<xs:schema xmlns:xs="{xs}" targetNamespace="{node.get("namespace")}">{open_ends[node.get("namespace")]}</xs:schema>')
        node.set("schemaLocation", stub.as_uri())
    etree.XMLSchema(schema).assertValid(etree.parse(TABLEAU / "week.twb"))


# ---------------------------------------------------------------- Power BI


def json_files() -> list[Path]:
    return [p for p in POWER_BI.rglob("*") if p.is_file() and (p.suffix in (".json", ".pbip", ".pbir", ".pbism") or p.name == ".platform")]


@functools.cache
def tmdl() -> dict[str, str]:
    return {p.stem: p.read_text() for p in (POWER_BI / "Week.SemanticModel" / "definition" / "tables").glob("*.tmdl")}


def names(text: str, kind: str) -> set[str]:
    return {n.strip("'").replace("''", "'") for n in re.findall(rf"^\t{kind} ('(?:[^']|'')+'|\S+)", text, flags=re.M)}


def test_power_bi_and_nusabi_share_the_same_dax():
    report = json.loads((ROOT / "site" / "public" / "report" / "data" / "week.nusabi.json").read_text())
    shared = {m["name"]: m["expression"] for m in report["model"]["measures"]}
    for kpi in KPIS.values():
        assert shared[kpi.name] == dax(kpi)
        assert f"= {dax(kpi)}\n" in tmdl()[kpi.table.name]


def test_power_bi_columns_exist_in_the_published_files():
    for table, text in tmdl().items():
        file = "".join(c if c.isalnum() else "_" for c in table.lower()) + ".parquet"
        assert f'RelativePath = "{file}"' in text
        assert names(text, "column") == set(pq.read_schema(ROOT / "site" / "public" / "bi" / file).names)


def test_power_bi_visuals_use_fields_that_exist():
    known = {f"{t}.{n}" for t, text in tmdl().items() for kind in ("column", "measure") for n in names(text, kind)}
    used = {q for p in POWER_BI.rglob("visual.json") for q in re.findall(r'"queryRef": "([^"]+)"', p.read_text())}
    assert len(used) > 60 and used <= known, used - known


def test_power_bi_visuals_do_not_overlap():
    for page in (POWER_BI / "Week.Report" / "definition" / "pages").iterdir():
        if page.is_dir():
            boxes = [json.loads(p.read_text())["position"] for p in page.rglob("visual.json")]
            size = json.loads((page / "page.json").read_text())
            for i, a in enumerate(boxes):
                assert a["x"] + a["width"] <= size["width"] and a["y"] + a["height"] <= size["height"]
                for b in boxes[i + 1 :]:
                    assert a["x"] + a["width"] <= b["x"] or b["x"] + b["width"] <= a["x"] or a["y"] + a["height"] <= b["y"] or b["y"] + b["height"] <= a["y"]


@pytest.mark.online
def test_power_bi_files_match_the_schemas_of_microsoft():
    from jsonschema import Draft7Validator
    from referencing import Registry, Resource
    from referencing.jsonschema import DRAFT7

    @functools.cache
    def fetch(url: str) -> dict:
        with urllib.request.urlopen(url.split("#")[0], timeout=60) as answer:  # noqa: S310
            return json.loads(answer.read().decode("utf-8-sig"))

    registry = Registry(retrieve=lambda uri: Resource.from_contents(fetch(uri), default_specification=DRAFT7))
    validators, checked = {}, 0
    for path in json_files():
        content = json.loads(path.read_text())
        if "$schema" in content:
            validator = validators.setdefault(content["$schema"], Draft7Validator({"$ref": content["$schema"]}, registry=registry))
            assert not [f"{path}: {e.message[:200]}" for e in validator.iter_errors(content)]
            checked += 1
    assert checked > 60
