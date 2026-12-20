# V2.0 Feasibility Study: $300 to $6,000 in 6 Months

| Field | Value |
|---|---|
| Document ID | AURUM-RES-002 |
| Version | 1.0.0 |
| Status | Final draft for CEO review |
| Owner | Quantitative Research Engineer |
| Protocol | [PROTOCOL.md](PROTOCOL.md) (AURUM-RES-001 v1.0.0, committed before any result was computed) |
| Inputs | Third-party XAUUSD data (§2); code in this folder; results in [results/](results/) |
| Reproduction | [README.md](README.md) |
| Date | 2026-12-20 |

## 1. Summary

**Question (CEO Directive V2.0 item 5).** Can the company grow $300 to $6,000 within 6 months
(126 trading days) under the V2.0 risk profiles, and with what probability of reaching the target and
of ruin?

**Answer.** Not with any strategy we can support with evidence today, and not credibly even with a
very good one.

1. **The target needs +2.41% compounded per trading day** for 126 days (a factor of 20). Annualised,
   that is a factor of 400.
2. **No pre-registered baseline strategy has an edge after costs.** Nine strategy variants on
   eleven years of data lost between −0.037R and −0.134R per trade out of sample at the base cost
   (§4). Walk-forward selection did not help.
3. **With the observed trades, the probability of reaching $6,000 is 0.00%** in every one of the 360
   bootstrap configurations the V2.0 policy permits (15 trade sets × 6 risk levels × the permitted
   drawdown limits, 10,000 paths each). Even the 720 reference configurations without the protection
   stack or without a limit reach at most 0.01%, one path in 10,000. Under the permitted rules, 62% to
   99% of paths end below $300, and the expected net profit after the AI budget is −$32 to −$100 on
   $300 (§5.1).
4. **Even with hypothetical positive edges**, the permitted configurations reach the target with at
   most 0.27% probability at +0.10R per trade, 9.2% at +0.20R and 54.7% at +0.30R. Those last two need
   the Extreme Research profile, 4–5 trades per day and a 30% drawdown limit (§5.2).
5. **Required edge.** A 10% chance needs about **+0.25R net per trade at 3–5 trades per day**. That is
   a trade stream with an annualised Sharpe ratio of about 5.5 to 7. Sustained Sharpe ratios above
   about 2 are rare even among professional directional strategies. A 50% chance needs +0.30R to
   +0.35R, a Sharpe ratio of about 8 to 10 (§5.4).
6. **The protection stack works, and it conflicts with the target.** At zero edge, 2% risk, a 20%
   limit and 5 trades per day, it cuts the probability of hitting the drawdown limit from 99.9% to
   53%. It also cuts the chance of reaching the target. A target that needs the protections switched
   off is not a target the company should pursue (§5.3).
7. **The binding constraint is the edge,** not the risk level, the number of trades or the capital.
   With zero or negative edge, more risk and more trades only lose money faster.

**Recommendation.** Treat $6,000 in 6 months as not credible. Re-state the objective as a research
programme: first find a strategy with a validated edge on broker data (Phase 5), then set growth
targets from its measured distribution. The alternatives and their probabilities are in §6. They
work only if a real edge is found first.

## 2. Data

| Item | Detail |
|---|---|
| Primary data | XAUUSD M1 bars in HistData format, 2015-01-01 23:01 to 2026-01-09 21:58 UTC: 3,853,086 rows as loaded, 3,852,666 after removing duplicates (Hugging Face dataset `fokan/xauusd-2009-2026`, files 2015–2026). Timestamps EST (UTC−5, no DST) converted to UTC |
| Cleaning | 420 duplicate timestamps removed, 7 out-of-order rows sorted, 0 OHLC violations, 2 moves above 2% between bars at most 5 minutes apart (counted, not removed) |
| Gaps over 30 minutes | 3,409: 583 weekends or holidays, 2,191 daily breaks, 635 unexpected (557 of them in 2023, whose file holds 13% fewer bars than a typical year; median unexpected gap 61 minutes, about 1,012 hours in total). Days with < 95% of the expected bars in a strategy window are skipped, never filled |
| Cross-check | Independent H1 set (Hugging Face mirror `ZombitX64/xauusd-gold-price-historical-data-2004-2025` of a Kaggle dataset; ends 2025-09-30). 127 months compared: best offset +2 h in 126 months, median absolute close difference $0.07 (0.46 bp), worst month 2020-04 (1.11 bp), hourly log-return correlation 0.962 |
| Spreads | Bid/ask ticks from a raw-spread account on 26 single trading days, about one per week, 2025-06-02 to 2025-11-27 (Hugging Face dataset `Snail000/Tickmill-XAUUSD-Ticks`), 5,750,848 ticks: median spread $0.07, 90th percentile $0.13 (liquid hours $0.08); $0.48 median in the first server hour after the daily rollover. Commission is not included in these spreads |
| Volatility | Median ATR14 in 2025 (price ≈ $3,345): M5 $2.69, M15 $4.88, H1 $10.09, D1 $50.07. January 2026 (≈ $4,450): M5 $4.11, M15 $7.52, H1 $16.08, D1 $91.21. Annualised volatility 19.1% (2025) and 18.1% (January 2026) |
| Status | **Third-party data, not verified against the selected broker.** Every conclusion must be re-checked on the broker's MT5 history, spreads and commissions in Phase 5 |

