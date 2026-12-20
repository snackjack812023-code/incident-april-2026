# V2.0 Feasibility Study: Pre-Registered Research Protocol

| Field | Value |
|---|---|
| Document ID | AURUM-RES-001 |
| Version | 1.0.0 |
| Status | Pre-registered on 2026-12-20, before any strategy result was computed |
| Owner | Quantitative Research Engineer |
| Related | CEO Directive V2.0 (item 5), [TRADING_STRATEGY.md](../docs/TRADING_STRATEGY.md), [RISK_MANAGEMENT_POLICY.md](../docs/RISK_MANAGEMENT_POLICY.md) |

This protocol fixes every strategy rule, parameter, data split, cost assumption and decision
criterion **before** the first backtest is run. Results are reported in full, including
variants that lose money. Nothing below is tuned after seeing results; any later change must
be a new protocol version with its own pre-registration date.

## 1. Questions

1. Q1: What net expectancy (R per trade, after costs) do simple, unoptimised intraday XAUUSD
   strategies achieve, in sample and out of sample?
2. Q2: How does expectancy change with trade frequency (1 to 5 trades per day)?
3. Q3: Does walk-forward parameter selection produce out-of-sample expectancy above zero?
4. Q4: Using the out-of-sample trades, what are the probabilities of reaching $6,000 from $300 in
   6 months, and of ruin, for each risk profile and drawdown limit (Monte Carlo, 10,000 paths or
   more per configuration)?

## 2. Data

| Item | Specification |
|---|---|
| Primary | HistData-format XAUUSD M1 bars, 2015-01-01 to 2026-01-09 (EST, UTC-5 fixed, converted to UTC) |
| Cross-check | Independent XAUUSD H1 set (Kaggle mirror), compared month by month |
| Spreads | Tick sample (bid/ask) from a raw-spread broker account, June to November 2025 |
| Status | **Third-party data, not broker-verified.** Results are indicative and must be re-run on the selected broker's MT5 data (Phase 2 / Phase 5) |
| Bars | M5 for execution, M15 for signals; trading day ends 22:00 UTC |
| Missing data | A day whose strategy window has fewer than 95% of the expected M5 bars is skipped (NO TRADE), never filled |

## 3. Common execution rules

- Signals use closed bars only. Entry at the **open of the next M5 bar**.
- Stop loss and take profit are checked on every M5 bar from the entry bar onwards. If one bar
  touches both, the **stop loss is assumed first** (conservative).
- One position at a time per strategy variant (single entry). Multiple entry and controlled
  pyramiding are not part of the baseline study.
- All positions are closed by 21:00 UTC (before the 22:00 UTC rollover), so swap is zero.
- R accounting: `D = |entry - stop|` in USD per ounce; `gross R = (exit - entry) x direction / D`;
  `net R = gross R - cost / D`.
- Round-trip cost per ounce (spread + commission + slippage): **Low $0.15, Base $0.30, High $0.60**.
  The Base level is used for all headline figures.

## 4. Strategies (fixed parameters)

### S1: Session opening-range breakout (ORB)

| Rule | Value |
|---|---|
| Sessions (UTC, fixed) | Asia 00:00-05:00, London 07:00-12:00, New York 13:00-18:00 |
| Opening range | High and low of the first 30 minutes (six M5 bars) of the session |
| Entry | First M5 close above the range high (long) or below the range low (short); entries allowed until 2 hours before session end; one trade per session |
| Stop distance | Distance to the opposite side of the range, clipped to [0.5, 1.5] x ATR14(M15) |
| Take profit | 1.5R |
| Time exit | Session end |
| Variants | S1-L (London, at most 1 trade/day), S1-LN (London + New York, at most 2), S1-ALN (all three, at most 3) |

### S2: M15 Donchian breakout (intraday trend)

| Rule | Value |
|---|---|
| Signal | M15 close above the highest high (long) or below the lowest low (short) of the previous N = 20 M15 bars |
| Window | Signals 07:00-19:00 UTC; flat by 21:00 UTC |
| Stop distance | 2.0 x ATR14(M15) |
| Take profit | 2.0R |
| Variants | at most k = 1, 3 or 5 trades per day (S2-k1, S2-k3, S2-k5) |
| Walk-forward grid | N in {10, 20, 40} x take profit in {1.5R, 2.0R, 3.0R} |

### S3: M15 RSI(2) mean reversion

| Rule | Value |
|---|---|
| Signal | RSI(2) of M15 closes below 10 (long) or above 90 (short) |
| Window | Signals 07:00-19:00 UTC; flat by 21:00 UTC |
| Stop distance | 1.5 x ATR14(M15) |
| Take profit | 1.0R; time stop after 8 M15 bars (2 hours) |
| Variants | at most k = 1, 3 or 5 trades per day (S3-k1, S3-k3, S3-k5) |
| Walk-forward grid | thresholds in {5/95, 10/90, 20/80} x take profit in {0.75R, 1.0R, 1.5R} |

## 5. Splits and walk-forward

| Split | Period |
|---|---|
| In sample (IS) | 2015-01-01 to 2020-12-31 |
| Out of sample (OOS) | 2021-01-01 to 2026-01-09 |
| Walk-forward | Train 24 months, test the next 6 months, step 6 months; first test window 2017-01. In each train window the grid combination with the highest net expectancy (minimum 30 trades) is selected and applied unchanged to the test window. Test-window trades are concatenated (WFA-OOS) |

## 6. Metrics

Trades, trades per trading day, win rate, average win and loss (R), net expectancy (R per trade),
profit factor, t-statistic of the mean net R, maximum consecutive losses, share of profitable OOS
years, median stop distance (USD/oz), walk-forward efficiency (WFA-OOS expectancy divided by the
mean train expectancy of the selected combinations).

## 7. Decision criteria (fixed now)

A variant shows **evidence of edge** only if all hold at Base cost:

1. OOS net expectancy > 0 with t-statistic >= 2.0;
2. OOS profit factor >= 1.10;
3. at least 60% of OOS calendar years profitable;
4. for S2 and S3, WFA-OOS net expectancy > 0.

Eleven variants plus two walk-forward runs are tested, so a single pass is treated with caution
(multiple-testing risk). Passing is evidence for further research only; it is **not** approval
to trade. Any strategy proposed for demo must pass the full Phase 5 process on broker data.

## 8. Monte Carlo (Q4)

- Parametric model: risk profile x trades per day x drawdown limit x edge scenario, with costs
  tied to stop distance and lot rounding by account type (see [monte_carlo.py](monte_carlo.py)).
- Empirical bootstrap: OOS trades of each variant are resampled **by trading day** (all trades of
  a day kept together) into 126-trading-day paths.
- At least 10,000 paths per configuration, fixed random seed, common random numbers across
  configurations.
- Outputs: probability of reaching $6,000 within 6 months, probability of ruin (drawdown limit
  breached), probability of ending below $300, median and worst-case ending equity, maximum
  drawdown, expected net profit after AI cost, recovery time, risk-adjusted return.
- Configurations are **not** ranked by profit alone; the report shows the full trade-off.
