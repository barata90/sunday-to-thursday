"""Every folder the project reads from or writes to."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SNAPSHOT = DATA / "snapshot"  # small open files, kept in the repository so every test runs offline
RAW = DATA / "raw"  # large files, downloaded again from the publisher and never committed
BUILD = DATA / "build"  # everything the pipeline produces
SQL = ROOT / "sql"
SITE_DATA = ROOT / "site" / "src" / "data"
SITE_PUBLIC = ROOT / "site" / "public" / "data"
