# AURUM AI CAPITAL — Trading Strategy Framework

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-010 |
| Version | 1.0.0 |
| Status | DRAFT — Pending CEO Approval |
| Owner | Quantitative Research Engineer (author); CIO agent (advisory reviewer); Founder & CEO (approver) |
| Implements | CEO Directive V2.0 items 3 and 5; TP-26, TP-31, TP-36 |
| Related | [RISK_MANAGEMENT_POLICY.md](RISK_MANAGEMENT_POLICY.md), [research/PROTOCOL.md](../research/PROTOCOL.md), [research/FEASIBILITY_STUDY.md](../research/FEASIBILITY_STUDY.md) |
| Last updated | 2026-12-20 |

> **Status of strategies on 2026-12-20: none is approved.** Nine pre-registered baseline strategies
> were tested on eleven years of XAUUSD data. None showed evidence of an edge after costs (§6). Every
> strategy in this document is a research candidate. Trades can only come from a strategy that is
> registered, versioned, validated and CEO-approved (TP-26).

---

## 1. Purpose

This document defines how AURUM AI CAPITAL researches, specifies, validates, operates and retires
trading strategies for XAUUSD on MetaTrader 5, and how the **Multi-Session Trading Engine** runs
1 to 5 entries per day. Risk limits are not defined here: they belong to the Risk Engine and
[RISK_MANAGEMENT_POLICY.md](RISK_MANAGEMENT_POLICY.md). A strategy proposes; the Risk Engine decides.

## 2. Market Facts Used in Strategy Design

Measured from public data on 2026-12-20 (third-party data, not yet broker-verified; see
FEASIBILITY_STUDY §2):

| Fact | Value | Consequence |
|---|---|---|
| Data | XAUUSD M1, 2015-01-01 to 2026-01-09, 3,853,086 bars, cross-checked against an independent H1 feed (hourly return correlation 0.962, median close difference $0.07) | Adequate for research; must be re-run on broker data in Phase 5 |
| Price level | Median close $3,344.5 in 2025; $4,450 in January 2026 | Dollar volatility has roughly tripled since 2019 |
| Median ATR14, 2025 → January 2026 | M5 $2.69 → $4.11; M15 $4.88 → $7.52; H1 $10.09 → $16.08; D1 $50.07 → $91.21 | Structural stops today are about $4 (M5) to $16 (H1) per ounce |
| Annualised volatility | 19.1% (2025), 18.1% (January 2026); 9.7% to 15.5% in 2015–2024 | Recent regime is the most volatile in the sample |
| Raw-spread account sample, June–November 2025 | Median spread $0.07, 90th percentile $0.13; $0.48 median in the rollover hour | Avoid the rollover hour; budget for wider spreads on cent accounts |
| Research cost assumption (round trip, per ounce) | Low $0.15, Base $0.30, High $0.60, covering spread, commission and slippage | Base is used for all headline figures |

**Cost share of R.** A round-trip cost of $0.30/oz is 7.5% of R with a $4 stop, 4.0% with $7.50 and
1.9% with $16. Every strategy needs a gross edge larger than this share before it can be net
profitable. Tighter stops and more trades make the hurdle higher.

## 3. Strategy Lifecycle

| Stage | Gate to pass | Evidence stored |
|---|---|---|
| 1. Idea | Written hypothesis with an economic or behavioural rationale | Research note |
| 2. Pre-registration | Rules, parameter grid, data splits, costs and decision criteria committed **before** any result | Protocol in Git with date (TP-36) |
| 3. In-sample backtest | Runs without errors; trade log complete | `backtest_runs`, `backtest_trades` |
| 4. Out-of-sample test | PROTOCOL §7 criteria at the base cost: net expectancy > 0 with t ≥ 2.0, profit factor ≥ 1.10, ≥ 60% profitable years, ≥ 300 trades | Evaluation report |
| 5. Walk-forward analysis | Walk-forward OOS net expectancy > 0; parameter choice stable across windows | Evaluation report |
| 6. Monte Carlo | ≥ 10,000 paths from OOS trades; configuration gate of RMP-20 | Monte Carlo report |
| 7. Broker-data replication (Phase 5) | Stages 3–6 repeated on the selected broker's MT5 data, spreads and commissions | Phase 5 report |
| 8. SIMULATION | Live-data paper trading consistent with the backtest distribution | `forward_test_runs` |
| 9. DEMO experiment | CEO-approved experiment record (RMP-02, RMP-03) | Experiment report |
| 10. Review and retirement | §8 monitoring rules | Review record |

