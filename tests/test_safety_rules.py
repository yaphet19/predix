from predix.safety.checks import verdict

CFG = {"safety_fail_if": {"honeypot": True, "sell_tax_pct_gt": 10, "mint_or_freeze_authority": True,
                          "top10_holders_pct_gt": 60, "single_wallet_pct_gt_with_unlocked_lp": 50}}

CLEAN = dict(sources=["goplus", "rugcheck"], honeypot=False, sell_tax_pct=0, mintable=False, freezable=False,
             top10_pct=22.0, top1_pct=4.0, lp_locked_pct=100.0, liquidity_usd=250_000, holder_count=5000,
             open_source=True, owner_renounced=True)


def test_clean_token_passes():
    v = verdict(CLEAN, CFG)
    assert v.verdict == "PASS" and v.score >= 90 and not v.fails


def test_honeypot_fails_regardless_of_everything_else():
    v = verdict({**CLEAN, "honeypot": True}, CFG)
    assert v.verdict == "FAIL" and v.score == 0 and "Honeypot" in v.fails[0]


def test_mint_authority_fails():
    assert verdict({**CLEAN, "mint_authority_present": True}, CFG).verdict == "FAIL"


def test_high_sell_tax_fails_but_moderate_warns():
    assert verdict({**CLEAN, "sell_tax_pct": 15}, CFG).verdict == "FAIL"
    v = verdict({**CLEAN, "sell_tax_pct": 5}, CFG)
    assert v.verdict == "WARN" and v.score < 100


def test_concentration_thresholds():
    assert verdict({**CLEAN, "top10_pct": 65}, CFG).verdict == "FAIL"
    assert verdict({**CLEAN, "top10_pct": 45}, CFG).verdict == "WARN"


def test_whale_with_unlocked_lp_fails_but_locked_lp_does_not():
    assert verdict({**CLEAN, "top1_pct": 55, "lp_locked_pct": 0}, CFG).verdict == "FAIL"
    assert verdict({**CLEAN, "top1_pct": 55, "lp_locked_pct": 100}, CFG).verdict != "FAIL"


def test_thin_liquidity_fails():
    assert verdict({**CLEAN, "liquidity_usd": 5_000}, CFG).verdict == "FAIL"


def test_no_sources_is_fail_not_pass():
    assert verdict({"sources": []}, CFG).verdict == "FAIL"


def test_unknown_lp_status_is_flagged_not_ignored():
    v = verdict({**CLEAN, "lp_locked_pct": None}, CFG)
    assert any("lock" in u.lower() for u in v.unknown)


# --- RugCheck LP lock extraction -------------------------------------------------------------------

def _mkt(kind: str, pct, base_usd):
    return {"marketType": kind, "lp": {"lpLockedPct": pct, "baseUSD": base_usd}}


def test_lp_locked_reads_the_nested_field_and_weights_by_market_depth():
    from predix.safety.checks import _rugcheck_lp_locked_pct
    # the real shape: a fully locked bonding curve plus a thin unlocked pool beside it
    rc = {"markets": [_mkt("pump_fun", 100, 64585.0), _mkt("meteora_damm_v2", 0, 421.7)]}
    assert round(_rugcheck_lp_locked_pct(rc), 1) == 99.4       # not 100: the thin pool is still unlocked
    # a token whose liquidity is genuinely split stays well below the 50% gate
    assert round(_rugcheck_lp_locked_pct({"markets": [_mkt("a", 100, 10.0), _mkt("b", 0, 90.0)]}), 1) == 10.0


def test_lp_locked_falls_back_when_the_api_omits_pieces():
    from predix.safety.checks import _rugcheck_lp_locked_pct
    assert _rugcheck_lp_locked_pct({"markets": []}) is None
    assert _rugcheck_lp_locked_pct({"markets": [{"marketType": "x", "lp": {}}]}) is None
    # no USD weights available -> best readable market
    assert _rugcheck_lp_locked_pct({"markets": [_mkt("a", 30, 0), _mkt("b", 80, 0)]}) == 80
    # older payloads put the percentage on the market itself, or only at the top level
    assert _rugcheck_lp_locked_pct({"markets": [{"lpLockedPct": 55, "lp": {"baseUSD": 100.0}}]}) == 55
    assert _rugcheck_lp_locked_pct({"lpLockedPct": 42}) == 42


def test_bonding_curve_share_separates_locked_by_construction_from_locked_by_choice():
    from predix.safety.checks import _rugcheck_bonding_curve_share, _rugcheck_lp_locked_pct
    # A pump.fun curve reports 100% locked because nobody *can* pull it, not because anyone chose not to.
    curve_only = {"markets": [{"marketType": "pump_fun", "lp": {"lpLockedPct": 100, "baseUSD": 80000.0}}]}
    assert _rugcheck_lp_locked_pct(curve_only) == 100
    assert _rugcheck_bonding_curve_share(curve_only) == 100.0
    # A real locked pool looks identical on lock alone, and is told apart only by this second number.
    real_pool = {"markets": [{"marketType": "raydium", "lp": {"lpLockedPct": 100, "baseUSD": 80000.0}}]}
    assert _rugcheck_lp_locked_pct(real_pool) == 100
    assert _rugcheck_bonding_curve_share(real_pool) == 0.0
    mixed = {"markets": [{"marketType": "pump_fun", "lp": {"lpLockedPct": 100, "baseUSD": 75000.0}},
                         {"marketType": "meteora_damm_v2", "lp": {"lpLockedPct": 100, "baseUSD": 25000.0}}]}
    assert _rugcheck_bonding_curve_share(mixed) == 75.0
    assert _rugcheck_bonding_curve_share({"markets": []}) is None
