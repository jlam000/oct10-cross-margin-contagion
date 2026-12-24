# Anatomy of a Cross-Margin Contagion: Minute-by-Minute Forensics of the October 10, 2025 Crypto Liquidation Cascade

**Dr. Tsz Leung Lam**  
*Independent Researcher, Hong Kong*  
`https://github.com/jlam000` · `https://jlam000.github.io`  
*December 2026*

---

## Abstract

We conduct a minute-by-minute empirical forensic analysis of the October 10, 2025 cryptocurrency liquidation cascade using `19,200` synchronous 1-minute orderbook bars (`20` price series across Binance Spot, Binance Perpetuals, Bybit Spot, and OKX Spot over `2025-10-10 16:00 UTC .. 2025-10-11 08:00 UTC`), `126` 8-hour perpetual funding observations, and cross-architecture DeFi TVL and vault PnL histories (`Hyperliquid HLP`, `Jupiter JLP`, `Drift`, `Aave v3 sUSDe`, `Ethena USDe`, and `Binance BNSOL`). We uncover a stark **two-wave contagion structure** separated by **23 to 34 minutes**. In **Wave 1 (`21:19–21:21 UTC`)**, global spot and perpetual markets synchronized to the exact minute (`21:20 UTC`): `BTC` fell `-12.3%` to `-13.0%` and `ETH` fell `-14.1%` to `-15.6%` across Binance, Bybit, and OKX, while `Binance SOL` perpetuals suffered a `-31.14%` liquidation air-pocket (`-2,111 bps` below Binance `SOL` spot). In **Wave 2 (`21:35–22:29 UTC`)**, long after `BTC` and `ETH` had stabilized, Binance's three unified-margin yield-bearing collaterals collapsed sequentially: `BNSOL/USDT` (`-84.19%` at `21:43 UTC`, `847.6x` volume surge), `wBETH/ETH` (`-81.34%` at `21:44 UTC`, `+24 min` lag, `221.5x` volume), `BNSOL/SOL` (`-88.04%` at `21:52 UTC`, `+32 min` lag), and `Binance USDe/USDT` (`-35.00%` to `\$0.6500` at `21:54 UTC`, `+34 min` lag, `58.5x` volume).

Two formal difference-in-differences identifications isolate the mechanism as a **localized spot-orderbook collateral oracle spiral**. First, relative to fiat-backed stablecoin placebos on the *same exchange* (`USDC -1.50%`, `FDUSD -1.99%`), Binance yield collaterals exhibited zero excess dislocation during Wave 1 (`BNSOL +5.7 bps`, `wBETH -11.8 bps`) before exploding by `+2,034.4 bps` (`t = +3.37`, HAC-10) on intrabar lows (`+1,563.7 bps`, `t = +3.77` on minute closes) during Wave 2. Second, comparing the *same synthetic dollar* across venues, `Bybit USDe/USDT` bottomed at `\$0.9207` (`-7.93%`) at `21:28 UTC` during Wave 1 and stayed near par while `Binance USDe/USDT` fell to a `-3,402.0 bps` peak cross-venue discount (`-1,091.5 bps` Wave 2 mean, `t = -3.41`) at `21:54 UTC`. Minute-level Granger tests confirm an internal Wave 2 domino chain from `wBETH/ETH -> BNSOL/SOL` (`F(5) = 14.04`, $p = 2.06 \times 10^{-11}$; `F(10) = 29.74`, `+2 min` lag). Across market architectures, `Hyperliquid HLP` (multi-CEX median oracle + active CLOB liquidation engine) captured `+\$41.44M` (`+9.70%`) 14-day PnL and `+45.30%` 7-day TVL inflows, `Aave v3 sUSDe` (CAPO internal-exchange-rate oracle) suffered zero forced depeg liquidations, whereas `Binance BNSOL` lost `-33.28%` TVL (`-\$927.6M`). Strictly causal minute-level dislocation-capture backtests document steep execution-latency and falling-knife sensitivity across `1m–15m` delays net of `70–220 bps` stress costs.

---

## 1. Introduction & Institutional Mechanism

