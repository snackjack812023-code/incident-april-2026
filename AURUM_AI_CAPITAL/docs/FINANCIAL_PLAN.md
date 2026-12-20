# AURUM AI CAPITAL — Financial Plan

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-011 |
| Version | 1.0.0 |
| Status | DRAFT — Pending CEO Approval |
| Owner | Founder & CEO (owner); CTO and Quantitative Research Engineer (authors) |
| Approver | Founder & CEO |
| Implements | CEO Directive V2.0 (2026-12-20), items 1, 5 and 6 |
| Parent policy | [COMPANY_POLICY.md](COMPANY_POLICY.md) §10 (FP-01 to FP-09) |
| Evidence | [research/FEASIBILITY_STUDY.md](../research/FEASIBILITY_STUDY.md) (AURUM-RES-002) |
| Last updated | 2026-12-20 |

> **Research target, not a forecast.** $6,000 in 6 months is a research target (FP-07). On present
> evidence its probability is **0.00%** under every permitted configuration. This plan contains no
> profit projection, and no figure in it may be presented as an expected return.

---

## 1. Purpose and Status

This plan states the company's financial position, the cost of operating the system, and what the
feasibility study implies for the V2.0 growth target. It also sets out the options the CEO is asked to
decide on. All money figures are in USD. All probabilities come from the Monte Carlo study (10,000 paths
per configuration) and assume the protection stack of the V2.0 policy.

## 2. Financial Position and Principles

| Item | Position |
|---|---|
| Trading capital | $300, the company's own, non-borrowed money (FP-08) |
| Accounts connected | None. No real-money account is connected; live trading is disabled (TP-14) |
| Operating mode in Phases 2–5 | BACKTEST, SIMULATION and DEMO only. Demo results are reported separately and never as real profit (FP-01) |
| Net result | Trading P&L − all operating costs: AI API, hosting, data and subscriptions (FP-02) |
| Deposits and withdrawals | Never initiated by the system; recorded by the CEO with a high-water-mark adjustment (FP-03) |

## 3. The Research Target

| Quantity | Value |
|---|---|
| Target | $300 → $6,000 within 6 months (126 trading days) |
| Growth required | × 20, i.e. +2.41% compounded **every** trading day; × 400 per year |
| Probability with the observed trades (bootstrap, all permitted configurations) | **0.00%** |
| Probability of ending below $300 with the observed trades | 62% to 99% |
| Best probability under a hypothetical +0.10R / +0.20R / +0.30R net edge | 0.27% / 9.2% / 54.7%, each with Extreme Research risk, 4–5 trades per day and a 30% drawdown limit |
| Net edge needed for a 10% chance | about +0.25R per trade at 3–5 trades per day; an annualised Sharpe ratio of about 5.5 to 7 |

Conclusion: the target is **not credible** on present evidence (FEASIBILITY_STUDY §1 and §8). The
binding constraint is the trading edge, which today is negative after costs. Capital, risk level and
trade frequency cannot replace it.

## 4. Six-Month Scenarios by Risk Profile

Each profile at its default entries cap and drawdown limit (RISK_MANAGEMENT_POLICY RMP-01). "Expected net
profit" is the mean ending equity − $300 − the $30 AI budget for 6 months.

### 4.1 Evidence-based: the best observed trade set

Bootstrap of the out-of-sample trades of S2-k1 (−0.037R per trade, 0.87 trades per day), the best of
the fifteen trade sets:

| Profile (limit) | P(reach $6,000) | P(drawdown limit reached) | P(end < $300) | Median end | 5th percentile | Expected net profit |
|---|---|---|---|---|---|---|
| Conservative 0.5% (5%) | 0.00% | 12.0% | 68.9% | $294.64 | $286.00 | −$32.48 |
| Balanced 1% (10%) | 0.00% | 13.9% | 69.7% | $288.95 | $271.53 | −$35.07 |
| Aggressive 2% (20%) | 0.00% | 10.9% | 70.9% | $276.85 | $243.98 | −$40.40 |
| Extreme Research 3% (30%) | 0.00% | 7.0% | 72.3% | $263.85 | $218.92 | −$45.67 |
| Extreme Research 5% (30%) | 0.00% | 50.1% | 74.0% | $251.79 | $208.61 | −$47.50 |