Detailed outputs: [results/data_quality.json](results/data_quality.json) and
[results/volatility_spreads.json](results/volatility_spreads.json).

## 3. Method

**Backtests** ([backtest_baselines.py](backtest_baselines.py)) follow PROTOCOL.md exactly: signals on
closed bars, entry at the next M5 open, stop loss assumed first when a bar touches both levels, gaps
filled at the open, everything flat by 21:00 UTC (no swap), and costs of $0.15, $0.30 and $0.60 per
ounce round trip (spread + commission + slippage). In-sample 2015–2020, out-of-sample 2021-01-01 to
2026-01-09, walk-forward 24-month train / 6-month test.

**Monte Carlo** ([monte_carlo.py](monte_carlo.py)): 10,000 paths per configuration, 126 trading days,
fixed seed 20261220, common random numbers across configurations. 3,224 configurations were reported
(1,800 grid, 1,080 bootstrap, 204 sensitivity, 36 required-edge searches, 104 alternatives); the run
took 877 seconds.

| Element | Implementation |
|---|---|
| Sizing (both rule sets) | Fixed fraction of current equity (compounding); 10% of the allowed risk held back (TP-24); size rounded down to the volume step: cent 0.01 oz, micro 0.1 oz, standard 1 oz (TP-25); margin per order ≤ 30% of free margin at 1:100 leverage and $4,450 gold (TP-23) |
| Stop distance | Tied to trade frequency through the January 2026 ATR: 1/day $16, 2/day $11, 3/day $7.50, 4/day $6, 5/day $4 per ounce |
| Halt-only rules (reference only) | Trading stops for the rest of the period when the drawdown limit is breached |
| Protected rules (V2.0 policy) | Drawdown halt (TP-09); risk × 0.5 from 1/3 and × 0.25 from 2/3 of the limit (TP-34); projected daily loss limit of 2 × risk (TP-33); cooldown after 3 losses for the rest of the day and the next day (TP-18); profit lock from 1.5 × start at start + 50% of gains (TP-34) |
| Permitted by policy | Protected rules, a drawdown limit from {5, 10, 15, 20, 30}%, and a limit ≥ 3 × risk per trade. Only these rows count for conclusions |
| Parametric model | Independent trades, +1.5R win / −1R loss (net), net expectancy −0.05R to +0.30R |
| Bootstrap model | Trades from 2021-01-04 to 2026-01-09 of each variant and of each walk-forward run (its out-of-sample part from 2021 on), net of the base cost at the historical cost share. Whole trading days, days without trades included, are resampled with replacement. For sizing, stop distances are scaled to the current price level |
| Metrics | P(reach $6,000 at any time), P(ruin) = P(drawdown limit reached), P(end < $300), median, 5th and 1st percentile and worst ending equity, median and 95th-percentile maximum drawdown, expected net profit = mean ending equity − $300 − $30 AI budget, longest time under water (recovery time), median annualised Sharpe ratio of daily returns, median return ÷ median maximum drawdown |

The model is **optimistic** where noted: no gaps beyond the stop, no outages, no rejected orders, no
spread spikes beyond the cost assumption, and every trade slot is used. Real results are likely to be
worse.

## 4. Backtest Results

Out-of-sample, 2021-01-01 to 2026-01-09 (1,304 weekdays). Expectancy is net R per trade.