Modern crypto prime-brokerage and unified-margin engines increasingly permit traders to post yield-bearing wrapper tokens—synthetic dollars (`Ethena USDe`) and liquid staking tokens (`BNSOL`, `wBETH`)—as cross-margin collateral against leveraged perpetual futures. While capital-efficient in tranquil regimes, cross-margin collateralization introduces an acute endogenous fragility whenever an exchange marks collateral value directly to its own **local spot orderbook** rather than to an underlying redemption net asset value (NAV) or cross-venue oracle.

During an initial directional liquidation shock, leveraged portfolios holding yield-bearing collateral face margin calls. When the matching engine forcibly liquidates `wBETH`, `BNSOL`, or `USDe` into thin local spot books, the resulting spot price print immediately lowers the mark-to-market collateral value of *every other* unified-margin account holding that same asset—triggering a **self-reinforcing oracle-feedback spiral** (*forced sell $\rightarrow$ spot print collapses $\rightarrow$ collateral haircut spirals $\rightarrow$ next wave of liquidations*). Crucially, this mechanism predicts two sharp, testable empirical signatures:
1. **Delayed Secondary Cascade (Two-Wave Separation):** Collateral depegs should erupt *after* global benchmark prices (`BTC`, `ETH`, `SOL`) have already absorbed the initial macro shock and begun recovering, as cross-margin maintenance ratios breach sequentially.
2. **Double-Placebo Localization:** Both (a) non-yield fiat stablecoins on the *same exchange* (`USDC`, `FDUSD`) and (b) the *identical yield token* trading on an *unlinked venue* (`Bybit USDe/USDT`) or backed by an *internal-exchange-rate oracle* (`Aave v3 sUSDe` CAPO) should remain insulated from the Wave 2 spiral.

The October 10, 2025 crypto liquidation cascade provides the cleanest natural experiment in digital-asset microstructure history to test this mechanism at 1-minute resolution.

---

## 2. Data & Experimental Design

All datasets are collected strictly from live public exchange and protocol APIs (`scripts/01_fetch_all_data.py`), with zero interpolation or synthetic fills:

- **1-Minute Multi-Venue Orderbook Panel (`19,200` rows):** Exact 1-minute OHLCV candles from `2025-10-10 16:00 UTC` through `2025-10-11 07:59 UTC` (`960` aligned minutes per series) across `20` series:
  - *Binance Spot (`10` pairs):* `BTCUSDT`, `ETHUSDT`, `SOLUSDT`, `USDEUSDT`, `BNSOLSOL`, `BNSOLUSDT`, `WBETHETH`, `WBETHUSDT`, `USDCUSDT`, `FDUSDUSDT`.
  - *Binance USD-M Perpetuals (`3` pairs):* `BTCUSDT`, `ETHUSDT`, `SOLUSDT`.
  - *Bybit Spot Placebos (`4` pairs):* `USDEUSDT`, `BTCUSDT`, `ETHUSDT`, `SOLUSDT`.
  - *OKX Spot Placebos (`3` pairs):* `BTC-USDT`, `ETH-USDT`, `SOL-USDT`.
- **Perpetual Funding Panel (`126` rows):** Binance 8-hour funding rates for `BTCUSDT`, `ETHUSDT`, and `SOLUSDT` over `2025-10-05 .. 2025-10-18`.
- **Cross-Architecture DeFi Spillover Panel (`47` daily rows + `106` HLP vault observations):** Direct `Hyperliquid HLP` vault PnL/account value (`api.hyperliquid.xyz/info`) combined with DeFiLlama TVL and fee histories for `Hyperliquid HLP`, `Jupiter JLP`, `Drift Protocol`, `Aave v3 sUSDe` (CAPO oracle), `Ethena USDe`, and `Binance BNSOL`.

We partition the 16-hour event window into four non-overlapping regimes: **Pre-Shock Calm** (`16:00–20:59 UTC`, `300m`), **Wave 1: Global Shock** (`21:00–21:34 UTC`, `35m`), **Wave 2: Binance Oracle Spiral** (`21:35–22:29 UTC`, `55m`), and **Post-Repeg Aftermath** (`22:30–07:59 UTC`, `570m`). Peg baselines equal `1.0000` for USD stablecoins, the calm `16:00–19:59 UTC` median exchange rate for `BNSOL/SOL` (`1.0757`) and `wBETH/ETH` (`1.0785`), and the `20:00 UTC` open for directional assets.

---

## 3. Empirical Results

