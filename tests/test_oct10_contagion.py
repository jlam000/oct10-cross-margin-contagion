"""
Paper #18 — Automated Quantitative & Microstructure Invariants Test Suite.
"""
from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
TAB = ROOT / "data" / "tables"
FIG = ROOT / "figures"


def test_raw_and_processed_completeness() -> None:
    raw = pd.read_csv(RAW / "oct10_1m_klines_all_venues.csv")
    assert len(raw) == 19_200, f"Expected 19,200 1m rows (20 series x 960m), got {len(raw)}"
    assert raw[["venue", "symbol"]].drop_duplicates().shape[0] == 20
    wide = pd.read_csv(PROC / "oct10_1m_wide_panel.csv")
    assert len(wide) == 960


def test_two_wave_lag_and_placebo_invariants() -> None:
    t1 = pd.read_csv(TAB / "table1_minute_timeline.csv").set_index("series_id")
    # Wave 1 synchronized at 21:20 UTC
    assert t1.loc["binance_perp__BTCUSDT", "trough_utc"] == "21:20"
    assert t1.loc["okx_spot__BTCUSDT", "trough_utc"] == "21:20"
    assert t1.loc["bybit_spot__BTCUSDT", "trough_utc"] == "21:20"
    # Wave 2 delayed by +23 to +34 minutes AFTER BTC Perp trough
    assert t1.loc["binance_spot__WBETHETH", "lag_after_btc_perp_min"] >= 20
    assert t1.loc["binance_spot__BNSOLSOL", "lag_after_btc_perp_min"] >= 30
    assert t1.loc["binance_spot__USDEUSDT", "lag_after_btc_perp_min"] >= 30
    # Extreme Wave 2 dislocations vs shallow placebos
    assert t1.loc["binance_spot__BNSOLSOL", "max_intrabar_dd_pct"] < -85.0
    assert t1.loc["binance_spot__WBETHETH", "max_intrabar_dd_pct"] < -80.0
    assert t1.loc["binance_spot__USDEUSDT", "max_intrabar_dd_pct"] <= -34.9
    assert t1.loc["bybit_spot__USDEUSDT", "max_intrabar_dd_pct"] > -10.0
    assert t1.loc["binance_spot__USDCUSDT", "max_intrabar_dd_pct"] > -2.5
    assert t1.loc["binance_spot__FDUSDUSDT", "max_intrabar_dd_pct"] > -2.5


def test_did_granger_and_oracle_localization() -> None:
    t2 = pd.read_csv(TAB / "table2_cross_collateral_did.csv")
    pooled_low = t2[(t2["specification"].str.startswith("Pooled")) & (t2["outcome"] == "abs_low_disloc_bps")].iloc[0]
    assert pooled_low["did_wave2_bps"] > 1500.0
    assert pooled_low["t_wave2_hac10"] > 3.0

    t3 = pd.read_csv(TAB / "table3_cross_venue_oracle_did.csv")
    usde_xv = t3[t3["spread_pair"] == "Binance USDe minus Bybit USDe (Intrabar Low)"].iloc[0]
    assert usde_xv["peak_disloc_bps"] < -3000.0
    assert usde_xv["t_w2_hac10"] < -3.0

    t4 = pd.read_csv(TAB / "table4_leadlag_granger_repeg.csv")
    wbeth_bnsol = t4[(t4["source_x"] == "wBETH_ETH") & (t4["target_y"] == "BNSOL_SOL")].iloc[0]
    assert wbeth_bnsol["granger_f_lag5"] > 10.0
    assert wbeth_bnsol["granger_p_lag5"] < 1e-6


def test_defi_spillover_and_figures_exist() -> None:
    t5 = pd.read_csv(TAB / "table5_defi_spillover_comparison.csv").set_index("venue_protocol")
    assert t5.loc["Hyperliquid HLP Vault", "tvl_7d_chg_pct"] > 40.0
    assert t5.loc["Binance USDe / BNSOL / wBETH", "tvl_7d_chg_pct"] < -25.0

    expected_figs = [
        "fig1_two_wave_timeline.png",
        "fig2_cross_venue_oracle_localization.png",
        "fig3_cross_collateral_did_and_volume.png",
        "fig4_defi_spillover_architectures.png",
        "fig5_repeg_and_latency_alpha.png",
    ]
    for fn in expected_figs:
        p = FIG / fn
        assert p.exists() and p.stat().st_size > 40_000, f"Missing or tiny figure: {fn}"