| Variant | Trades | Per day | Gross | Low cost | **Base cost** | High cost | Profit factor (base) | t-stat (base) | Profitable years | Median stop |
|---|---|---|---|---|---|---|---|---|---|---|
| S1-L | 1,189 | 0.91 | +0.038 | −0.016 | **−0.069** | −0.177 | 0.89 | −2.00 | 2 of 6 | $2.78 |
| S1-LN | 2,356 | 1.81 | +0.036 | −0.010 | **−0.056** | −0.149 | 0.91 | −2.27 | 3 of 6 | $3.44 |
| S1-ALN | 3,591 | 2.75 | +0.020 | −0.038 | **−0.096** | −0.213 | 0.85 | −4.79 | 1 of 6 | $2.99 |
| S2-k1 | 1,136 | 0.87 | +0.035 | −0.001 | **−0.037** | −0.109 | 0.95 | −0.88 | 1 of 6 | $4.31 |
| S2-k3 | 2,793 | 2.14 | +0.006 | −0.023 | **−0.053** | −0.113 | 0.92 | −2.17 | 0 of 6 | $5.46 |
| S2-k5 | 3,003 | 2.30 | +0.015 | −0.014 | **−0.043** | −0.101 | 0.93 | −1.87 | 0 of 6 | $5.65 |
| S3-k1 | 1,140 | 0.87 | −0.033 | −0.084 | **−0.134** | −0.236 | 0.74 | −4.82 | 0 of 6 | $3.05 |
| S3-k3 | 3,415 | 2.62 | +0.003 | −0.043 | **−0.088** | −0.179 | 0.82 | −5.54 | 1 of 6 | $3.46 |
| S3-k5 | 5,569 | 4.27 | −0.008 | −0.050 | **−0.091** | −0.173 | 0.82 | −7.30 | 1 of 6 | $3.86 |

| Walk-forward (base cost) | S2-k1 | S2-k3 | S2-k5 | S3-k1 | S3-k3 | S3-k5 |
|---|---|---|---|---|---|---|
| Out-of-sample trades | 2,137 | 5,447 | 6,182 | 2,126 | 5,907 | 8,925 |
| Net expectancy | −0.074 | −0.069 | −0.057 | −0.138 | −0.119 | −0.121 |
| Mean train expectancy of the chosen parameters | −0.034 | −0.041 | −0.037 | −0.122 | −0.117 | −0.118 |

In sample (2015–2020) every variant was negative at the base cost (−0.071R to −0.208R), with smaller
stops ($1.40–$2.79) and therefore a larger cost share.

**Findings.**

- Gross expectancy lies between −0.033R and +0.038R and is never statistically significant (largest
  t-statistic 1.46): before costs, these rules are close to random.
- **Costs decide the result.** $0.30 per ounce is 7.5% of R with a $4 stop and 1.9% with a $16 stop
  (RMP-17). Spread, commission and slippage turn every variant negative. Swap was avoided by design
  (flat by 21:00 UTC); a strategy that holds overnight must add the broker's swap.
- **More trades per day did not create an edge.** Every higher-frequency variant stayed negative, so
  total losses grew with the number of trades: over the out-of-sample period S1 lost about 82R at
  1 trade per day and 345R at up to 3; S2 lost 42R and 130R; S3 lost 153R and 506R.
- **No variant passes** the pre-registered criteria (§7 of the protocol): `evidence_of_edge` is false
  for all nine, and no walk-forward run is positive.

## 5. Monte Carlo Results

### 5.1 Evidence-based view: bootstrap of the observed trades

| Trade set (out-of-sample net edge) | Highest P(reach $6,000) | P(end < $300), permitted configurations | Best median ending equity | Expected net profit after AI budget |
|---|---|---|---|---|
| S2-k1 (−0.037R, 0.87/day) — best variant | 0.00% | 62.2% to 74.0% | $294.64 | −$32.48 to −$47.50 |
| S1-LN (−0.056R, 1.80/day) | 0.00% | 74.6% to 82.6% | $291.71 | −$35.12 to −$66.68 |
| S2-k5 (−0.043R, 2.29/day) | 0.00% | 70.5% to 80.7% | $292.40 | −$34.34 to −$62.59 |
| S3-k5 (−0.091R, 4.25/day) — most trades | 0.00% | 84.9% to 98.9% | $288.70 | −$39.15 to −$100.40 |
| All 15 trade sets (9 variants + 6 walk-forward, edges −0.037R to −0.135R) | **0.00%** | 62.2% to 98.9% | $294.68 | −$32.48 to −$100.40 |