### 3.1 The Two-Wave Contagion Timeline

![Figure 1: Two-Wave Contagion Timeline](../figures/fig1_two_wave_timeline.png)

**Table 1** reports the exact minute-level chronology across all `20` series. Every global benchmark (`Binance Perp`, `Binance Spot`, `Bybit Spot`, and `OKX Spot` for `BTC` and `ETH`) bottomed at the **exact same minute: `21:20 UTC`** (`lag = 0 min`). `BTC` dropped `-12.28%` to `-13.00%` and `ETH` dropped `-14.07%` to `-15.61%`, while `Binance SOL` perpetuals crashed `-31.14%` (`\$141.28`) at `21:21 UTC` (`+1 min`).

In dramatic contrast, **Wave 2 erupted 23 to 34 minutes later**—after `BTC` had already bounced back within `-5%` of its pre-crash open—solely across Binance's three unified-margin yield collaterals: `BNSOL/USDT` (`\$34.90`, `-84.19%` at `21:43 UTC`, **`847.6x`** volume surge), `wBETH/USDT` (`\$430.65`, `-90.02%` at `21:44 UTC`, **`864.5x`** volume surge), `wBETH/ETH` (`0.2012 ETH`, `-81.34%` at `21:44 UTC`, `+24 min`), `BNSOL/SOL` (`0.1286 SOL`, `-88.04%` at `21:52 UTC`, `+32 min`), and `Binance USDe/USDT` (`\$0.6500`, `-35.00%` at `21:54 UTC`, `+34 min`, **`58.5x`** volume surge).

| Series | Group | Min Low | Trough UTC | Lag vs. BTC Perp (min) | Max Intrabar DD (%) | Max Close DD (%) | 3h Vol Surge (x) | Re-Peg HL (min) |
|---|---|---:|:---:|---:|---:|---:|---:|---:|
| Binance Perp BTC/USDT | Wave 1: Global Perp | 101,516.50 | 21:20 | 0 | -12.94 | -11.29 | 4.04 | — |
| Binance Perp ETH/USDT | Wave 1: Global Perp | 3,400.00 | 21:20 | 0 | -14.89 | -12.99 | 3.99 | — |
| Binance Perp SOL/USDT | Wave 1: Global Perp | 141.28 | 21:21 | +1 | -31.14 | -27.61 | 4.20 | — |
| Binance Spot BTC/USDT | Wave 1: Global Spot | 102,000.00 | 21:20 | 0 | -12.57 | -10.87 | 6.14 | — |
| Binance Spot SOL/USDT | Wave 1: Global Spot | 168.79 | 21:28 | +8 | -17.79 | -17.00 | 5.28 | — |
| OKX Spot SOL/USDT | Wave 1: Cross-Venue | 144.82 | 21:20 | 0 | -29.47 | -29.15 | 9.56 | — |
| Binance Spot BNSOL/USDT | Wave 2: Yield Collat | 34.90 | 21:43 | **+23** | **-84.19** | -80.98 | **847.61** | — |
| Binance Spot wBETH/USDT | Wave 2: Yield Collat | 430.65 | 21:44 | **+24** | **-90.02** | -88.42 | **864.45** | — |
| Binance Spot wBETH/ETH | Wave 2: Yield Collat | 0.2012 | 21:44 | **+24** | **-81.34** | -78.06 | **221.48** | **6.41** |
| Binance Spot BNSOL/SOL | Wave 2: Yield Collat | 0.1286 | 21:52 | **+32** | **-88.04** | -87.91 | **32.08** | **2.83** |
| Binance Spot USDe/USDT | Wave 2: Yield Collat | 0.6500 | 21:54 | **+34** | **-35.00** | -33.49 | **58.51** | **5.82** |
| Bybit Spot USDe/USDT | Placebo: Cross-Venue | 0.9207 | 21:28 | +8 | -7.93 | -5.96 | 16.07 | 4.60 |
| Binance Spot USDC/USDT | Placebo: Fiat Stable | 0.9850 | 21:46 | +26 | -1.50 | -0.53 | 5.88 | 40.78 |
| Binance Spot FDUSD/USDT | Placebo: Fiat Stable | 0.9801 | 21:31 | +11 | -1.99 | -1.03 | 4.48 | 68.78 |