A failed gate ends the candidate. Changing rules after seeing results creates a **new** strategy
version with a new pre-registration. It never rescues the old one.

## 4. Strategy Specification Standard

Every registered strategy (`strategy_registry`) must define all of the following. Anything left open
is a reason to reject the registration.

| Field | Requirement |
|---|---|
| ID and version | Immutable; any change → new version |
| Hypothesis | Why the edge should exist and why it should persist |
| Timeframes and data | Signal and execution timeframes; closed bars only; required history length |
| Session windows | In UTC; DST handling stated explicitly |
| Entry rule | Deterministic, testable condition; entry price convention (next-bar open or limit) |
| Stop loss | From market structure or volatility (for example a multiple of ATR); **never derived from the position size** |
| Take profit and exits | Target in R, time exit, end-of-day flat time |
| Frequency | Expected and maximum signals per day; maximum entries per day used in research |
| Entry mode | SINGLE, MULTIPLE or CONTROLLED_PYRAMIDING (RMP-08), with the rules used in research |
| Filters | News blackout (TP-17), spread and cost (TP-19), volatility (RMP-06) |
| Parameters | Every parameter and its pre-registered grid; no free parameters |
| Validation record | Links to the protocol and to the stage 4–7 reports |
| Kill criteria | The §8 thresholds for suspension and retirement |

## 5. Multi-Session Trading Engine

### 5.1 Sessions

| Session | Research window (UTC) | Character |
|---|---|---|
| Asia | 00:00–05:00 | Lower volatility; wider spreads around the daily rollover |
| London | 07:00–12:00 | Volatility rises; European macro data |
| New York | 13:00–18:00 | Highest activity; US macro data (blackouts under TP-17) |

Research uses fixed UTC windows. A strategy that needs DST-aware windows must be researched with the
same windows it will trade.

### 5.2 Engine rules

1. The scheduler evaluates each registered strategy at the close of its signal bar, inside its session
   windows, from the 17:00 New York trading-day boundary onwards (TP-16).
2. **Daily cap.** The active experiment sets 1 to 5 entries per day (TP-01). The experiment may also set
   per-session caps whose sum does not exceed the daily cap.
3. **Arbitration.** At most one entry signal per strategy per bar. Signals are processed in time
   order, first come first served. Signals beyond a cap are recorded as NO TRADE (NT-01). Opposite
   signals while a position is open are rejected: no hedging (RMP-08).
4. **Entry modes.** SINGLE by default. MULTIPLE and CONTROLLED_PYRAMIDING only if the strategy's
   research used them and the experiment allows them (RMP-08).
5. **Exits.** Server-side stop loss and take profit on every position; strategy time exits; all
   positions flat before the weekend (TP-20). The baseline research also closed everything by 21:00 UTC,
   so no swap was paid.
6. **Every signal passes the Risk Engine.** The engine never sizes, never sets the stop, never bypasses
   a NO TRADE.
7. **AI review capacity.** In DEMO modes every entry signal needs a committee session (RC-20). The policy
   allows at most 2 sessions per trading day (`max_committee_sessions_per_day`) inside the AI caps of
   $0.50 per day and $5.00 per month; with the default model the monthly cap covers only about ten
   sessions (SYSTEM_ARCHITECTURE §12.6). One session reviews one signal, including every order of a
   MULTIPLE entry and later pyramid adds to it. A signal that cannot get a session (cap reached or budget
   exhausted) ends with NO TRADE (NT-13, NT-14). BACKTEST runs without AI: the AI overlay is measured only
   in forward testing (PROJECT_CHARTER §4.5). In DEMO, more than 2 entries per day are therefore possible
   only through MULTIPLE or pyramid entries, or after a CEO decision on the model tier and session cap
   within the budget.

### 5.3 What higher trade frequency does and does not do

More entries per day add opportunities only if each additional trade has a positive net edge. In the
baseline study, higher caps moved the expectancy per trade in both directions (S1: −0.069R with one
session, −0.056R with two and −0.096R with three; S2: −0.037R, −0.053R and −0.043R at caps of 1, 3 and 5;
S3: −0.134R, −0.088R and −0.091R), but **every variant stayed negative**, so total losses grew with the
number of trades (§6, FEASIBILITY_STUDY §4). With a negative edge, more trades lose money faster. The Monte Carlo study shows the same effect in reverse:
frequency helps reach the target only when the edge is clearly positive (FEASIBILITY_STUDY §5).

## 6. Baseline Research Results (pre-registered, 2026-12-20)

