from predix.connectors import helius


def test_summarize_separates_pool_vaults_from_wallets():
    accounts = [dict(address="vault", amount=600.0), dict(address="dev", amount=250.0), dict(address="w2", amount=50.0),
                dict(address="w3", amount=5.0), dict(address="locker", amount=95.0)]
    owners = {"vault": ("raydium_authority", "RaydiumProgram"), "dev": ("devwallet", helius.SYSTEM_PROGRAM),
              "w2": ("w2owner", helius.SYSTEM_PROGRAM), "w3": ("w3owner", helius.SYSTEM_PROGRAM), "locker": ("pda", "LockerProgram")}
    s = helius.summarize(1000.0, accounts, owners)
    assert s["pool_pct"] == 69.5                     # vault + locker are program-owned, not wallets
    assert s["top1_wallet_pct"] == 25.0 and s["top10_wallet_pct"] == 30.5
    assert s["n_wallets_gt_1pct"] == 2 and s["n_accounts"] == 5


def test_summarize_handles_zero_supply_and_unknown_owner():
    s = helius.summarize(0.0, [dict(address="a", amount=1.0)], {})
    assert s["top10_wallet_pct"] is None and s["n_wallets_gt_1pct"] == 0