### 3.2 Hypothesis 1: Cross-Collateral Diff-in-Diff (Yield Collaterals vs. Fiat Placebos)

![Figure 3: H1 Cross-Collateral Diff-in-Diff and Volume Surge](../figures/fig3_cross_collateral_did_and_volume.png)

To isolate collateral design from exchange-wide matching-engine congestion, **Table 2** estimates exact two-way fixed-effects (Asset FE + Minute FE, `N = 4,800` asset-minutes) difference-in-differences regressions comparing Binance's three yield-bearing collaterals (`USDe/USDT`, `BNSOL/SOL`, `wBETH/ETH`) against Binance's two fiat-backed stablecoin placebos (`USDC/USDT`, `FDUSD/USDT`), reporting Newey-West HAC-10 $t$-statistics on the minute-level treatment-minus-control spread.

During **Wave 1 (`21:00–21:34 UTC`)**, `BNSOL/SOL` (`+5.66 bps`, `t = +0.92`) and `wBETH/ETH` (`-11.79 bps`, `t = -1.66`) exhibited *no* excess dislocation relative to fiat stablecoins, and the pooled Wave 1 estimate (`+118.24 bps`, `t = +1.85`) is statistically insignificant at the 5% level. During **Wave 2 (`21:35–22:29 UTC`)**, however, the pooled excess dislocation explodes by **`+2,034.44 bps` (`t = +3.37`, $p = 0.0008$)** on intrabar lows and **`+1,563.72 bps` (`t = +3.77`, $p = 0.0002$)** on minute closes—driven uniformly across `wBETH/ETH` (`+2,560.36 bps`, `t = +3.04`), `BNSOL/SOL` (`+2,379.88 bps`, `t = +3.16`), and `USDe/USDT` (`+1,163.09 bps`, `t = +3.36`).

| Specification | Outcome | Wave 1 DiD (bps) | $t_{\text{W1}}$ (HAC-10) | Wave 2 DiD (bps) | $t_{\text{W2}}$ (HAC-10) | Post DiD (bps) | $R^2$ |
|---|---|---:|---:|---:|---:|---:|---:|
| Pooled Yield (`USDe+BNSOL+wBETH`) vs. Fiat | `|Low Disloc|` | +118.24 | +1.85 | **+2,034.44** | **+3.37** | +147.84 | 0.440 |
| Pooled Yield (`USDe+BNSOL+wBETH`) vs. Fiat | `|Close Disloc|` | +94.98 | +1.80 | **+1,563.72** | **+3.77** | +139.96 | 0.464 |
| `USDe/USDT` vs. Fiat Placebos | `|Low Disloc|` | +360.86 | +1.86 | **+1,163.09** | **+3.36** | +13.51 | 0.431 |
| `BNSOL/SOL` vs. Fiat Placebos | `|Low Disloc|` | +5.66 | +0.92 | **+2,379.88** | **+3.16** | +235.03 | 0.341 |
| `wBETH/ETH` vs. Fiat Placebos | `|Low Disloc|` | -11.79 | -1.66 | **+2,560.36** | **+3.04** | +194.98 | 0.335 |

### 3.3 Hypothesis 2: Cross-Venue Oracle Localization & Perp-Spot Basis Dislocation

![Figure 2: Cross-Venue Oracle Localization and Perp-Spot Basis](../figures/fig2_cross_venue_oracle_localization.png)

If `USDe`'s `-35.0%` crash reflected fundamental insolvency of Ethena's delta-neutral backing, the identical token should have traded near `\$0.65` across all major venues. **Table 3** disproves fundamental contagion decisively. Pre-shock, `Binance USDe` and `Bybit USDe` traded within `-0.07 bps` of parity. During Wave 2 (`21:35–22:29 UTC`), `Binance USDe` collapsed to an average **`-1,091.53 bps` discount below Bybit (`t = -3.41`)** on intrabar lows (`-950.20 bps`, `t = -3.10` on minute closes), peaking at **`-3,402.0 bps` (`-34.02 pp`) at `21:54 UTC`** (`\$0.6500` on Binance vs. `\$0.9902` on Bybit!).

