"""What every notebook starts with: the tables of the week, one way to ask them, and one look for the charts.

The tables come from the files that the site serves, so a notebook runs right after cloning, without a warehouse.
"""

import gzip
import io
import json
import sys
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd
import pyarrow as pa

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

MAROON, BLUE, OCHRE, GREY, INK, SOFT = "#A31F4B", "#0081A7", "#B9780C", "#B9BFBE", "#000000", "#5A5A5A"

plt.rcParams.update(
    {
        "figure.dpi": 110, "savefig.dpi": 110, "figure.constrained_layout.use": True, "font.size": 13, "axes.titlesize": 14, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.titlepad": 12, "axes.labelsize": 13, "axes.labelcolor": SOFT, "xtick.labelsize": 12, "ytick.labelsize": 12,
        "xtick.color": SOFT, "ytick.color": SOFT, "legend.fontsize": 12, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": GREY, "axes.grid": True, "axes.axisbelow": True, "grid.color": "#E6E6E6", "grid.linewidth": 0.8,
        "axes.prop_cycle": plt.cycler(color=[MAROON, BLUE, OCHRE, GREY]),
    }
)  # fmt: skip
pd.options.display.float_format = "{:,.3f}".format
pd.options.display.max_columns = 20


def _open() -> duckdb.DuckDBPyConnection:
    db = duckdb.connect()
    for file in sorted((ROOT / "site" / "public" / "data").glob("*.arrow.gz")):
        schema, table = file.name.removesuffix(".arrow.gz").split(".")
        rows = pa.ipc.open_stream(io.BytesIO(gzip.decompress(file.read_bytes()))).read_all()
        db.register("incoming", rows)
        db.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        db.execute(f"CREATE TABLE {schema}.{table} AS SELECT * FROM incoming")
        db.unregister("incoming")
    return db


DB = _open()
CLAIMS = json.loads((ROOT / "site" / "src" / "data" / "claims.json").read_text())


def ask(query: str) -> pd.DataFrame:
    """Run SQL on the tables of the week and get a data frame."""
    return DB.execute(query).df()


def agrees(name: str, value: float, tolerance: float = 1e-6) -> None:
    """Compare a number from this notebook with the one the site publishes."""
    published = float(CLAIMS[name]["value"])
    if abs(value - published) > tolerance * max(1.0, abs(published)):
        raise AssertionError(f"{name}: this notebook says {value}, the site says {published}")
    print(f"{name:22} {value:>14,.4f}  the same as on the site ({CLAIMS[name]['display']})")


def label_ends(ax, x, lines: list[tuple[str, float, str]], gap: float) -> None:
    """Write the name of each line at its end, moved apart when two would touch."""
    placed: list[float] = []
    for name, y, color in sorted(lines, key=lambda row: row[1]):
        at = y if not placed else max(y, placed[-1] + gap)
        placed.append(at)
        ax.annotate(name, (x, at), xytext=(8, 0), textcoords="offset points", va="center", color=color, fontsize=12, annotation_clip=False)
