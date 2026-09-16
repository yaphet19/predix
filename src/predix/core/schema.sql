-- Every collected row carries collected_at so features can be built point-in-time.
CREATE TABLE IF NOT EXISTS source_health (
    source TEXT, checked_at TIMESTAMP, ok BOOLEAN, status_code INTEGER, latency_ms DOUBLE, error TEXT
);
CREATE TABLE IF NOT EXISTS signals (
    signal_id TEXT, module TEXT, chain TEXT, symbol TEXT, address TEXT, action TEXT,
    confidence DOUBLE, reasons TEXT, max_position_pct DOUBLE, invalidation TEXT,
    zero_risk_line TEXT, model_version TEXT, created_at TIMESTAMP, expires_at TIMESTAMP
);
CREATE TABLE IF NOT EXISTS safety_checks (
    chain TEXT, address TEXT, symbol TEXT, verdict TEXT, score DOUBLE, reasons TEXT,
    facts JSON, checked_at TIMESTAMP
);
CREATE TABLE IF NOT EXISTS paper_trades (
    trade_id TEXT, module TEXT, symbol TEXT, chain TEXT, side TEXT, qty DOUBLE,
    entry_price DOUBLE, entry_time TIMESTAMP, exit_price DOUBLE, exit_time TIMESTAMP,
    fees_usd DOUBLE, slippage_usd DOUBLE, pnl_usd DOUBLE, exit_reason TEXT, signal_id TEXT
);
CREATE TABLE IF NOT EXISTS paper_equity (
    ts TIMESTAMP, strategy TEXT, equity DOUBLE
);
CREATE TABLE IF NOT EXISTS model_metrics (
    model_version TEXT, module TEXT, fold_end TIMESTAMP, metric TEXT, value DOUBLE, computed_at TIMESTAMP
);
CREATE TABLE IF NOT EXISTS predictions (
    module TEXT, symbol TEXT, as_of TIMESTAMP, prob DOUBLE, label INTEGER, model_version TEXT
);
CREATE TABLE IF NOT EXISTS alerts (
    alert_id TEXT, level TEXT, title TEXT, body TEXT, created_at TIMESTAMP, acknowledged BOOLEAN DEFAULT FALSE
);