The walk-forward trade sets use only the 2021–2026 part of each walk-forward run, so their edges
(−0.041R to −0.135R) differ from the full-period walk-forward figures in §4.

Selected rows (permitted configurations; full table in `results/mc_bootstrap.csv`):

| Trade set | Profile and limit | P(ruin) | P(end < $300) | Median end | Worst of 10,000 | Median max DD | Expected net profit | Median longest time under water |
|---|---|---|---|---|---|---|---|---|
| S2-k1 | Conservative 0.5%, DD 5% | 12.0% | 68.9% | $294.64 | $284.66 | 4.1% | −$32.48 | 110 days |
| S2-k1 | Balanced 1%, DD 10% | 13.9% | 69.7% | $288.95 | $269.34 | 8.4% | −$35.07 | 110 days |
| S2-k1 | Aggressive 2%, DD 20% | 10.9% | 70.9% | $276.85 | $238.80 | 16.5% | −$40.40 | 111 days |
| S2-k1 | Extreme 5%, DD 30% | 50.1% | 74.0% | $251.79 | $207.34 | 30.0% | −$47.50 | 117 days |
| S3-k5 | Aggressive 2%, DD 20% | 89.5% | 97.5% | $248.41 | $238.71 | 20.1% | −$76.16 | 124 days |
| S3-k5 | Extreme 5%, DD 30% | 96.3% | 95.6% | $223.61 | $207.26 | 30.3% | −$94.36 | 125 days |

Without the protection stack and without a drawdown limit (reference only, not permitted), the same
trades are far worse: with S3-k5 at 5% risk the median ending equity is **$26.89** and 99.0% of paths
lose at least half the capital; with S2-k1 at 5% risk the median is $206.39 and 44.9% lose half.

### 5.2 Hypothetical edges: the parametric grid

Probability of reaching $6,000 within 6 months, permitted configurations, cent-account granularity.
P(ruin) in brackets.

| Profile and limit | Trades/day | Net edge 0 | +0.10R | +0.20R | +0.30R |
|---|---|---|---|---|---|
| Conservative 0.5%, DD 5% | 1 / 3 / 5 | 0% / 0% / 0% (8.5% / 40.2% / 62.9%) | 0% / 0% / 0% | 0% / 0% / 0% | 0% / 0% / 0% |
| Balanced 1%, DD 10% | 1 / 3 / 5 | 0% / 0% / 0% (4.5% / 41.2% / 60.9%) | 0% / 0% / 0% | 0% / 0% / 0% | 0% / 0% / 0% |
| Aggressive 2%, DD 20% | 1 / 3 / 5 | 0% / 0% / 0% (4.3% / 35.6% / 53.2%) | 0% / 0% / 0% | 0% / 0% / 0.01% | 0% / 0.03% / 3.65% |
| Extreme 3%, DD 30% | 1 / 3 / 5 | 0% / 0% / 0% (2.6% / 27.2% / 41.6%) | 0% / 0% / 0.01% | 0% / 0.11% / 3.25% | 0% / 6.72% / 40.55% |
| Extreme 5%, DD 30% | 1 / 3 / 5 | 0% / 0% / 0% (34.9% / 68.9% / 71.0%) | 0% / 0.11% / 0.05% | 0% / 4.76% / 6.87% | 0.22% / 35.60% / 54.65% |

Highest probability per edge among all 600 permitted configurations:

| Net edge | Best configuration | P(reach) | P(ruin) | P(profit-lock halt) | P(end < $300) | Median end | 1st percentile | Median max DD | Median Sharpe | Expected net profit |
|---|---|---|---|---|---|---|---|---|---|---|
| −0.05R | none reaches | 0.00% | up to 100% | — | 66.8% to 85.7% | at most $293.92 | — | — | below 0 | −$33.82 or worse |
| 0 | none reaches | 0.00% | up to 100% | — | 49.7% to 69.6% | at most $300.00 | — | — | at most 0.04 | −$29.17 or worse |
| +0.10R | Extreme 5%, 4/day, DD 30% | 0.27% | 35.6% | 37.7% | 30.1% | $389.79 | $208.53 | 28.0% | 1.21 | +$212.38 |
| +0.20R | Extreme 5%, 4/day, DD 30% | 9.20% | 12.4% | 30.1% | 5.8% | $968.72 | $220.47 | 25.4% | 2.87 | +$1,764.80 |
| +0.30R | Extreme 5%, 5/day, DD 30% | 54.65% | 1.5% | 9.6% | 0.3% | $6,121.42 | $372.84 | 22.1% | 6.22 | +$9,026.88 |

