"""DuckDB access. One file, created on first use, schema applied idempotently."""
from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from .config import DATA_DIR

SCHEMA = Path(__file__).with_name("schema.sql")


def _open(path: Path, read_only: bool) -> duckdb.DuckDBPyConnection:
    """DuckDB allows one writer process at a time; connections here are short-lived, so retry briefly on lock."""
    import time
    deadline = time.monotonic() + 20
    while True:
        try:
            return duckdb.connect(str(path), read_only=read_only)
        except duckdb.IOException as e:
            if "lock" not in str(e).lower() or time.monotonic() > deadline:
                raise
            time.sleep(0.25)


def connect(path: Path | None = None, read_only: bool = False) -> duckdb.DuckDBPyConnection:
    path = path or DATA_DIR / "predix.duckdb"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() and read_only:
        _open(path, False).execute(SCHEMA.read_text()).close()
    con = _open(path, read_only)
    if not read_only:
        con.execute(SCHEMA.read_text())
    return con


def query(sql: str, params: list | None = None, path: Path | None = None) -> pd.DataFrame:
    con = connect(path, read_only=True)
    try:
        return con.execute(sql, params or []).df()
    finally:
        con.close()


def insert_df(table: str, df: pd.DataFrame, path: Path | None = None) -> int:
    if df.empty:
        return 0
    con = connect(path)
    try:
        con.register("_df", df)
        con.execute(f"INSERT INTO {table} SELECT * FROM _df")
        return len(df)
    finally:
        con.close()
