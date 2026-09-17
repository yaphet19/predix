from datetime import datetime, timezone

import pandas as pd

from predix.core import db


def test_schema_and_roundtrip(tmp_path):
    p = tmp_path / "t.duckdb"
    n = db.insert_df("source_health", pd.DataFrame([dict(source="x", checked_at=datetime.now(timezone.utc), ok=True,
                                                          status_code=200, latency_ms=12.5, error=None)]), p)
    assert n == 1
    out = db.query("SELECT source, ok FROM source_health", path=p)
    assert out.iloc[0]["source"] == "x" and bool(out.iloc[0]["ok"])


def test_read_only_on_missing_file_creates_schema(tmp_path):
    out = db.query("SELECT COUNT(*) AS n FROM signals", path=tmp_path / "new.duckdb")
    assert int(out.iloc[0]["n"]) == 0