Expected net profit is a mean and is pulled up by a few very large paths; the median ending equity is
the better guide to a typical outcome. A 100% probability of ruin occurs where the limit sits close to
3 × risk and trading is frequent (for example 3% risk, a 10% limit and 5 trades per day): the halt then
comes at a small loss (median ending equity $286.46), but it always comes.

**Reading the grid.**

- **Risk profiles.** Conservative and Balanced cannot reach $6,000 in 6 months at any edge up to
  +0.30R: their maximum compounding speed is too low. Conservative does not reach it even at +1.00R;
  Balanced would need +0.60R at 5 trades per day (§5.4). Only Extreme Research with a 30% limit gets
  near it.
- **Trades per day.** With a positive edge, more trades raise the probability; with zero or negative
  edge they raise the probability of ruin. At zero edge and 0.5% risk, ruin rises from 8.5% (1/day) to
  62.9% (5/day) under a 5% limit.
- **Margin cap.** At 1:100 leverage and $4,450 gold, the 30% margin rule (RMP-15) caps a position with a
  $4 stop (5 trades per day) at about 2.7% of equity. That is also what 3% risk gives after the 10%
  slippage reserve. Above 3%, a higher setting therefore barely enlarges a normal trade. It does raise
  the daily loss limit and the reduced-risk steps, which scale with the nominal setting. At 5 trades per
  day and a 30% limit, P(reach) at +0.30R is 40.6% at 3%, 50.2% at 4% and 54.7% at 5%. At zero edge,
  P(ruin) is 41.6%, 62.1% and 71.0%.
- **Expected net profit** includes the $30 AI budget, which is 10% of the starting capital over 6 months.
  At +0.10R, Balanced 1% with 1 trade per day and a 10% limit ends with an expected net profit of
  −$7.51 (−$15.69 with a 5% limit, +$1.20 with a 30% limit): at this account size, the AI budget absorbs
  the trading profit of a genuinely good strategy.
- **Recovery time.** Across the permitted configurations, the median path's longest stretch below a
  previous peak is 78 to 125 of 126 trading days at zero edge (113 for the typical configuration). At
  +0.10R it is 43 to 122 days (typically 74). Ignoring variance, recovering a drawdown D at risk r and
  net edge E takes at least about −ln(1 − D) ÷ (r × E) trades, for example 112 trades for a 20% drawdown
  at 2% risk and +0.10R. With zero or negative edge, recovery is not expected at all.

### 5.3 Effect of the protection stack

Aggressive 2%, 20% drawdown limit:

| Net edge | Trades/day | Rules | P(reach) | P(ruin) | P(end < $300) | Median end | Median max DD |
|---|---|---|---|---|---|---|---|
| 0 | 1 | Halt-only | 0% | 67.0% | 63.5% | $276.48 | 20.3% |
| 0 | 1 | Protected | 0% | 4.3% | 61.5% | $286.56 | 15.3% |
| 0 | 5 | Halt-only | 0% | 99.9% | 68.1% | $272.31 | 20.6% |
| 0 | 5 | Protected | 0% | 53.2% | 65.5% | $278.37 | 20.0% |
| +0.20R | 5 | Halt-only | 5.02% | 70.4% | 11.4% | $920.15 | 20.4% |
| +0.20R | 5 | Protected | 0.01% | 1.1% | 1.0% | $802.66 | 14.8% |

In these rows the protections cut the probability of ruin by a factor of about 2 to 70. They also cut
the chance of the extreme outcome the target needs. **The target and the protections pull in opposite directions.** V2.0 keeps the
protections.

### 5.4 Required edge and what it implies

Smallest net edge giving at least a 10% / 50% chance of reaching $6,000 within 6 months. Protected
rules with a 30% limit, payoff +1.5R / −1R, edges searched from +0.05R to +1.00R in steps of 0.05R
(`results/mc_required_edge.csv`). "—" means not reached within the search range.

