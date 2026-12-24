"""Hand the results to the site, the report and the workbook."""

import gzip
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from . import faults
from .claims import publish
from .paths import PARQUET, SITE_DATA, SITE_PUBLIC, SNAPSHOT
from .warehouse import Warehouse

# Tables that travel to the browser, so a visitor can run any claim again.
TABLES = [
    "CLEAN.DEALS",
    "CLEAN.PRICES",
    "CLEAN.REGISTER_WEEKS",
    "CLEAN.LICENCE_DAYS",
    "CLEAN.CUSTOMER_DAYS",
    "CLEAN.EMAIL_CELLS",
    "CLEAN.ROW_LEDGER",
    "MART.SUNDAY_BACKTEST",
    "MART.SUNDAY_CALLS",
    "MART.SUNDAY_SEGMENTS",
    "MART.EMAIL_GROUPS",
    "MART.EMAIL_EFFECTS",
    "MART.EMAIL_PLANS",
    "MART.FALSE_ALARMS",
    "MART.PRICE_TEST",
    "MART.RAMADAN_WEEKS",
    "MART.RAMADAN_DAYS",
    "MART.RAMADAN_CONTEST",
    "MART.MARKET_MONTHS",
    "MART.RECONCILIATION",
    "MART.LAND_COMPARED",
    "MART.LAND_QUARTERS",
    "MART.LAND_INDEX",
    "MART.MUNICIPALITIES",
    "MART.WATCH_LIST",
]
DAYS_ONLY = {"day", "sunday", "registered_on", "week_start", "month", "quarter", "first_day", "last_day", "last_order"}


def tidy(frame: pd.DataFrame) -> pd.DataFrame:
    """Dates as dates and whole numbers as whole numbers, whatever the connector made of them."""
    out = frame.copy()
    for name in out.columns:
        if name in DAYS_ONLY:
            out[name] = pd.to_datetime(out[name]).dt.date
        elif (
            pd.api.types.is_float_dtype(out[name])
            and out[name].notna().all()
            and np.array_equal(out[name], np.round(out[name]))
            and out[name].abs().max() < 2**53
        ):
            out[name] = out[name].astype("int64")
    return out


def steady(values: pd.Series) -> pd.Series:
    """Ten significant digits. The ones after that depend on the order in which a computer adds up, and would change every week."""
    x = values.to_numpy(float)
    size = np.floor(np.log10(np.abs(np.where((x == 0) | ~np.isfinite(x), 1, x))))
    scale = 10.0 ** (9 - size)
    return pd.Series(np.where(np.isfinite(x), np.round(x * scale) / scale, x), index=values.index)


def write_tables(warehouse: Warehouse) -> dict[str, dict]:
    """Each table twice: as Parquet for other warehouses and reports, and as gzipped Arrow for the browser.

    DuckDB in the browser reads Arrow by itself. For Parquet it would fetch an extension from another domain, and the site allows none.
    """
    PARQUET.mkdir(parents=True, exist_ok=True)
    SITE_PUBLIC.mkdir(parents=True, exist_ok=True)
    listing = {}
    for table in TABLES:
        name = table.lower()
        frame = tidy(warehouse.frame(f"SELECT * FROM {table}"))
        for column in frame.select_dtypes("float"):
            frame[column] = steady(frame[column])
        frame = frame.sort_values(list(frame.columns), ignore_index=True)  # the same rows always make the same file
        arrow = pa.Table.from_pandas(frame, preserve_index=False).replace_schema_metadata(None)
        pq.write_table(arrow, PARQUET / f"{name}.parquet", compression="zstd")
        stream = io.BytesIO()
        with pa.ipc.new_stream(stream, arrow.schema) as writer:
            writer.write_table(arrow)
        file = SITE_PUBLIC / f"{name}.arrow.gz"
        if not file.exists() or gzip.decompress(file.read_bytes()) != stream.getvalue():  # another computer packs the same rows differently
            file.write_bytes(gzip.compress(stream.getvalue(), 9, mtime=0))
        listing[name] = {"file": file.name, "rows": arrow.num_rows, "bytes": file.stat().st_size}
    return listing


def write_json(path: Path, content) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, separators=(",", ":"), default=plain) + "\n")


def plain(value):
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    return str(value)


def rounded(content, digits: int = 8):
    """Eight significant digits: small files, and never a pound away from the published number."""
    if isinstance(content, dict):
        return {k: rounded(v, digits) for k, v in content.items()}
    if isinstance(content, list):
        return [rounded(v, digits) for v in content]
    if isinstance(content, float | np.floating):
        if not np.isfinite(content):
            return None
        if float(content).is_integer():
            return int(content)
        return float(f"{content:.{digits}g}")
    return content