With the most frequent trade set (S3-k5, −0.091R, 4.25 trades per day), every profile ends below $300 in
95.6% to 97.9% of paths, and the expected net profit is −$41.13 to −$100.40.

### 4.2 Hypothetical edges: what a validated strategy would change

Parametric model, default entries cap per profile (Conservative 1, Balanced 2, others 3 per day):

| Profile (cap, limit) | Zero edge: median / P(end < $300) / expected net profit | +0.10R: median / P(end < $300) / expected net profit | +0.20R: median / P(reach) / expected net profit |
|---|---|---|---|
| Conservative 0.5% (1, 5%) | $297.44 / 58.6% / −$29.89 | $308.64 / 28.6% / −$19.17 | $323.76 / 0.00% / −$4.71 |
| Balanced 1% (2, 10%) | $292.13 / 62.2% / −$29.76 | $327.56 / 23.4% / +$7.37 | $390.75 / 0.00% / +$71.52 |
| Aggressive 2% (3, 20%) | $281.06 / 63.8% / −$30.47 | $375.60 / 20.7% / +$81.53 | $608.85 / 0.00% / +$341.89 |
| Extreme Research 3% (3, 30%) | $268.76 / 65.4% / −$30.53 | $393.36 / 21.7% / +$148.06 | $804.90 / 0.11% / +$673.21 |
| Extreme Research 5% (3, 30%) | $255.15 / 69.6% / −$31.76 | $386.19 / 31.8% / +$174.55 | $709.99 / 4.76% / +$1,164.78 |

At zero edge the probability that the drawdown limit is reached is 8.5%, 22.7%, 35.6%, 27.2% and 68.9%
respectively.

**Reading the scenarios.**

1. Without an edge, every profile loses money in expectation: costs and the AI budget guarantee it. A
   higher profile widens the spread of outcomes; it does not raise the expected result.
2. With a modest real edge (+0.10R), the Conservative profile does not earn back the AI budget
   (expected net profit −$19.17 over 6 months). At $300, the AI budget is the largest fixed cost.
3. Even at +0.20R, which would be an exceptional strategy, no profile at its default settings reaches
   $6,000 with more than a 5% probability.

## 5. Cost Model and AI Budget

### 5.1 Trading costs per round trip

| Cost | Assumption | Source |
|---|---|---|
| Spread | Median $0.07 per oz, 90th percentile $0.13 (liquid hours $0.08); about $0.48 in the hour after the daily rollover, which the session windows avoid (TRADING_STRATEGY §5) | Tick sample, FEASIBILITY_STUDY §2 |
| Commission | Unknown until a broker is selected; included in the cost levels below | Broker contract (Phase 2) |
| Spread + commission + slippage | $0.15 (low), **$0.30 (base)**, $0.60 (high) per oz | PROTOCOL.md |
| Swap | Zero for strategies that are flat before the rollover, as the baselines were; otherwise the broker's swap rates | TRADING_STRATEGY §5; broker contract |
| Cost as a share of the risk per trade (base) | 7.5% of R with a $4 stop, 4.0% with $7.50, 1.9% with $16 | RMP-17 |

Every strategy is evaluated net of these costs at all three levels, and must stay positive at the high
level (RMP-20).

### 5.2 AI budget

| Item | Value |
|---|---|
| Hard caps (code and provider) | $0.50 per day, $5.00 per month (AP-07) |
| Six-month cap | $30, which is **10% of the starting capital** |
| Break-even return for the AI budget alone | 1.67% per month, 20% per year on $300 |
| Invocation model | Python for every calculation and check; AI only on defined events, with a response cache (AP-13, SYSTEM_ARCHITECTURE §12.7) |
| Budget exhaustion | NO TRADE for signals that need an AI review; deterministic reports continue |

**Order-of-magnitude estimate.** A single event review of about 8,000 input tokens and 1,000 output
tokens costs about $0.05 at the configured default model's list price at the time of writing ($4 per
million input tokens, $20 per million output tokens). Check the price before relying on this figure. At
that rate the $5.00 monthly cap allows about 100 such reviews, around 5 per trading day. Cache hits and
deterministic pre-filtering keep the real number far lower.

**Recommendation.** While capital is $300, operate well below the cap: a practical target is $1–2 per
month during Phases 2–5, which have no real-money trading. The cap stays at $5.00 as the ceiling. A
smaller model for routine reports is a further cost option for the CEO to decide; the configured default
does not change without that decision.

