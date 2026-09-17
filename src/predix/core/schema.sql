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
-- Phase 1: memecoin universe (survivorship-safe: a token never leaves once seen)
CREATE TABLE IF NOT EXISTS tokens (
    chain TEXT, address TEXT, symbol TEXT, name TEXT, first_seen_at TIMESTAMP, first_source TEXT,
    pair_created_at TIMESTAMP, first_liquidity_usd DOUBLE
);
CREATE TABLE IF NOT EXISTS token_snapshots (
    chain TEXT, address TEXT, collected_at TIMESTAMP, price_usd DOUBLE, liquidity_usd DOUBLE, fdv DOUBLE,
    vol_24h DOUBLE, vol_1h DOUBLE, buys_1h INTEGER, sells_1h INTEGER, buys_24h INTEGER, sells_24h INTEGER,
    chg_5m DOUBLE, chg_1h DOUBLE, chg_6h DOUBLE, chg_24h DOUBLE, boosted BOOLEAN, dex TEXT, pair TEXT
);
CREATE TABLE IF NOT EXISTS majors_ohlcv (
    symbol TEXT, ts TIMESTAMP, open DOUBLE, high DOUBLE, low DOUBLE, close DOUBLE, volume DOUBLE,
    source TEXT, collected_at TIMESTAMP
);
CREATE TABLE IF NOT EXISTS majors_metrics (
    symbol TEXT, ts TIMESTAMP, open_interest DOUBLE, oi_value DOUBLE, long_short_ratio DOUBLE,
    top_trader_ls_ratio DOUBLE, taker_buy_sell_ratio DOUBLE, source TEXT, collected_at TIMESTAMP
);
CREATE TABLE IF NOT EXISTS funding (
    symbol TEXT, ts TIMESTAMP, funding_rate DOUBLE, source TEXT, collected_at TIMESTAMP
);
CREATE TABLE IF NOT EXISTS derivatives_live (
    symbol TEXT, collected_at TIMESTAMP, funding_rate DOUBLE, next_funding_rate DOUBLE, oi_ccy DOUBLE, source TEXT
);
CREATE TABLE IF NOT EXISTS fear_greed (
    ts TIMESTAMP, value INTEGER, classification TEXT, collected_at TIMESTAMP
);
CREATE TABLE IF NOT EXISTS paper_positions (
    position_id TEXT, strategy TEXT, module TEXT, symbol TEXT, chain TEXT, address TEXT, qty DOUBLE, entry_price DOUBLE,
    entry_time TIMESTAMP, size_usd DOUBLE, cost_usd DOUBLE, stop_price DOUBLE, target_price DOUBLE, time_stop TIMESTAMP,
    trail_high DOUBLE, tp_taken BOOLEAN, entry_liquidity DOUBLE, signal_id TEXT, closed BOOLEAN DEFAULT FALSE
);
CREATE TABLE IF NOT EXISTS paper_state (
    strategy TEXT, cash DOUBLE, started_at TIMESTAMP, start_capital DOUBLE, updated_at TIMESTAMP
);
-- Solana holder snapshots (Helius RPC), point-in-time; pool/program-owned accounts are separated from wallets
CREATE TABLE IF NOT EXISTS holder_snapshots (
    chain TEXT, address TEXT, collected_at TIMESTAMP, supply DOUBLE, top1_wallet_pct DOUBLE, top10_wallet_pct DOUBLE,
    top20_wallet_pct DOUBLE, pool_pct DOUBLE, n_wallets_gt_1pct INTEGER, n_accounts INTEGER, source TEXT
);
-- Cadence bookkeeping for `predix tick` (stateless runners such as GitHub Actions)
CREATE TABLE IF NOT EXISTS job_runs (
    job TEXT, ran_at TIMESTAMP, result TEXT
);
