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
