"""Cost model. Pessimistic by design (docs/02_RESEARCH_DESIGN.md §5)."""
from __future__ import annotations

from ..core.config import settings


def dex_round_trip_cost_pct(trade_usd: float, liquidity_usd: float) -> float:
    """Fee + constant-product price impact each way + MEV/latency penalty. Returns percent of trade size."""
    c = settings()["costs"]
    if liquidity_usd <= 0:
        return 100.0
    half = liquidity_usd / 2
    impact = trade_usd / (half + trade_usd) * 100          # one-way price impact %
    return 2 * (c["dex_fee_pct"] + impact) + c["mev_latency_penalty_pct"]


def cex_round_trip_cost_pct() -> float:
    return 2 * settings()["costs"]["cex_taker_fee_pct"]