def comparables(warehouse: Warehouse, tuesday: dict) -> dict:
    """What the price check needs: the newest deals of every district and kind, as small lists of numbers."""
    names = warehouse.frame("SELECT DISTRICT, MAX(DISTRICT_AR) AS ARABIC FROM CLEAN.DEALS WHERE DISTRICT IS NOT NULL GROUP BY DISTRICT").set_index("district")[
        "arabic"
    ]
    prices = warehouse.frame("SELECT * FROM CLEAN.PRICES ORDER BY REGISTERED_ON, PRICE_ID")
    prices["day"] = (pd.to_datetime(prices["registered_on"]) - pd.Timestamp("2020-07-01")).dt.days
    look_back = {k["kind"]: k["look_back"] for k in tuesday["kinds"]}
    districts = {}
    for (district, kind), part in prices.groupby(["district", "kind"]):
        if len(part) < 8:
            continue
        newest = part.tail(look_back[kind])
        entry = districts.setdefault(district, {"arabic": names.get(district), "municipality": part["municipality"].mode()[0], "deals": {}})
        entry["deals"][kind] = [
            [int(d), round(float(a)), round(float(q))] for d, a, q in zip(newest["day"], newest["area_m2"], newest["qar_per_m2"], strict=True)
        ]
    return {"day_zero": "2020-07-01", "today": int(prices["day"].max()) + 1, "kinds": tuesday["kinds"], "districts": districts}


def outlines(width: int = 420) -> dict:
    """The eight municipalities as ready-made shapes for a small map, north up."""
    shapes = json.loads(gzip.decompress((SNAPSHOT / "municipalities.geojson.gz").read_bytes()))["features"]
    names = {"Al Sheehaniya": "Al Shahniya"}
    rings = {}
    for shape in shapes:
        geometry = shape["geometry"]
        polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        name = names.get(shape["properties"]["shapeName"], shape["properties"]["shapeName"])
        rings[name] = [np.array(p[0]) for p in polygons]
    every = np.vstack([r for group in rings.values() for r in group])
    squeeze = np.cos(np.radians(every[:, 1].mean()))
    left, top = every[:, 0].min() * squeeze, every[:, 1].max()
    scale = width / (every[:, 0].max() * squeeze - left)
    height = (top - every[:, 1].min()) * scale
    out = {}
    for name, group in rings.items():
        largest = max(len(r) for r in group)
        kept = [r for r in group if len(r) > max(12, largest * 0.04)]
        points = [np.column_stack([(r[:, 0] * squeeze - left) * scale, (top - r[:, 1]) * scale]) for r in kept]
        path = "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in thin(p)) + "Z" for p in points)
        biggest = max(points, key=len)
        out[name] = {"path": path, "x": round(float(biggest[:, 0].mean()), 1), "y": round(float(biggest[:, 1].mean()), 1)}
    return {"width": width, "height": round(height), "shapes": out}


def thin(points: np.ndarray, step: float = 1.4) -> np.ndarray:
    """Drop points that sit closer than a pixel and a half to the one before."""
    kept = [points[0]]
    for point in points[1:]:
        if np.hypot(*(point - kept[-1])) >= step:
            kept.append(point)
    return np.array(kept)


def export(warehouse: Warehouse, results: dict) -> None:
    published = publish(warehouse)
    tables = write_tables(warehouse)
    sunday = dict(results["sunday"])
    calls = pd.DataFrame(sunday.pop("calls"))
    by_sunday = {day: rounded(part.drop(columns="sunday").to_dict("records"), 4) for day, part in calls.groupby("sunday")}
    write_json(SITE_PUBLIC / "calls.json", by_sunday)
    write_json(SITE_PUBLIC / "prices.json", comparables(warehouse, results["tuesday"]))
    for name, content in {
        "sunday": sunday,
        "monday": results["monday"],
        "tuesday": results["tuesday"],
        "wednesday": results["wednesday"],
        "thursday": results["thursday"],
    }.items():
        write_json(SITE_DATA / f"{name}.json", rounded(content))
    write_json(SITE_DATA / "map.json", outlines())
    write_json(SITE_DATA / "tables.json", {"tables": tables, "ledger": results["ledger"], "rows": results["rows"]})
    faults.write()
    size = sum(t["bytes"] for t in tables.values())
    print(f"published {len(published)} numbers and {len(tables)} tables ({size / 1e6:.1f} MB)")
