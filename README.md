# Paper #18 — Anatomy of a Cross-Margin Contagion: Minute-by-Minute Forensics of the October 10, 2025 Crypto Liquidation Cascade

**Author:** Dr. Tsz Leung Lam (*Independent Researcher, Hong Kong*)  
**Portfolio:** [GitHub](https://github.com/jlam000) · [Research Website](https://jlam000.github.io)

## Headline Empirical Findings (`19,200` 1-Minute Bars · `20` Series · `4` Venues + `6` DeFi Architectures)

1. **Two-Wave Contagion Separation (`+23 to +34 min` Lag):**
   - **Wave 1 (`21:19–21:21 UTC`):** Global spot and perpetual benchmarks (`Binance`, `Bybit`, `OKX`) bottomed synchronously at **`21:20 UTC`** (`BTC -12.3%..-13.0%`, `ETH -14.1%..-15.6%`, `Binance SOL Perp -31.14%` at `21:21 UTC`, `-2,111 bps` below Binance `SOL` spot).
   - **Wave 2 (`21:35–22:29 UTC`):** 23–34 minutes *after* `BTC`/`ETH` bottomed, Binance's unified-margin yield collaterals collapsed sequentially: `BNSOL/USDT` (`-84.19%` @ `21:43`, `847.6x` vol), `wBETH/USDT` (`-90.02%` @ `21:44`, `864.5x` vol), `wBETH/ETH` (`-81.34%` @ `21:44`, `+24m`), `BNSOL/SOL` (`-88.04%` @ `21:52`, `+32m`), and `Binance USDe/USDT` (`-35.00%` to `\$0.6500` @ `21:54`, `+34m`, `58.5x` vol).
2. **H1 Cross-Collateral Diff-in-Diff (`N = 4,800` asset-minutes):** Relative to fiat stablecoin placebos on Binance (`USDC -1.50%`, `FDUSD -1.99%`), yield collaterals had zero Wave 1 excess dislocation before exploding **`+2,034.4 bps` (`t = +3.37`, HAC-10)** on intrabar lows (`+1,563.7 bps`, `t = +3.77` on closes) during Wave 2.
3. **H2 Cross-Venue Oracle Localization:** `Bybit USDe/USDT` bottomed at `\$0.9207` (`-7.93%`) at `21:28 UTC` and stayed near par while `Binance USDe/USDT` hit a **`-3,402.0 bps` peak discount (`-1,091.5 bps` Wave 2 mean, `t = -3.41`)** at `21:54 UTC`.
4. **H3 Wave 2 Domino Granger Causality & Fast Re-Peg:** `wBETH/ETH -> BNSOL/SOL` exhibits explosive minute-level Granger causality (**`F(5) = 14.04`, $p = 2.06 \times 10^{-11}$; `F(10) = 29.74`**, `+2 min` lag). Post-trough AR(1) re-peg half-lives: `2.83m` (`BNSOL/SOL`), `5.82m` (`Binance USDe`), `6.41m` (`wBETH/ETH`).
5. **H4 Cross-Architecture Spillover:** `Hyperliquid HLP` captured **`+\$41.44M` (`+9.70%`)** 14d PnL and **`+45.30%`** 7d TVL inflows; `Aave v3 sUSDe` (CAPO oracle) suffered **zero** forced depeg liquidations; `Binance BNSOL` lost **`-33.28%`** 7d TVL (`-\$927.6M`) as `SOL` 8h funding hit **`-331.5% APR`**.
6. **H5 Strictly Causal Latency Backtest:** Net of `70–220 bps` stress costs, `wBETH/ETH` nets `+364.1%` (`L=1m`) decaying to `+29.8%` (`L=15m`), while multi-minute cascades (`BNSOL/SOL`) peak at `+340.4%` (`L=5m`).

## Repository Structure

- `scripts/01_fetch_all_data.py` — Live 1-minute Binance/Bybit/OKX + 8h funding + Hyperliquid/DeFiLlama data ingestion
- `scripts/02_econometrics.py` — Tables 1–6 (Timeline, H1 TWFE DiD, H2 Cross-Venue Oracle DiD, H3 Granger/AR(1), H4 Architecture Spillover, H5 Causal Latency Backtest)
- `scripts/03_make_figures.py` — 5 publication-grade 300-DPI figures (`figures/`)
- `paper/PAPER.md`, `paper/PAPER.pdf`, `paper/arxiv/arxiv_submission.tar.gz` — Full manuscript & arXiv bundle
- `tests/test_oct10_contagion.py` — Automated quantitative invariant test suite (`4/4` passing)

## Quickstart

```bash
python run_all.py
pytest -v
```
