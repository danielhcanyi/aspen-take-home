import sqlite3
from pathlib import Path

from flask import current_app, g

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema.sql"


def _columns(conn, table):
    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}


def _migrate(conn):
    """Bring databases created by earlier versions up to date."""
    visit_cols = _columns(conn, "fct_visit")
    if "visit_date" in visit_cols and "visit_datetime" not in visit_cols:
        conn.execute("ALTER TABLE fct_visit RENAME COLUMN visit_date TO visit_datetime")
    if "medication_price" not in _columns(conn, "fct_visit_medication"):
        conn.execute("ALTER TABLE fct_visit_medication ADD COLUMN medication_price NUMERIC")
    for col in ("hsg_medication_subsidy_rate_sdl", "hsg_medication_subsidy_rate_maf"):
        if col not in _columns(conn, "fct_bill"):
            conn.execute(f"ALTER TABLE fct_bill ADD COLUMN {col} NUMERIC")


def init_db(path):
    """Create the sqlite tables if they do not exist."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    with conn:
        conn.executescript(SCHEMA_PATH.read_text())
        _migrate(conn)
    conn.close()


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()
