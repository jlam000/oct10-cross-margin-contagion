"""
Paper #18 — Anatomy of a Cross-Margin Contagion:
Minute-by-Minute Forensics of the October 10, 2025 Crypto Liquidation Cascade.

03_make_figures.py
Generates 5 publication-grade 300-DPI figures (saved to both figures/ and
paper/arxiv/figures/):
  - fig1_two_wave_timeline.png
  - fig2_cross_venue_oracle_localization.png
  - fig3_cross_collateral_did_and_volume.png
  - fig4_defi_spillover_architectures.png
  - fig5_repeg_and_latency_alpha.png
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
TAB = ROOT / "data" / "tables"
FIG = ROOT / "figures"
ARX = ROOT / "paper" / "arxiv" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
ARX.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9.2,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.grid": True,
        "grid.alpha": 0.25,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def save_fig(fig: plt.Figure, name: str) -> None:
    fig.savefig(FIG / name, dpi=300, bbox_inches="tight")
    fig.savefig(ARX / name, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  Saved {name}")


def fig1_two_wave_timeline(wide: pd.DataFrame) -> None:
    w = wide[(wide["dt"] >= "2025-10-10 20:45:00+00:00") & (wide["dt"] <= "2025-10-10 23:15:00+00:00")].copy()
    t = w["dt"]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12.2, 7.6), sharex=True)

    w1_s, w1_e = pd.Timestamp("2025-10-10 21:00:00+00:00"), pd.Timestamp("2025-10-10 21:35:00+00:00")
    w2_s, w2_e = pd.Timestamp("2025-10-10 21:35:00+00:00"), pd.Timestamp("2025-10-10 22:30:00+00:00")

    for ax in (ax1, ax2):
        ax.axvspan(w1_s, w1_e, color="#fee2e2", alpha=0.55, label="Wave 1: Global Shock (21:00–21:34)" if ax is ax1 else None)
        ax.axvspan(w2_s, w2_e, color="#fef3c7", alpha=0.65, label="Wave 2: Binance Oracle Spiral (21:35–22:29)" if ax is ax1 else None)
        ax.axhline(0.0, color="#64748b", lw=0.8, ls="--")

    # Top panel: Wave 1 global spot/perp drawdowns (intrabar lows in %)
    ax1.plot(t, w["binance_perp__BTCUSDT__low_disloc_bps"] / 100.0, color="#0f172a", lw=1.7, label="Binance BTC Perp (-12.9% @ 21:20)")
    ax1.plot(t, w["binance_perp__ETHUSDT__low_disloc_bps"] / 100.0, color="#2563eb", lw=1.4, label="Binance ETH Perp (-14.9% @ 21:20)")
    ax1.plot(t, w["binance_perp__SOLUSDT__low_disloc_bps"] / 100.0, color="#dc2626", lw=1.8, label="Binance SOL Perp (-31.1% @ 21:21)")
    ax1.plot(t, w["binance_spot__SOLUSDT__low_disloc_bps"] / 100.0, color="#f97316", lw=1.4, ls="--", label="Binance SOL Spot (-17.8% @ 21:28)")
    ax1.axvline(pd.Timestamp("2025-10-10 21:20:00+00:00"), color="#991b1b", lw=1.0, ls=":")
    ax1.annotate(
        "Global Wave 1 Trough\nBTC/ETH/OKX @ 21:20 UTC\nSOL Perp -31.1% @ 21:21",
        xy=(pd.Timestamp("2025-10-10 21:21:00+00:00"), -31.14),
        xytext=(pd.Timestamp("2025-10-10 21:44:00+00:00"), -28.0),
        arrowprops=dict(arrowstyle="->", color="#991b1b", lw=1.1),
        fontsize=8.3,
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#991b1b", alpha=0.92),
    )
    ax1.set_ylabel("Drawdown vs. 20:00 UTC Open (%)")
    ax1.set_title("Panel A: Wave 1 — Synchronized Global Spot & Perpetual Liquidation Shock (21:19–21:21 UTC)")
    ax1.set_ylim(-36, 4)
    ax1.legend(loc="lower right", fontsize=8.0, ncol=2, framealpha=0.92)

    # Bottom panel: Wave 2 Binance yield collaterals vs placebos (intrabar lows in %)
    ax2.plot(t, w["binance_spot__BNSOLSOL__low_disloc_bps"] / 100.0, color="#7c3aed", lw=1.9, label="Binance BNSOL/SOL (-88.0% @ 21:52, +32m)")
    ax2.plot(t, w["binance_spot__WBETHETH__low_disloc_bps"] / 100.0, color="#0284c7", lw=1.8, label="Binance wBETH/ETH (-81.3% @ 21:44, +24m)")
    ax2.plot(t, w["binance_spot__USDEUSDT__low_disloc_bps"] / 100.0, color="#dc2626", lw=1.8, label="Binance USDe/USDT (-35.0% @ 21:54, +34m)")
    ax2.plot(t, w["bybit_spot__USDEUSDT__low_disloc_bps"] / 100.0, color="#16a34a", lw=1.5, ls="--", label="Bybit USDe Placebo (-7.9% @ 21:28)")
    ax2.plot(t, w["binance_spot__USDCUSDT__low_disloc_bps"] / 100.0, color="#475569", lw=1.3, ls=":", label="Binance USDC Placebo (-1.5%)")
    ax2.plot(t, w["binance_spot__FDUSDUSDT__low_disloc_bps"] / 100.0, color="#94a3b8", lw=1.3, ls="-.", label="Binance FDUSD Placebo (-2.0%)")

    ax2.annotate(
        "wBETH/ETH -81.3%\n@ 21:44 (+24m lag)",
        xy=(pd.Timestamp("2025-10-10 21:44:00+00:00"), -81.34),
        xytext=(pd.Timestamp("2025-10-10 20:54:00+00:00"), -72.0),
        arrowprops=dict(arrowstyle="->", color="#0284c7", lw=1.1),
        fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#0284c7", alpha=0.92),
    )
    ax2.annotate(
        "BNSOL/SOL -88.0%\n@ 21:52 (+32m lag)",
        xy=(pd.Timestamp("2025-10-10 21:52:00+00:00"), -88.04),
        xytext=(pd.Timestamp("2025-10-10 22:08:00+00:00"), -60.0),
        arrowprops=dict(arrowstyle="->", color="#7c3aed", lw=1.1),
        fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#7c3aed", alpha=0.95),
    )
    ax2.annotate(
        "Binance USDe -35.0%\n@ 21:54 (+34m lag)",
        xy=(pd.Timestamp("2025-10-10 21:54:00+00:00"), -35.00),
        xytext=(pd.Timestamp("2025-10-10 22:24:00+00:00"), -36.0),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.1),
        fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#dc2626", alpha=0.95),
    )
    ax2.set_ylabel("Peg / Exchange-Rate Dislocation (%)")
    ax2.set_xlabel("UTC Time on October 10, 2025 (1-Minute Bars)")
    ax2.set_title("Panel B: Wave 2 — Delayed Binance Unified-Margin Yield-Collateral Cascade vs. Cross-Venue & Fiat Placebos")
    ax2.set_ylim(-96, 8)
    ax2.legend(loc="lower right", fontsize=8.0, ncol=2, framealpha=0.92)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))

    fig.tight_layout()
    save_fig(fig, "fig1_two_wave_timeline.png")


def fig2_cross_venue_oracle_localization(wide: pd.DataFrame) -> None:
    w = wide[(wide["dt"] >= "2025-10-10 21:00:00+00:00") & (wide["dt"] <= "2025-10-10 23:00:00+00:00")].copy()
    t = w["dt"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 4.9))

    # Left: Binance USDe vs Bybit USDe (lows + shaded excess Binance discount)
    bin_l = w["binance_spot__USDEUSDT__low"]
    byb_l = w["bybit_spot__USDEUSDT__low"]
    ax1.plot(t, byb_l, color="#16a34a", lw=1.8, label="Bybit Spot USDe/USDT Low (min 0.9207 @ 21:28)")
    ax1.plot(t, bin_l, color="#dc2626", lw=1.9, label="Binance Spot USDe/USDT Low (min 0.6500 @ 21:54)")
    ax1.fill_between(t, bin_l, byb_l, where=(bin_l < byb_l), color="#fca5a5", alpha=0.45, label="Localized Binance Oracle Discount (max -3,402 bps)")
    ax1.axhline(1.0, color="#64748b", lw=0.8, ls="--")
    ax1.annotate(
        "Peak Spread: -3,402 bps\n(Binance 0.650 vs Bybit 0.990)\n@ 21:54 UTC",
        xy=(pd.Timestamp("2025-10-10 21:54:00+00:00"), 0.65),
        xytext=(pd.Timestamp("2025-10-10 22:08:00+00:00"), 0.78),
        arrowprops=dict(arrowstyle="->", color="#991b1b", lw=1.1),
        fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#991b1b", alpha=0.95),
    )
    ax1.set_title("Panel A: Cross-Venue Oracle Localization (USDe/USDT)")
    ax1.set_ylabel("Intrabar 1-Minute Low Price (USDT)")
    ax1.set_xlabel("UTC Time (Oct 10, 2025)")
    ax1.set_ylim(0.60, 1.03)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax1.legend(loc="lower right", fontsize=7.9, framealpha=0.95)

    # Right: Perp - Spot basis (intrabar low in bps)
    sol_b = (w["binance_perp__SOLUSDT__low"] / w["binance_spot__SOLUSDT__low"] - 1.0) * 10000.0
    eth_b = (w["binance_perp__ETHUSDT__low"] / w["binance_spot__ETHUSDT__low"] - 1.0) * 10000.0
    btc_b = (w["binance_perp__BTCUSDT__low"] / w["binance_spot__BTCUSDT__low"] - 1.0) * 10000.0
    ax2.plot(t, btc_b, color="#0f172a", lw=1.5, label="BTC Perp - Spot (min -155 bps)")
    ax2.plot(t, eth_b, color="#2563eb", lw=1.5, label="ETH Perp - Spot (min -178 bps)")
    ax2.plot(t, sol_b, color="#dc2626", lw=1.9, label="SOL Perp - Spot (min -2,111 bps @ 21:20)")
    ax2.axhline(0.0, color="#64748b", lw=0.8, ls="--")
    ax2.annotate(
        "SOL Perp Liquidation Air-Pocket\n-2,111 bps below Binance Spot\n@ 21:20 UTC",
        xy=(pd.Timestamp("2025-10-10 21:20:00+00:00"), -2111.1),
        xytext=(pd.Timestamp("2025-10-10 21:38:00+00:00"), -1850.0),
        arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.1),
        fontsize=8.2,
        bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#dc2626", alpha=0.92),
    )
    ax2.set_title("Panel B: Binance Perpetual minus Spot Basis Dislocation")
    ax2.set_ylabel("Perp - Spot Intrabar Basis (bps)")
    ax2.set_xlabel("UTC Time (Oct 10, 2025)")
    ax2.set_ylim(-2350, 350)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax2.legend(loc="lower right", fontsize=8.0, framealpha=0.92)

    fig.tight_layout()
    save_fig(fig, "fig2_cross_venue_oracle_localization.png")


def fig3_cross_collateral_did_and_volume(wide: pd.DataFrame, t1: pd.DataFrame) -> None:
    # Left: 5-minute binned DiD event-study path (Yield mean abs low disloc - Fiat mean abs low disloc)
    w = wide[(wide["dt"] >= "2025-10-10 20:00:00+00:00") & (wide["dt"] < "2025-10-10 23:30:00+00:00")].copy()
    yield_abs = (
        w["binance_spot__USDEUSDT__low_disloc_bps"].abs()
        + w["binance_spot__BNSOLSOL__low_disloc_bps"].abs()
        + w["binance_spot__WBETHETH__low_disloc_bps"].abs()
    ) / 3.0
    fiat_abs = (
        w["binance_spot__USDCUSDT__low_disloc_bps"].abs()
        + w["binance_spot__FDUSDUSDT__low_disloc_bps"].abs()
    ) / 2.0
    pre_base = float(
        (
            wide.loc[wide["dt"] < "2025-10-10 20:00:00+00:00", "binance_spot__USDEUSDT__low_disloc_bps"].abs()
            + wide.loc[wide["dt"] < "2025-10-10 20:00:00+00:00", "binance_spot__BNSOLSOL__low_disloc_bps"].abs()
            + wide.loc[wide["dt"] < "2025-10-10 20:00:00+00:00", "binance_spot__WBETHETH__low_disloc_bps"].abs()
        ).mean()
        / 3.0
        - (
            wide.loc[wide["dt"] < "2025-10-10 20:00:00+00:00", "binance_spot__USDCUSDT__low_disloc_bps"].abs()
            + wide.loc[wide["dt"] < "2025-10-10 20:00:00+00:00", "binance_spot__FDUSDUSDT__low_disloc_bps"].abs()
        ).mean()
        / 2.0
    )
    w["did_bps"] = (yield_abs - fiat_abs) - pre_base
    w["bin5"] = w["dt"].dt.floor("5min")
    grp = w.groupby("bin5")["did_bps"].agg(["mean", "sem"]).reset_index()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.9))
    ax1.axvspan(pd.Timestamp("2025-10-10 21:00:00+00:00"), pd.Timestamp("2025-10-10 21:35:00+00:00"), color="#fee2e2", alpha=0.5, label="Wave 1 (21:00–21:34)")
    ax1.axvspan(pd.Timestamp("2025-10-10 21:35:00+00:00"), pd.Timestamp("2025-10-10 22:30:00+00:00"), color="#fef3c7", alpha=0.65, label="Wave 2 (21:35–22:29)")
    ax1.axhline(0.0, color="#64748b", lw=0.8, ls="--")
    ax1.plot(grp["bin5"], grp["mean"], color="#7c3aed", lw=2.0, marker="o", ms=3.5, label="5m Event-Study DiD (Yield - Fiat)")
    ax1.fill_between(grp["bin5"], grp["mean"] - 1.96 * grp["sem"], grp["mean"] + 1.96 * grp["sem"], color="#c4b5fd", alpha=0.45, label="95% Confidence Band")
    ax1.set_title("Panel A: H1 Event-Study Diff-in-Diff (Yield Collaterals vs. Fiat Placebos)")
    ax1.set_ylabel("Excess |Dislocation| vs. Pre-Shock (bps)")
    ax1.set_xlabel("UTC Time (5-Minute Bins, Oct 10, 2025)")
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax1.legend(loc="upper right", fontsize=7.9, framealpha=0.92)

    # Right: Log-scale 3h Volume Surge Multiple
    keep = [
        "Binance Spot wBETH/USDT",
        "Binance Spot BNSOL/USDT",
        "Binance Spot wBETH/ETH",
        "Binance Spot USDe/USDT",
        "Binance Spot BNSOL/SOL",
        "Bybit Spot USDe/USDT",
        "OKX Spot SOL/USDT",
        "Binance Spot BTC/USDT",
        "Binance Spot USDC/USDT",
        "Binance Spot FDUSD/USDT",
    ]
    sub = t1[t1["label"].isin(keep)].sort_values("vol_surge_x", ascending=True)
    colors = [
        "#dc2626" if "Yield Collat" in g else ("#16a34a" if "Bybit" in l else ("#64748b" if "Fiat" in g else "#2563eb"))
        for g, l in zip(sub["group"], sub["label"])
    ]
    bars = ax2.barh(sub["label"], sub["vol_surge_x"], color=colors, alpha=0.88)
    ax2.set_xscale("log")
    ax2.set_xlim(1, 2800)
    for bar, v in zip(bars, sub["vol_surge_x"]):
        ax2.text(v * 1.12, bar.get_y() + bar.get_height() / 2.0, f"{v:.1f}x", va="center", fontsize=8.2, fontweight="bold")
    ax2.set_title("Panel B: Panic Liquidation Volume Surge (21:00–23:59 vs. 16:00–18:59 UTC)")
    ax2.set_xlabel("3-Hour Quote Volume Multiple (Log Scale)")

    fig.tight_layout()
    save_fig(fig, "fig3_cross_collateral_did_and_volume.png")


def fig4_defi_spillover_architectures() -> None:
    defi = pd.read_csv(RAW / "oct10_defi_spillover_daily.csv").sort_values("date").reset_index(drop=True)
    fund = pd.read_csv(RAW / "oct10_binance_funding_8h.csv")
    hlp = pd.read_csv(RAW / "hlp_vault_alltime.csv").sort_values("ts_ms").reset_index(drop=True)

    ev = defi[(defi["date"] >= "2025-10-05") & (defi["date"] <= "2025-10-20")].copy().reset_index(drop=True)
    ev["dt"] = pd.to_datetime(ev["date"])
    base = ev[ev["date"] == "2025-10-09"].iloc[0]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.9))

    series_cfg = [
        ("hlp_tvl", "Hyperliquid HLP Vault (+45.3% 7d)", "#16a34a", "-", 2.2),
        ("aave_susde_tvl", "Aave v3 sUSDe CAPO (-10.0% 7d)", "#0284c7", "--", 1.7),
        ("drift_tvl", "Drift Perp DEX (-10.2% 7d)", "#64748b", ":", 1.5),
        ("jlp_tvl", "Jupiter JLP Pool (-13.4% 7d)", "#ea580c", "-", 1.8),
        ("ethena_tvl", "Ethena USDe Backing (-14.7% 7d)", "#9333ea", "-.", 1.6),
        ("bnsol_tvl", "Binance BNSOL TVL (-33.3% 7d)", "#dc2626", "-", 2.2),
    ]
    for col, lbl, c, ls, lw in series_cfg:
        ax1.plot(ev["dt"], (ev[col] / float(base[col])) * 100.0, label=lbl, color=c, ls=ls, lw=lw)
    ax1.axvline(pd.Timestamp("2025-10-10"), color="#0f172a", lw=1.1, ls="--")
    ax1.axhline(100.0, color="#94a3b8", lw=0.8, ls=":")
    ax1.set_title("Panel A: Cross-Architecture TVL Flows Around Oct 10 (Oct 9 = 100)")
    ax1.set_ylabel("Indexed TVL (Oct 9, 2025 = 100)")
    ax1.set_xlabel("Date (October 2025)")
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax1.legend(loc="upper left", fontsize=7.8, framealpha=0.92)

    # Right: Binance 8h Funding Rate Crash (SOL -331.5% APR) + HLP Cumulative PnL jump
    fund["dt"] = pd.to_datetime(fund["timestamp_utc"])
    f_sub = fund[(fund["dt"] >= "2025-10-06") & (fund["dt"] <= "2025-10-18")]
    for sym, lbl, c in [
        ("SOLUSDT", "Binance SOL 8h Funding (min -331.5% APR)", "#dc2626"),
        ("ETHUSDT", "Binance ETH 8h Funding (min -14.3% APR)", "#2563eb"),
        ("BTCUSDT", "Binance BTC 8h Funding (min +0.5% APR)", "#0f172a"),
    ]:
        s = f_sub[f_sub["symbol"] == sym]
        ax2.plot(s["dt"], s["funding_apr_pct"], label=lbl, color=c, lw=1.7)
    ax2.axhline(0.0, color="#64748b", lw=0.8, ls="--")
    ax2.axvline(pd.Timestamp("2025-10-10 21:20:00"), color="#991b1b", lw=1.0, ls=":")

    # Twin axis for HLP cumulative PnL jump (Oct 1 -> Oct 20)
    hlp["dt"] = pd.to_datetime(hlp["date"])
    h_sub = hlp[(hlp["dt"] >= "2025-10-01") & (hlp["dt"] <= "2025-10-20")].copy()
    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.step(h_sub["dt"], h_sub["cum_pnl_usd"] / 1e6, where="post", color="#16a34a", lw=2.0, ls="--", label="HLP Cum. PnL (+$41.4M jump, right)")
    ax2_r.set_ylabel("Hyperliquid HLP Cumulative PnL (USD M)", color="#15803d")
    ax2_r.tick_params(axis="y", labelcolor="#15803d")
    ax2.set_zorder(ax2_r.get_zorder() + 1)
    ax2.patch.set_visible(False)

    ax2.set_title("Panel B: Perp Funding Capitulation vs. HLP Liquidation Windfall")
    ax2.set_ylabel("Binance 8h Perpetual Funding (% APR)")
    ax2.set_xlabel("Date (October 2025)")
    ax2.set_xlim(pd.Timestamp("2025-10-06"), pd.Timestamp("2025-10-18"))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))

    l1, lb1 = ax2.get_legend_handles_labels()
    l2, lb2 = ax2_r.get_legend_handles_labels()
    ax2.legend(l1 + l2, lb1 + lb2, loc="lower left", fontsize=7.6, framealpha=0.92)

    fig.tight_layout()
    save_fig(fig, "fig4_defi_spillover_architectures.png")


def fig5_repeg_and_latency_alpha(wide: pd.DataFrame, t1: pd.DataFrame, t6: pd.DataFrame) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.9))

    # Left: Post-trough re-peg convergence normalized to 100% at minute 0 (trough close)
    pegs = [
        ("binance_spot__BNSOLSOL", "BNSOL/SOL (HL = 2.83m)", "#7c3aed"),
        ("bybit_spot__USDEUSDT", "Bybit USDe (HL = 4.60m)", "#16a34a"),
        ("binance_spot__USDEUSDT", "Binance USDe (HL = 5.82m)", "#dc2626"),
        ("binance_spot__WBETHETH", "wBETH/ETH (HL = 6.41m)", "#0284c7"),
    ]
    for sid, lbl, c in pegs:
        col = f"{sid}__close_disloc_bps"
        s = wide[col].values
        idx0 = int(np.argmin(s))
        peak_val = abs(s[idx0])
        seg = np.abs(s[idx0 : min(len(s), idx0 + 61)]) / peak_val * 100.0
        ax1.plot(np.arange(len(seg)), seg, color=c, lw=1.9, label=lbl)
    ax1.axhline(50.0, color="#64748b", lw=0.9, ls="--", label="50% Re-Peg Half-Life")
    ax1.axhline(5.0, color="#94a3b8", lw=0.8, ls=":", label="95% Recovered")
    ax1.set_title("Panel A: Post-Trough Minute-by-Minute Re-Peg Convergence")
    ax1.set_xlabel("Minutes Elapsed Since Asset's Minute-Close Trough")
    ax1.set_ylabel("Remaining Dislocation (% of Peak Trough)")
    ax1.set_xlim(0, 60)
    ax1.set_ylim(-2, 105)
    ax1.legend(loc="upper right", fontsize=8.0, framealpha=0.92)

    # Right: Causal Dislocation-Capture Net Return vs Execution Latency L (1..15m)
    styles = [
        ("wBETH/ETH (-500bp)", "#0284c7", "o"),
        ("BNSOL/SOL (-500bp)", "#7c3aed", "s"),
        ("USDe/USDT (-500bp)", "#dc2626", "^"),
        ("USDe/USDT (-200bp)", "#ea580c", "d"),
    ]
    for asset_lbl, c, mk in styles:
        sub = t6[t6["asset"] == asset_lbl].sort_values("latency_min")
        if len(sub):
            ax2.plot(sub["latency_min"], sub["net_ret_70bps_pct"], color=c, marker=mk, lw=1.9, ms=6.0, label=f"{asset_lbl} (70 bps RT)")
            ax2.plot(sub["latency_min"], sub["net_ret_220bps_pct"], color=c, marker=mk, lw=1.1, ls="--", alpha=0.55)
    ax2.axhline(0.0, color="#64748b", lw=0.9, ls="--")
    ax2.set_title("Panel B: Causal Dislocation-Capture Net Return by Execution Latency")
    ax2.set_xlabel("Execution Latency After Signal Close (Minutes, Strictly Causal)")
    ax2.set_ylabel("Compounded Net Return (%) [Solid: 70 bps | Dashed: 220 bps]")
    ax2.set_xticks([1, 2, 5, 10, 15])
    ax2.legend(loc="upper right", fontsize=8.0, framealpha=0.92)

    fig.tight_layout()
    save_fig(fig, "fig5_repeg_and_latency_alpha.png")


def main() -> None:
    print("Generating Paper #18 figures (300 DPI)...")
    wide = pd.read_csv(PROC / "oct10_1m_wide_panel.csv")
    wide["dt"] = pd.to_datetime(wide["ts_ms"], unit="ms", utc=True)
    t1 = pd.read_csv(TAB / "table1_minute_timeline.csv")
    t6 = pd.read_csv(TAB / "table6_causal_arb_latency_backtest.csv")

    fig1_two_wave_timeline(wide)
    fig2_cross_venue_oracle_localization(wide)
    fig3_cross_collateral_did_and_volume(wide, t1)
    fig4_defi_spillover_architectures()
    fig5_repeg_and_latency_alpha(wide, t1, t6)
    print("All 5 Paper #18 figures generated successfully.")


if __name__ == "__main__":
    main()