| Trades/day | 0.5% | 1% | 2% | 3% | 4% | 5% |
|---|---|---|---|---|---|---|
| 1 | — | — | — | +0.80R / +0.95R | +0.60R / +0.75R | +0.50R / +0.65R |
| 3 | — | +0.90R / +0.95R | +0.45R / +0.55R | +0.35R / +0.45R | +0.30R / +0.40R | +0.25R / +0.35R |
| 5 | — | +0.60R / +0.70R | +0.35R / +0.40R | +0.25R / +0.35R | +0.25R / +0.30R | +0.25R / +0.30R |

What these edges mean. The win rate follows from the payoff: (1 + E) ÷ 2.5. The annualised Sharpe
ratio of the trade stream is E ÷ σ × √(252 × trades per day):

| Net edge E | Win rate | Sharpe at 1/day | Sharpe at 3/day | Sharpe at 5/day |
|---|---|---|---|---|
| +0.10R | 44% | 1.3 | 2.2 | 2.9 |
| +0.25R | 50% | 3.2 | 5.5 | 7.1 |
| +0.30R | 52% | 3.8 | 6.6 | 8.5 |
| +0.35R | 54% | 4.5 | 7.7 | 10.0 |
| +0.50R | 60% | 6.5 | 11.2 | 14.5 |
| +0.65R | 66% | 8.7 | 15.1 | 19.5 |

A net edge of +0.10R with one trade per day already corresponds to a Sharpe ratio of about 1.3, which
would be a very good strategy. The best baseline variant measured −0.037R. The gap between what was
measured and what the target needs is about **0.3R per trade**, roughly four times the full round-trip
cost of a trade with a $4 stop (0.075R).

### 5.5 Sensitivities

| Factor | Finding (protected rules, 20% limit unless stated) |
|---|---|
| Risk-to-reward and win rate | At the same net edge (+0.20R), a higher payoff with a lower win rate **lowers** the chance of the target because variance triggers more cooldowns and risk reductions: 5% risk, 5/day: payoff 1.0 (60% win rate) 14.3%; 1.5 (48%) 3.3%; 2.0 (40%) 1.3%; 3.0 (30%) 0.2% |
| Account type | At $300 a standard account (1 oz minimum) cannot trade at all at 0.5% or 1% risk, nor with 1 trade per day at any risk: with a $16 stop, the smallest position risks 5.4% of capital. At 2% it trades only with the tightest ($4) stop. Where it can trade, whole-ounce rounding distorts the risk (median ending equity $294 to $402 at +0.10R/+0.20R). A micro account (0.1 oz) cannot trade at 0.5% risk with a $16 stop and under-sizes at 1–2% with wide stops. With tighter stops or higher risk it behaves like a cent account (0.01 oz), which tracks the intended risk most closely |
| Clustered outcomes within a day (win-rate volatility 0.10) | Slightly more variance: at 5% risk and 5/day, ruin rises from 67.3% to 69.3% and P(reach) from 3.3% to 5.0% |
| Costs (spread, commission, slippage) | Moving from the low ($0.15/oz) to the high ($0.60/oz) cost level lowers out-of-sample expectancy by 0.09R to 0.18R per trade (§4). The cost share of R is about four times larger with M5-scale stops ($4) than with H1-scale stops ($16) |
| Swap | Zero by design in this study; must be measured for any overnight strategy |
| AI cost | The $5/month cap is $30 per 6 months, 10% of the starting capital; it is subtracted in every expected-net-profit figure |

## 6. Alternatives to the 6-Month Target

Parametric model, protected rules, 20% limit, payoff 1.5. **Every figure assumes a positive edge that
does not exist today.** With zero or negative edge, none of these alternatives has a positive expected
result.

**Longer horizon** (target $6,000 from $300):

| Net edge | Risk | Trades/day | 6 months | 12 months | 24 months | 36 months | 60 months | P(ruin) at 60 months |
|---|---|---|---|---|---|---|---|---|
| +0.10R | 2% | 3 | 0% | 0% | 0.25% | 2.45% | 12.34% | 74.0% |
| +0.20R | 1% | 3 | 0% | 0% | 0.25% | 25.49% | 97.95% | 0.01% |
| +0.20R | 2% | 3 | 0% | 0.59% | 42.66% | 85.61% | 93.50% | 13.2% |

**More non-debt capital** (target $6,000 in 6 months):