Simultaneously, Panel B of Figure 2 exposes a massive **Wave 1 perpetual liquidation air-pocket in Solana**: `Binance SOL Perp` crashed **`-2,111.1 bps` (`-21.11%`) below Binance `SOL` Spot at `21:20 UTC`** (`-1,775.4 bps` on minute close), whereas `BTC` and `ETH` perp-spot bases remained tightly bounded (`-51.4 bps` and `-270.8 bps` on minute closes).

| Spread Pair | Pre-Shock Mean (bps) | Wave 1 Mean (bps) | Wave 2 Mean (bps) | $t_{\text{W2}}$ (HAC-10) | Peak Disloc (bps) | Peak UTC |
|---|---:|---:|---:|---:|---:|:---:|
| Binance `USDe` minus Bybit `USDe` (Low) | -0.07 | -195.14 | **-1,091.53** | **-3.41** | **-3,402.0** | 21:54 |
| Binance `USDe` minus Bybit `USDe` (Close) | -0.39 | -152.00 | **-950.20** | **-3.10** | **-3,129.0** | 21:44 |
| Binance `BTC` Perp minus Spot (Close) | -4.51 | +5.30 | -4.81 | -0.15 | -51.4 | 21:19 |
| Binance `ETH` Perp minus Spot (Close) | -6.16 | +5.18 | -16.90 | -0.89 | -270.8 | 21:56 |
| Binance `SOL` Perp minus Spot (Low) | -7.36 | **-369.91** | -81.28 | -2.91 | **-2,111.1** | 21:20 |
| Binance `SOL` Perp minus Spot (Close) | -6.73 | **-232.18** | -77.84 | -3.38 | **-1,775.4** | 21:20 |
| Binance minus Bybit `BTC` Spot (Close) | +0.35 | +2.64 | +8.71 | +2.56 | -15.5 | 21:18 |

### 3.4 Hypothesis 3: Minute-Level Granger Causality & Re-Peg Half-Lives

**Table 4** tests 1-minute Granger causality across the `180`-minute crisis core (`20:30–23:30 UTC`) and measures level cross-correlation peak lags:
- **Wave 1 Synchronous Transmission:** `BTC_Perp -> SOL_Perp` shows strong short-lag Granger causality (`F(5) = 7.38`, $p = 2.91 \times 10^{-6}$) with peak level correlation `0.939` at `-1 min`.
- **Delayed Wave 1 $\rightarrow$ Wave 2 Decoupling:** Neither `BTC_Perp -> wBETH_ETH` (`F(5) = 0.28`, $p = 0.925$) nor `SOL_Perp -> BNSOL_SOL` (`F(5) = 0.67`, $p = 0.646$) exhibits short-horizon 5-minute Granger causality—precisely because their level cross-correlations peak at **`+26 minutes` (`r = 0.814`)** and **`+31 minutes` (`r = 0.786`)**!
- **Internal Wave 2 Domino Cascade:** Once `wBETH/ETH` broke at `21:43–21:44 UTC`, it violently Granger-caused `BNSOL/SOL` (`F(5) = 14.04`, $p = 2.06 \times 10^{-11}$; **`F(10) = 29.74`**, peak lag **`+2 min`**, `r = 0.831`) and predicted `Binance USDe` at 10-minute horizons (`F(10) = 3.92`), confirming sequential cross-margin liquidation contagion across the three yield collaterals.
- **Fast Mechanical Re-Peg:** Once forced selling exhausted, AR(1) post-trough re-peg half-lives (Figure 5, Panel A) were remarkably short: **`2.83 minutes`** for `BNSOL/SOL`, **`4.60 minutes`** for `Bybit USDe`, **`5.82 minutes`** for `Binance USDe`, and **`6.41 minutes`** for `wBETH/ETH`.

### 3.5 Hypothesis 4: Cross-Architecture Systemic Spillover (CEX vs. DeFi)

![Figure 4: Cross-Architecture TVL Flows and Perp Funding Capitulation](../figures/fig4_defi_spillover_architectures.png)

