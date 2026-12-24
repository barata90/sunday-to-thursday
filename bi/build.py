"""One definition of every key figure, written out for the tools that people use.

python -m bi.build            all of them
python -m bi.build looker     only one: nusabi, power-bi, tableau or looker
"""

import json
import shutil
import sys

import pyarrow as pa
import pyarrow.parquet as pq

from nusabi import report as nusabi
from week.paths import ROOT, SITE_DATA

from . import looker, power_bi, tableau
from .kpis import catalogue, dax, lookml, sql

PUBLISHED = ROOT / "site" / "public" / "bi"


def publish_tables(r: nusabi.Report) -> None:
    """The tables of the model as Parquet files on the site, where Power BI reads them."""
    shutil.rmtree(PUBLISHED, ignore_errors=True)
    PUBLISHED.mkdir(parents=True)
    for name, frame in r.frames.items():
        pq.write_table(
            pa.Table.from_pandas(frame, preserve_index=False).replace_schema_metadata(None), PUBLISHED / f"{power_bi.slug(name)}.parquet", compression="snappy"
        )


def main(only: list[str]) -> None:
    tables, kpis = catalogue()
    r = nusabi.Report()
    nusabi.tables(r)
    nusabi.measures(r)
    nusabi.pages(r)
    if not only or "nusabi" in only:
        nusabi.main()
    if not only or "power-bi" in only:
        publish_tables(r)
        power_bi.write(r)
    if not only or "tableau" in only:
        tableau.write(tables, kpis, r.frames)
    if not only or "looker" in only:
        looker.write(tables, kpis)
    listed = [
        {
            "id": k.id,
            "name": k.name,
            "team": k.team,
            "about": k.about,
            "decision": k.decision,
            "sql": sql(k),
            "dax": dax(k),
            "tableau": tableau.tableau(k),
            "lookml": lookml(k),
        }
        for k in kpis.values()
    ]
    (SITE_DATA / "kpis.json").write_text(json.dumps(listed, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(kpis)} key figures written for {', '.join(only or ['nusabi', 'power-bi', 'tableau', 'looker'])}")


if __name__ == "__main__":
    main(sys.argv[1:])