| Net edge | Risk | Trades/day | Start $300 | $1,000 | $2,000 | $3,000 |
|---|---|---|---|---|---|---|
| +0.10R | 2% | 3 | 0% | 0% | 1.72% | 14.64% |
| +0.20R | 2% | 3 | 0% | 0.85% | 22.05% | 58.63% |

**Lower target** (from $300 in 6 months):

| Net edge | Risk | Trades/day | $450 (+50%) | $600 (×2) | $900 (×3) | $1,500 (×5) |
|---|---|---|---|---|---|---|
| +0.10R | 1% | 1 | 0.72% | 0% | 0% | 0% |
| +0.10R | 2% | 3 | 40.82% | 14.18% | 1.69% | 0.02% |
| +0.20R | 2% | 3 | 84.05% | 58.12% | 21.61% | 2.43% |

Extra capital raises the probability only because the multiple needed falls (×2 instead of ×20); it
does not create an edge, and it puts more money at risk. Any added capital must be non-debt (FP-08).

## 7. Limitations and Deviations

1. **Third-party data.** Not broker-verified; 2023 has 13% fewer bars. Results can differ on the
   selected broker's feed, spreads and commissions.
2. **Simple strategies only.** Nine unoptimised baselines say nothing about whether a better strategy
   exists. They show that no evidence-backed strategy exists today.
3. **Optimistic simulation.** No slippage beyond the cost assumption, no gaps through stops, no outages,
   every slot used. The volatility filter (RMP-06), the aggregate open-risk cap, news blackouts and the
   weekend rule were not simulated; trades within a day are sequential, never concurrent.
4. **Projected checks.** The drawdown limit and the profit lock are simulated as breach-and-halt rules.
   The live engine also caps each trade at the remaining headroom, which turns some breaches into stalls
   just above the floor. Read P(ruin) as the probability that the drawdown reaches its limit.
5. **Fixed price level and leverage.** Stops were scaled to $4,450 gold and margin to 1:100. Higher
   leverage would relax the margin cap; it would not change the edge.
6. **Protocol deviations, disclosed.** (a) PROTOCOL §7 says "eleven variants plus two walk-forward runs";
   the implemented set is nine fixed variants plus six walk-forward runs (S2 and S3 at each trade cap).
   This is a wording error in the protocol, not a change after seeing results, and it only increases
   the number of tests (more multiple-testing caution). (b) The "profitable years" count includes 2026,
   which holds only 6 trading days. Without it, the counts are lower or equal; no conclusion changes.
   (c) The Monte Carlo rules were corrected **before** any result was used, to match the V2.0 policy
   (projected daily loss limit, profit lock, 30% margin rule, slippage reserve); the earlier run was
   stopped and discarded.
7. **Monte Carlo error.** With 10,000 paths, a probability near 10% has a standard error of about 0.3
   percentage points; values below 0.05% are effectively zero.

## 8. Conclusions and Recommendations

1. **The 6-month target is not credible** on present evidence: 0.00% probability with every observed
   trade set, and only 0.27% even at a hypothetical +0.10R edge.
2. **Do not raise risk or trade frequency to chase it.** With the measured edge, every increase raises
   the probability of ruin and lowers the expected result. Extreme Research profiles stay research-only.
3. **Make the edge the objective.** Phase 5 should pre-register candidate strategies (TRADING_STRATEGY
   §7), test them on broker data at all three cost levels, and proceed only with a strategy that passes
   RMP-20.
4. **Choose one of three re-framed goals** for CEO decision (details in FINANCIAL_PLAN §6):
   (A) a capability goal: a validated strategy and 6 months of compliant demo operation;
   (B) a longer horizon: $6,000 as a 36- to 60-month research target, reviewed against measured results;
   (C) a lower 6-month target, for example +50%, valid only once a strategy shows a measured edge.
5. **Keep AI spending far below the cap** while capital is $300: the cap alone is 10% of capital per
   6 months.

## 9. Reproduction

See [README.md](README.md). All scripts connect to nothing except the one-time data download, use fixed
seeds, and write the files in [results/](results/): `baseline_backtests.json`, `mc_parametric_grid.csv`,
`mc_bootstrap.csv`, `mc_sensitivities.csv`, `mc_required_edge.csv`, `mc_alternatives.csv`,
`mc_meta.json` and `feasibility_summary.json`.
