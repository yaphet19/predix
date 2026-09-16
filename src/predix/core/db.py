"""DuckDB access.

Rules that keep the collector, the dashboard and one-off commands from tripping over each other:
  * One connection *mode* per process (always read-write) — DuckDB refuses mixed read-only/read-write
    connections to the same file inside one process.
  * Connections are short-lived and serialized by a process-wide lock, so threads never hold two at once.
  * Across processes DuckDB allows one writer at a time; we retry briefly on the file lock.
"""
from __future__ import annotations

import threading
import time
from pathlib import Path

import duckdb
import pandas as pd

from .config import DATA_DIR

SCHEMA = Path(__file__).with_name("schema.sql")
_LOCK = threading.RLock()
_SCHEMA_DONE: set[str] = set()


def _open(path: Path) -> duckdb.DuckDBPyConnection:
    deadline = time.monotonic() + 30
    while True:
        try:
            return duckdb.connect(str(path))
        except (duckdb.IOException, duckdb.ConnectionException) as e:
            msg = str(e).lower()
            if ("lock" not in msg and "different configuration" not in msg) or time.monotonic() > deadline:
                raise
            time.sleep(0.2)


def connect(path: Path | None = None, read_only: bool = False) -> duckdb.DuckDBPyConnection:
    """Returns a connection; caller must close() it. `read_only` is accepted for API compatibility and ignored."""
    path = path or DATA_DIR / "predix.duckdb"
    path.parent.mkdir(parents=True, exist_ok=True)
    _LOCK.acquire()
    try:
        con = _open(path)
        if str(path) not in _SCHEMA_DONE:
            con.execute(SCHEMA.read_text())
            _SCHEMA_DONE.add(str(path))
        return _Guarded(con)
    except Exception:
        _LOCK.release()
        raise


class _Guarded:
    """Thin wrapper that releases the process lock on close()."""

    def __init__(self, con):
        self._con, self._open = con, True

    def __getattr__(self, name):
        return getattr(self._con, name)

    def execute(self, *a, **k):
        self._con.execute(*a, **k)
        return self            # DuckDB returns the connection from execute(); keep the guard in the chain

    def register(self, *a, **k):
        self._con.register(*a, **k)
        return self

    def close(self):
        if self._open:
            self._open = False
            try:
                self._con.close()
            finally:
                _LOCK.release()

    def __del__(self):
        if getattr(self, "_open", False):
            self.close()


def query(sql: str, params: list | None = None, path: Path | None = None) -> pd.DataFrame:
    con = connect(path)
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
