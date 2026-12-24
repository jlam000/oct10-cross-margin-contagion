"""
Paper #18 — Anatomy of a Cross-Margin Contagion:
Minute-by-Minute Forensics of the October 10, 2025 Crypto Liquidation Cascade.

01_fetch_all_data.py
Fetches 100% real, un-interpolated public market data across:
  1. Binance 1-minute Spot Klines (10 pairs: BTC, ETH, SOL, USDe, BNSOL/SOL,
     BNSOL/USDT, wBETH/ETH, wBETH/USDT, USDC/USDT, FDUSD/USDT) over
     2025-10-10 16:00 UTC .. 2025-10-11 08:00 UTC (960 minutes = 16 hours).
  2. Binance 1-minute USD-M Perpetual Klines (BTCUSDT, ETHUSDT, SOLUSDT) over
     the identical 960-minute window + Binance 8h Funding Rates (Oct 5..18, 2025).
  3. Cross-Venue 1-minute Spot Placebos: Bybit (USDEUSDT, BTCUSDT, ETHUSDT, SOLUSDT)
     and OKX (BTC-USDT, ETH-USDT, SOL-USDT) over the identical 960-minute window.
  4. Systemic DeFi Spillover & Oracle-Insulation Panel (Oct 1..20, 2025):
     Hyperliquid HLP vault PnL/TVL, Jupiter JLP TVL & fees, Ethena USDe TVL,
     Aave v3 sUSDe collateral pool, and Binance Staked SOL (BNSOL) TVL.
"""
from __future__ import annotations

import datetime as dt
import time
from pathlib import Path
from typing import Any

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
RAW.mkdir(parents=True, exist_ok=True)
PROC.mkdir(parents=True, exist_ok=True)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "Oct10CrossMarginForensics/1.0"})

START_UTC = dt.datetime(2025, 10, 10, 16, 0, tzinfo=dt.timezone.utc)
END_UTC = dt.datetime(2025, 10, 11, 8, 0, tzinfo=dt.timezone.utc)  # 960 mins
START_MS = int(START_UTC.timestamp() * 1000)
END_MS = int(END_UTC.timestamp() * 1000)