Out-of-sample period 2021-01-01 to 2026-01-09, base cost $0.30/oz round trip. Full detail, including
in-sample and walk-forward results, is in FEASIBILITY_STUDY §4.

| Variant | Description | Trades (per day) | Gross expectancy | Net expectancy | Profit factor | t-stat | Evidence of edge |
|---|---|---|---|---|---|---|---|
| S1-L | London opening-range breakout | 1,189 (0.91) | +0.038R | −0.069R | 0.89 | −2.00 | No |
| S1-LN | London + New York breakout | 2,356 (1.81) | +0.036R | −0.056R | 0.91 | −2.27 | No |
| S1-ALN | Asia + London + New York breakout | 3,591 (2.75) | +0.020R | −0.096R | 0.85 | −4.79 | No |
| S2-k1 | M15 Donchian breakout, ≤ 1/day | 1,136 (0.87) | +0.035R | −0.037R | 0.95 | −0.88 | No |
| S2-k3 | Same, ≤ 3/day | 2,793 (2.14) | +0.006R | −0.053R | 0.92 | −2.17 | No |
| S2-k5 | Same, ≤ 5/day | 3,003 (2.30) | +0.015R | −0.043R | 0.93 | −1.87 | No |
| S3-k1 | M15 RSI(2) mean reversion, ≤ 1/day | 1,140 (0.87) | −0.033R | −0.134R | 0.74 | −4.82 | No |
| S3-k3 | Same, ≤ 3/day | 3,415 (2.62) | +0.003R | −0.088R | 0.82 | −5.54 | No |
| S3-k5 | Same, ≤ 5/day | 5,569 (4.27) | −0.008R | −0.091R | 0.82 | −7.30 | No |

Walk-forward selection did not help: walk-forward out-of-sample expectancy was −0.057R to −0.074R for
S2 and −0.119R to −0.138R for S3, and the parameter sets chosen in training were themselves negative on
average.

**Reading.** Before costs, these simple rules are close to random (gross expectancy between −0.03R and
+0.04R, never statistically significant). Costs then make every variant lose money. This is the normal
outcome for unoptimised intraday rules on a liquid market. It says nothing about whether a better
strategy exists, but it shows that **no evidence-backed strategy exists today** to support the V2.0
growth target.

## 7. Implications for Phase 5 Strategy Research

1. **Costs first.** A candidate must show a gross edge comfortably above its cost share of R (§2) at the
   high cost level, not only at the base level.
2. **Wider stops, fewer trades** reduce the cost hurdle by a factor of about four (M5-scale to H1-scale
   stops). This conflicts with the trade frequency the 6-month target would need. The CEO should see
   that tension explicitly in every proposal.
3. **Required edge.** The Monte Carlo study quantifies the net edge a strategy would need for the target
   to become plausible (FEASIBILITY_STUDY §5.4). It is far above anything observed in the baseline study.
4. **Pre-register everything** and count every variant tested, so the multiple-testing risk stays visible.
5. **Candidate hypotheses** for pre-registration (examples, not commitments):

| ID | Hypothesis | Why it might differ from the baselines |
|---|---|---|
| H-01 | H1/H4 trend following with a volatility-regime filter | Fewer trades, wider stops, lower cost share |
| H-02 | Session breakout only on volatility-expansion days | Filters out the range days that hurt S1 |
| H-03 | Daily-scale mean reversion after extreme moves | Longer holding period; cost share near 1% of R |
| H-04 | A small portfolio of uncorrelated rules across sessions | Diversifies timing risk inside a single instrument |

AI agents have **no role in signal generation** (TP-26, AP-12). The News Analyst agent may add event
context and recommend NO TRADE; it cannot create, size or time a trade.

## 8. Monitoring, Suspension and Retirement

| Trigger (evaluated daily in SIMULATION and DEMO) | Action |
|---|---|
| After ≥ 50 trades, cumulative net R below the 5th percentile of the bootstrap distribution for that number of trades | Suspend the strategy; review by the Quantitative Research Engineer and the CEO |
| Losing streak longer than the 99th percentile of the research distribution | Suspend; review |
| Realised cost per trade above 1.5 × the research assumption for 20 trades | Suspend; recalibrate costs (TP-19) |
| Any rule deviation between live signals and a replay of the registered rules | SEV2 incident; suspend until explained |
| Expectancy in the last 100 trades not above zero at the 80% confidence level | Retirement review |

A suspended strategy produces no signals. Reinstating it requires the CEO's approval. Retiring it is
recorded in `strategy_registry` with the reason.