### 5.3 Other operating costs

Hosting (a Windows VPS for MT5), data and subscriptions are not yet contracted. Each must be approved by
the CEO before it is incurred, entered in the ledger (FP-02) and shown on the Financial Dashboard. At
$300 of capital, even $10–20 per month of fixed cost needs a 40–80% annual return to break even. The
plan therefore assumes the system runs on existing hardware until a strategy is validated.

## 6. Re-framed Goals for CEO Decision

The study recommends replacing the 6-month target with one of the goals below. Options B to D show
probabilities **only for a hypothetical positive edge that does not exist today**: protected rules, 20%
drawdown limit, payoff 1.5 (FEASIBILITY_STUDY §6). With zero or negative edge, none of them has a
positive expected result.

| Option | Goal | Probability (hypothetical edge) | Conditions | Recommendation |
|---|---|---|---|---|
| **A. Capability goal** | Within 6 months: one strategy that passes RMP-20 on broker data at all three cost levels, then compliant demo operation with zero policy breaches | Not a return target | Phase 5 evaluation; CEO approval per phase | **Recommended** |
| B. Longer horizon | $6,000 as a 36- to 60-month research target, reviewed every 6 months against measured results | +0.20R, 2% risk, 3/day: 85.6% in 36 months, 93.5% in 60 months (P(ruin) 13.2%). +0.10R: 2.45% and 12.34% (P(ruin) 74.0%) | Only after option A succeeds; probabilities re-estimated from the measured strategy | Possible later |
| C. Lower 6-month target | +50% ($450) or × 2 ($600) | $450: 40.82% at +0.10R, 84.05% at +0.20R. $600: 14.18% and 58.12% (2% risk, 3/day) | Only with a measured edge; demo first | Possible later |
| D. More capital | Start with $1,000–3,000 of non-debt capital | $6,000 in 6 months from $3,000: 14.64% at +0.10R, 58.63% at +0.20R. From $1,000: 0% and 0.85% | Non-borrowed money (FP-08) and a validated strategy; it puts more money at risk without creating an edge | **Not recommended now** |

Whatever is chosen, the following remain fixed: live trading stays disabled, new risk profiles stay in
BACKTEST, SIMULATION or DEMO, and no real-money risk is increased without a separate CEO approval.

## 7. Capital Policy

1. Trading capital is non-borrowed. Any addition is a CEO decision, recorded under FP-03 (FP-08).
2. Capital is never added to recover a loss, to restore the high-water mark or to chase a target. That
   would be martingale at the account level, which the directive prohibits.
3. A capital increase is considered only after a strategy has passed the Phase 5 evaluation and run
   compliantly in demo, and only in an amount the company can lose without harm.
4. Withdrawals and deposits adjust the high-water mark so that drawdown limits keep their meaning.

## 8. Financial Dashboard and Reporting

| Panel | Content | Rule |
|---|---|---|
| Equity | Demo and real equity, **always separate**, with high-water mark and drawdown | FP-01 |
| Net result | Trading P&L, operating costs and net result per month | FP-02 |
| AI cost | Today, month to date against the $5.00 budget, per event type, cache hit rate (view `v_ai_cost_by_event`) | FP-09, AP-07 |
| AI cost ratio | AI cost ÷ gross trading P&L per month | FP-06 |
| Research target | Distance to $6,000, plus the latest estimated probability of reaching it and of loss, labelled "research target, not a forecast" | FP-07 |
| Reconciliation | Daily match of database deals against MT5 deal history; any difference is an incident | FP-04 |

The monthly financial report (FP-05) contains the deterministic figures first. AI commentary is
optional and marked as such.

## 9. Review and Change Control

| Trigger | Action |
|---|---|
| Phase 5 evaluation report | Re-estimate every probability in §3, §4 and §6 from the measured strategy on broker data |
| Every 6 months, or after any drawdown halt | Review the plan and the chosen goal |
| Change of broker, account type or leverage | Re-run the sizing and cost assumptions (RMP-05, RMP-15, RMP-17) |
| Change of AI price or model | Update §5.2; the caps in AP-07 change only by CEO approval |

Changes follow COMPANY_POLICY §12. This plan never overrides a trading or risk rule.