def get_json(url: str, params: dict[str, Any] | None = None, method: str = "GET", json_body: dict | None = None) -> Any:
    for attempt in range(4):
        try:
            if method == "POST":
                r = SESSION.post(url, json=json_body, timeout=25)
            else:
                r = SESSION.get(url, params=params, timeout=25)
            if r.status_code == 200:
                return r.json()
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(1.5 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {r.status_code} for {url}: {r.text[:200]}")
        except Exception as exc:
            if attempt == 3:
                raise
            time.sleep(1.5 * (attempt + 1))
    return None


def fetch_binance_1m(symbol: str, market: str = "spot") -> pd.DataFrame:
    base = "https://api.binance.com/api/v3/klines" if market == "spot" else "https://fapi.binance.com/fapi/v1/klines"
    rows = []
    cur = START_MS
    while cur < END_MS:
        data = get_json(base, {"symbol": symbol, "interval": "1m", "startTime": cur, "endTime": END_MS - 1, "limit": 1000})
        if not data:
            break
        for k in data:
            rows.append(
                {
                    "ts_ms": int(k[0]),
                    "timestamp_utc": dt.datetime.fromtimestamp(int(k[0]) / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                    "venue": f"binance_{market}",
                    "symbol": symbol,
                    "open": float(k[1]),
                    "high": float(k[2]),
                    "low": float(k[3]),
                    "close": float(k[4]),
                    "base_vol": float(k[5]),
                    "quote_vol": float(k[7]),
                    "trades": int(k[8]),
                }
            )
        last_ts = int(data[-1][0])
        if last_ts <= cur:
            break
        cur = last_ts + 60_000
        time.sleep(0.12)
    return pd.DataFrame(rows)


def fetch_bybit_1m(symbol: str) -> pd.DataFrame:
    url = "https://api.bybit.com/v5/market/kline"
    rows = []
    # Bybit returns descending order up to 1000 bars
    cur_end = END_MS - 60_000
    while cur_end >= START_MS:
        res = get_json(url, {"category": "spot", "symbol": symbol, "interval": "1", "start": START_MS, "end": cur_end, "limit": 1000})
        lst = res.get("result", {}).get("list", []) if isinstance(res, dict) else []
        if not lst:
            break
        for k in lst:
            ts = int(k[0])
            if START_MS <= ts < END_MS:
                rows.append(
                    {
                        "ts_ms": ts,
                        "timestamp_utc": dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                        "venue": "bybit_spot",
                        "symbol": symbol,
                        "open": float(k[1]),
                        "high": float(k[2]),
                        "low": float(k[3]),
                        "close": float(k[4]),
                        "base_vol": float(k[5]),
                        "quote_vol": float(k[6]),
                        "trades": -1,
                    }
                )
        oldest = min(int(k[0]) for k in lst)
        if oldest <= START_MS or oldest >= cur_end:
            break
        cur_end = oldest - 60_000
        time.sleep(0.15)
    df = pd.DataFrame(rows).drop_duplicates(subset=["ts_ms"]).sort_values("ts_ms").reset_index(drop=True)
    return df


def fetch_okx_1m(inst_id: str) -> pd.DataFrame:
    url = "https://www.okx.com/api/v5/market/history-candles"
    rows = []
    # OKX returns descending; after=ts returns candles older than ts
    cur_after = END_MS
    while cur_after > START_MS:
        res = get_json(url, {"instId": inst_id, "bar": "1m", "after": str(cur_after), "limit": "300"})
        lst = res.get("data", []) if isinstance(res, dict) else []
        if not lst:
            break
        for k in lst:
            ts = int(k[0])
            if START_MS <= ts < END_MS:
                rows.append(
                    {
                        "ts_ms": ts,
                        "timestamp_utc": dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                        "venue": "okx_spot",
                        "symbol": inst_id.replace("-", ""),
                        "open": float(k[1]),
                        "high": float(k[2]),
                        "low": float(k[3]),
                        "close": float(k[4]),
                        "base_vol": float(k[5]),
                        "quote_vol": float(k[7]),
                        "trades": -1,
                    }
                )
        oldest = min(int(k[0]) for k in lst)
        if oldest <= START_MS or oldest >= cur_after:
            break
        cur_after = oldest
        time.sleep(0.15)
    df = pd.DataFrame(rows).drop_duplicates(subset=["ts_ms"]).sort_values("ts_ms").reset_index(drop=True)
    return df


def fetch_binance_funding() -> pd.DataFrame:
    f_start = int(dt.datetime(2025, 10, 5, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
    f_end = int(dt.datetime(2025, 10, 19, 0, 0, tzinfo=dt.timezone.utc).timestamp() * 1000)
    rows = []
    for sym in ["BTCUSDT", "ETHUSDT", "SOLUSDT"]:
        data = get_json("https://fapi.binance.com/fapi/v1/fundingRate", {"symbol": sym, "startTime": f_start, "endTime": f_end, "limit": 1000})
        for r in data:
            ts = int(r["fundingTime"])
            rate = float(r["fundingRate"])
            rows.append(
                {
                    "ts_ms": ts,
                    "timestamp_utc": dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                    "symbol": sym,
                    "funding_rate_8h": rate,
                    "funding_apr_pct": rate * 3.0 * 365.0 * 100.0,
                    "mark_price": float(r.get("markPrice", 0.0)) if r.get("markPrice") else float("nan"),
                }
            )
        time.sleep(0.12)
    return pd.DataFrame(rows).sort_values(["symbol", "ts_ms"]).reset_index(drop=True)


def fetch_defi_spillover() -> tuple[pd.DataFrame, pd.DataFrame]:
    # 1. Hyperliquid HLP vault allTime PnL & account value
    hlp_raw = get_json(
        "https://api.hyperliquid.xyz/info",
        method="POST",
        json_body={"type": "vaultDetails", "vaultAddress": "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303"},
    )
    hlp_rows = []
    for win, payload in hlp_raw.get("portfolio", []):
        if win != "allTime":
            continue
        av = {int(t): float(v) for t, v in payload.get("accountValueHistory", [])}
        pnl = {int(t): float(v) for t, v in payload.get("pnlHistory", [])}
        for ts in sorted(set(av) | set(pnl)):
            d = dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).strftime("%Y-%m-%d")
            hlp_rows.append(
                {
                    "ts_ms": ts,
                    "date": d,
                    "timestamp_utc": dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                    "account_value_usd": av.get(ts, float("nan")),
                    "cum_pnl_usd": pnl.get(ts, float("nan")),
                }
            )
    hlp_df = pd.DataFrame(hlp_rows).sort_values("ts_ms").reset_index(drop=True)

    # 2. DeFiLlama daily protocol TVLs & Aave sUSDe pool around Oct 1..20, 2025
    tvl_map = {
        "hlp_tvl": "https://api.llama.fi/protocol/hyperliquid-hlp",
        "jlp_tvl": "https://api.llama.fi/protocol/jupiter-perpetual-exchange",
        "drift_tvl": "https://api.llama.fi/protocol/drift-trade",
        "ethena_tvl": "https://api.llama.fi/protocol/ethena",
        "bnsol_tvl": "https://api.llama.fi/protocol/binance-staked-sol",
    }
    daily_frames = []
    for col, url in tvl_map.items():
        js = get_json(url)
        pts = js.get("tvl", [])
        s = pd.DataFrame(
            [
                {
                    "date": dt.datetime.fromtimestamp(int(p["date"]), dt.timezone.utc).strftime("%Y-%m-%d"),
                    col: float(p["totalLiquidityUSD"]),
                }
                for p in pts
            ]
        )
        s = s.groupby("date", as_index=False)[col].last()
        daily_frames.append(s)
        time.sleep(0.2)

    # Aave v3 sUSDe collateral pool TVL (oracle-insulated CAPO collateral!)
    aave_js = get_json("https://yields.llama.fi/chart/29932dea-cd71-44c3-95bd-3e1525f4e3dd")
    aave_pts = aave_js.get("data", [])
    aave_df = pd.DataFrame(
        [
            {
                "date": str(p["timestamp"])[:10],
                "aave_susde_tvl": float(p.get("tvlUsd") or 0.0),
                "aave_susde_apy": float(p.get("apy") or 0.0),
            }
            for p in aave_pts
        ]
    ).groupby("date", as_index=False).last()
    daily_frames.append(aave_df)

    # Ethena sUSDe APY
    susde_js = get_json("https://yields.llama.fi/chart/66985a81-9c51-46ca-9977-42b4fe7bc6df")
    susde_pts = susde_js.get("data", [])
    susde_df = pd.DataFrame(
        [
            {
                "date": str(p["timestamp"])[:10],
                "susde_apy": float(p.get("apy") or 0.0),
                "susde_tvl": float(p.get("tvlUsd") or 0.0),
            }
            for p in susde_pts
        ]
    ).groupby("date", as_index=False).last()
    daily_frames.append(susde_df)

    # Jupiter Perps daily fees via DeFiLlama summary
    jlp_fee_js = get_json("https://api.llama.fi/summary/fees/jupiter-perpetual-exchange?dataType=dailyFees")
    jlp_fee_df = pd.DataFrame(
        [
            {
                "date": dt.datetime.fromtimestamp(int(t), dt.timezone.utc).strftime("%Y-%m-%d"),
                "jlp_daily_fees_usd": float(v),
            }
            for t, v in jlp_fee_js.get("totalDataChart", [])
        ]
    ).groupby("date", as_index=False).last()
    daily_frames.append(jlp_fee_df)

    # Hyperliquid daily fees via DeFiLlama summary
    hl_fee_js = get_json("https://api.llama.fi/summary/fees/hyperliquid?dataType=dailyFees")
    hl_fee_df = pd.DataFrame(
        [
            {
                "date": dt.datetime.fromtimestamp(int(t), dt.timezone.utc).strftime("%Y-%m-%d"),
                "hl_daily_fees_usd": float(v),
            }
            for t, v in hl_fee_js.get("totalDataChart", [])
        ]
    ).groupby("date", as_index=False).last()
    daily_frames.append(hl_fee_df)

    panel = daily_frames[0]
    for f in daily_frames[1:]:
        panel = panel.merge(f, on="date", how="outer")
    panel = panel[(panel["date"] >= "2025-09-15") & (panel["date"] <= "2025-10-31")].sort_values("date").reset_index(drop=True)
    return hlp_df, panel


def main() -> None:
    print("Fetching 1-minute event window: 2025-10-10 16:00 UTC .. 2025-10-11 08:00 UTC (960m)")
    frames = []

    binance_spot_syms = [
        "BTCUSDT", "ETHUSDT", "SOLUSDT",
        "USDEUSDT", "BNSOLSOL", "BNSOLUSDT", "WBETHETH", "WBETHUSDT",
        "USDCUSDT", "FDUSDUSDT",
    ]
    for sym in binance_spot_syms:
        df = fetch_binance_1m(sym, "spot")
        print(f"  binance_spot {sym:10s}: {len(df):4d} rows | min_low={df['low'].min():.4f}")
        frames.append(df)

    for sym in ["BTCUSDT", "ETHUSDT", "SOLUSDT"]:
        df = fetch_binance_1m(sym, "perp")
        print(f"  binance_perp {sym:10s}: {len(df):4d} rows | min_low={df['low'].min():.4f}")
        frames.append(df)

    for sym in ["USDEUSDT", "BTCUSDT", "ETHUSDT", "SOLUSDT"]:
        df = fetch_bybit_1m(sym)
        print(f"  bybit_spot   {sym:10s}: {len(df):4d} rows | min_low={df['low'].min():.4f}")
        frames.append(df)

    for inst in ["BTC-USDT", "ETH-USDT", "SOL-USDT"]:
        df = fetch_okx_1m(inst)
        print(f"  okx_spot     {inst:10s}: {len(df):4d} rows | min_low={df['low'].min():.4f}")
        frames.append(df)

    all_1m = pd.concat(frames, ignore_index=True)
    all_1m.to_csv(RAW / "oct10_1m_klines_all_venues.csv", index=False)
    print(f"\nSaved {len(all_1m):,} 1-minute kline rows across {all_1m[['venue','symbol']].drop_duplicates().shape[0]} series.")

    funding_df = fetch_binance_funding()
    funding_df.to_csv(RAW / "oct10_binance_funding_8h.csv", index=False)
    print(f"Saved {len(funding_df)} 8h funding rows.")

    hlp_df, defi_panel = fetch_defi_spillover()
    hlp_df.to_csv(RAW / "hlp_vault_alltime.csv", index=False)
    defi_panel.to_csv(RAW / "oct10_defi_spillover_daily.csv", index=False)
    print(f"Saved {len(hlp_df)} HLP vault rows and {len(defi_panel)} daily DeFi spillover rows.")


if __name__ == "__main__":
    main()