**Table 5** contrasts the 7-day aftermath (`Oct 9 -> Oct 16, 2025`) across six market architectures:
1. **CEX Unified-Margin Spot-Oracle (`Binance BNSOL / USDe / wBETH`):** Binance `SOL` 8-hour perpetual funding capitulated to **`-331.5% APR`**, and `Binance BNSOL` suffered a **`-33.28%` 7-day TVL outflow** (`\$2,787.3M -> \$1,859.7M`, `-\$927.6M`).
2. **Active On-Chain CLOB Vault (`Hyperliquid HLP`):** Shielded by a multi-CEX median oracle and active backstop liquidation matching, `HLP` realized a **`+\$41.44M` (`+9.70%`) 14-day PnL windfall** and attracted **`+45.30%` 7-day flight-to-quality TVL inflows** (`\$385.8M -> \$560.6M`).
3. **Passive Oracle Pool (`Jupiter JLP`) & Solana Cross-Margin (`Drift`):** Despite `Jupiter` earning `\$9.94M` single-day fees (`6.8x` baseline), passive inventory drawdown drove `-13.40%` JLP TVL outflows (`-\$274.4M`), while `Drift` contracted `-10.19%`.
4. **Oracle-Insulated DeFi Lending (`Aave v3 sUSDe` CAPO):** Because Aave v3 prices `sUSDe` using a hard-capped internal `sUSDe/USDe` exchange-rate oracle rather than Binance's spot book, it experienced **zero forced depeg liquidations** on Oct 10 (Oct 11 TVL `\$1,200.4M` vs. Oct 9 `\$1,302.3M`, orderly `-10.03%` 7-day deleveraging as `sUSDe` APY compressed from `5.46%` to `2.43%`).

### 3.6 Hypothesis 5: Strictly Causal Dislocation-Capture & Execution Latency

![Figure 5: Post-Trough Re-Peg Convergence and Causal Latency Alpha](../figures/fig5_repeg_and_latency_alpha.png)

**Table 6** evaluates a strictly causal dislocation-capture rule: enter at minute $t$ **open** whenever minute $(t - L)$ **close** breaches `-200 bps` or `-500 bps`, and exit at minute $s$ **open** once minute $(s - 1)$ close recovers within `-25 bps`, net of `70 bps` (`20 bps` fee + `50 bps` slippage) and `220 bps` (`20 bps` fee + `200 bps` stress slippage) round-trip costs across latencies $L \in \{1, 2, 5, 10, 15\}$ minutes.

Two structural findings emerge. First, on an instantaneous snap-break (`wBETH/ETH`), speed is strictly monotonic: `L = 1m` (`21:44` open `0.2300 ETH`) nets **`+364.13%`** (`+362.63%` at `220 bps` stress cost), decaying to `+93.68%` at `L = 5m` and `+29.84%` at `L = 15m`. Second, on multi-minute cascading liquidations (`BNSOL/SOL` and `USDe/USDT`), naive `L = 1m` triggers suffer **falling-knife timing risk**: `BNSOL/SOL` catches only `+4.17%` at `L = 1m` (`21:44` open `1.0129`) before peaking at **`+340.41%` (`L = 5m`, `21:48` open `0.2408`)** and `+194.68%` (`L = 10m`), while `USDe (-500bp)` peaks at `+18.06%` (`L = 15m`, entering at `21:37` Wave 2 onset at `\$0.8400`).

---

## 4. Policy & Risk-Management Implications

1. **Redemption-Anchored / Cross-Venue Collaterals Oracles:** Unified-margin engines must never mark yield-bearing wrappers (`USDe`, `BNSOL`, `wBETH`) exclusively to thin local spot orderbooks. Adopting Aave-style CAPO redemption-rate bounds or cross-venue median indices eliminates the endogenous Wave 2 feedback loop entirely.
2. **Circuit Breakers & Haircut Decoupling:** Dynamic liquidation haircuts should distinguish between **fundamental underlying crashes** (Wave 1 `BTC/ETH/SOL`) and **local wrapper basis dislocations** (Wave 2 `wBETH/ETH`, `BNSOL/SOL`, `USDe/USDT`).
3. **Portfolio Allocation Across Market Architectures:** Active CLOB liquidation engines (`Hyperliquid HLP`) exhibit positive convexity to liquidation cascades (`+9.70%` windfall), providing a structural tail-risk hedge against passive LP pools and CEX cross-margin collateral exposure.

---

## 5. Reproducibility

Run `python run_all.py` to fetch all `19,200` 1-minute bars, `126` funding records, and DeFi histories, regenerate Tables 1–6 and Figures 1–5, and run `pytest -v` (`4/4` quantitative invariants passing).
