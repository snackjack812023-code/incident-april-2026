# AURUM AI CAPITAL — Project Charter

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-001 |
| Version | 2.0.0 |
| Status | DRAFT — Pending CEO Approval (V2.0) |
| Supersedes | 1.0.0 (Phase 1, 2026-12-20) |
| Directive | CEO Directive V2.0 (2026-12-20): Multi-Risk Growth Research System |
| Owner | CTO |
| Approver | Founder & CEO |
| Phase | 1 — Project Foundation & Architecture (V2.0 revision) |
| Last updated | 2026-12-20 |

> **Safety notice.** This project is a research and engineering program. It runs in **DEMO mode only**.
> Every risk profile above Conservative exists only for BACKTEST, SIMULATION and DEMO experiments
> (TP-35). Nothing in this repository is investment advice. No return is guaranteed: $6,000 in 6 months
> is a **research target**, not a forecast (FP-07). Real-money trading is out of scope for Phases 1–9
> (see §5.2).

---

## 1. Purpose

AURUM AI CAPITAL is building an AI-assisted, rules-governed system that researches, tests and
(on a demo account) trades **XAUUSD** on **MetaTrader 5**. A team of AI agents analyses the market
and prepares decisions. Deterministic code and the Founder & CEO keep final control over every order:

- **AI agents advise.** They produce structured, schema-validated opinions.
- **A deterministic Risk Engine decides whether a trade is allowed.** It can veto anything.
- **The CEO approves** phase gates, policy changes, risk experiments and, in `DEMO_MANUAL` mode, each trade.

**V2.0 (CEO Directive, 2026-12-20)** turns the project into a **Multi-Risk Growth Research System**. It
measures, with verifiable data, how far capital can grow under four risk profiles (Conservative 0.5%,
Balanced 1%, Aggressive 2%, Extreme Research 3–5%), 1–5 entries per day, dynamic position sizing and a
compounding capital engine, without giving up the deterministic protections. The research question is
whether $300 can become $6,000 within 6 months, at what probability, and at what risk of loss.

This charter authorises **Phase 1 (Project Foundation & Architecture)** and defines how every later
phase is approved.

## 2. Problem Statement

1. Retail gold trading fails mostly through behaviour: oversized positions, moved stops, martingale,
   revenge trading and averaging down.
2. AI models can combine market structure, technical context and news quickly. They are also
   non-deterministic, can be wrong with high confidence, and can be manipulated by malicious text.
   They must never control money directly.
3. A small account ($300) leaves no room for operational mistakes: one duplicate order, missing stop
   or data error can cost more than a month of expected profit.
4. An ambitious growth target creates pressure to raise risk. The system must measure that trade-off
   honestly and must never let the target justify breaking a rule.

The project answers these problems with one design rule: **AI for analysis, deterministic code for
risk and execution, a human for governance.**

## 3. Objectives

### 3.1 Objectives in priority order

| # | Objective | Measure of success |
|---|---|---|
| O1 | **Capital preservation**: never violate the Trading Policy | Zero policy violations in every phase |
| O2 | **Evidence before exposure**: prove or disprove a positive expectancy after costs | Pre-registered backtest, out-of-sample, walk-forward and Monte Carlo (Phase 5) and forward test (Phase 9) with a documented verdict |
| O3 | **Full auditability**: every decision can be traced and explained | 100% of decisions in the hash-chained audit log |
| O4 | **Operational reliability**: failures lead to NO TRADE, never to uncontrolled orders | Fault-injection matrix passes (TEST_PLAN §10) |
| O5 | **Cost discipline**: operating costs stay inside the approved budget | AI spend ≤ $5.00 per month; all costs on the Financial Dashboard |
| O6 | **Growth research**: measure what each risk profile can achieve, and at what risk | Probability of reaching the research target, probability of ruin and drawdown per profile, from verifiable trades (FINANCIAL_PLAN §3–§4) |
| O7 | **Growth**: compound capital within policy limits | Net result after costs (evaluated only after O1–O6 hold) |

### 3.2 Financial reference points

| Item | Value | Note |
|---|---|---|
| Initial trading capital | **$300**, non-borrowed | FP-08; the demo account mirrors this balance |
| Research target | **$6,000 within 6 months** | **Not guaranteed**; on present evidence 0.00% probability (§4.1). Never used to justify more risk (FP-07) |
| Risk profiles | Conservative 0.5%, Balanced 1%, Aggressive 2%, Extreme Research 3–5% of the risk base | TP-35, RMP-01; above Conservative only in CEO-approved experiments in BACKTEST, SIMULATION or DEMO |
| Default without an approved experiment | Conservative: 0.5% risk, 1 entry per day, 1 open position, 5% drawdown limit | TP-02, TP-15, TP-35 |
| Hard ceilings (code constants) | 5% risk per trade, 5 entries per day, 3 open positions, 6% aggregate open risk, 10% daily loss, 30% drawdown limit | TP-03, TP-15, TP-31 to TP-33, TP-09 |
| Operating mode | **DEMO ONLY**; live trading disabled; no real-money risk increase | TP-14 |

## 4. Feasibility Assessment (Quant Reality Check)

The CEO asked for an honest feasibility study of the V2.0 target. Full study:
[research/FEASIBILITY_STUDY.md](../research/FEASIBILITY_STUDY.md) (AURUM-RES-002), under a protocol
pre-registered before any result was computed ([research/PROTOCOL.md](../research/PROTOCOL.md)).

### 4.1 The $6,000-in-6-months research target

Growing $300 to $6,000 in 126 trading days needs **+2.41% compounded every trading day** (× 20). Results
with 10,000 Monte Carlo paths per configuration and the V2.0 protection stack:

| Evidence | Probability of reaching $6,000 | Probability of ending below $300 |
|---|---|---|
| Observed out-of-sample trades of the nine pre-registered baselines and six walk-forward runs (bootstrap) | **0.00%** in every permitted configuration | 62% to 99% |
| Hypothetical net edge +0.10R per trade (best permitted configuration) | 0.27% | 30% |
| Hypothetical net edge +0.20R | 9.2% | 6% |
| Hypothetical net edge +0.30R | 54.7% | 0.3% |

The best baseline lost −0.037R per trade after costs out of sample, and none passed the pre-registered
criteria. A 10% chance needs about +0.25R per trade at 3–5 trades per day, an annualised Sharpe ratio of
about 5.5 to 7. **Conclusion: the target is not credible on present evidence. The binding constraint is
the edge.** Raising risk or trade frequency without an edge only raises the probability of ruin.
Options (capability goal, longer horizon, lower target, more non-debt capital) are in FINANCIAL_PLAN §6.

### 4.2 The minimum-lot problem at $300 (most important technical finding)

Typical broker specification (to be verified in Phase 2, TP-11): XAUUSD contract size 100 oz per lot,
minimum volume 0.01 lot (= 1 oz) on a standard account. At 0.01 lot, every $1.00 move in gold equals
about $1.00 profit or loss. The smallest possible risk at $300, including a $0.30/oz round-trip cost
(RMP-05):

| Account type (minimum position) | $4 stop | $7.50 stop | $16 stop |
|---|---|---|---|
| Standard (1 oz) | 1.43% | 2.60% | 5.43% → NO TRADE under every profile |
| Micro (0.1 oz) | 0.14% | 0.26% | 0.54% |
| Cent (0.01 oz equivalent) | 0.014% | 0.026% | 0.054% |

A stop of about $1.27, the most a Conservative 0.5% trade allows on a standard account at $300, is
smaller than normal short-term noise in gold. The worked example in COMPANY_POLICY §4.2 shows the
calculation step by step. Because the Risk Engine **rounds lot size down** and rejects anything below
the minimum lot (TP-25), and V2.0 **forbids tightening a stop to make a position fit** (TP-30), **most
setups are NO TRADE on a standard account**. This is correct behaviour, not a bug. Ways to resolve it are
**CEO decisions** (Phase 2 gate):

1. Choose an account type with finer XAUUSD granularity: a cent or micro account (TP-11, RMP-16).
   Selection criterion: `volume_min × contract_size × typical_stop_distance ≤ 0.5% × equity`.
2. Add non-borrowed capital (FP-08), only after a strategy is validated.
3. Accept that the system will rarely trade at $300 and treat the period as research.

Raising risk to make a trade fit is **not** an option.

### 4.3 Drawdown limits will trigger

With zero edge, the probability that the drawdown limit is reached within 6 months is 8.5% to 62.9% at
Conservative 0.5% with a 5% limit (1 to 5 trades per day), and 41.6% (3% risk) to 71.0% (5% risk) for
Extreme Research with a 30% limit at 5 trades per day. The protection stack (daily loss limit, cooldown, dynamic risk reduction,
profit lock) cuts that probability sharply: at 2% risk, a 20% limit and 5 trades per day, from 99.9% to
53.2%. Even a profitable strategy will hit a tight limit sooner or later, so the CEO-approved
**post-breach review and restart procedure** (COMPANY_POLICY §4.5) stays mandatory.

### 4.4 AI operating cost versus expected trading profit

The AI budget is capped at **$5.00 per month** ($0.50 per day, AP-07): $30 per 6 months, **10% of the
starting capital**. With a genuinely good strategy (+0.10R) at Balanced 1% and one trade per day, the
expected 6-month trading profit (about $22) is smaller than the AI budget. Mitigations built into the design:

- Python does every calculation and check; AI runs only on defined significant events, with a response
  cache (AP-13, SYSTEM_ARCHITECTURE §12.7);
- a hard budget cap stops AI spending, and the system goes to NO TRADE for signals that need an AI review;
- AI cost is shown on the Financial Dashboard (FP-09);
- the model tier for each agent is a CEO decision.

### 4.5 Backtesting AI decisions is biased

Large language models are trained on historical data. They may "remember" how gold moved in a
period, so **AI committee decisions cannot be fairly backtested on data from before the model's
training cutoff**. The design therefore separates the two:

- the **deterministic strategy** is backtested (Phase 5);
- the **AI overlay** (filters and vetoes) is judged only in **forward testing** (Phase 9).

## 5. Scope

### 5.1 In scope (Phases 1–9)

- The core modules listed in SYSTEM_ARCHITECTURE §4, including the V2.0 modules: Dynamic Position
  Sizing and Compound Capital Engine, Multi-Session Trading Engine, Risk Experiment Manager and Research
  Lab (backtest, out-of-sample, walk-forward, Monte Carlo).
- The AI organisation of 17 agent roles (AGENT_ROLES.md). The MVP uses 6: Chief of Staff,
  Market Analyst, News Analyst, CIO, Risk Manager and Internal Auditor.
- Python backend, MT5 integration (demo), SQLite, FastAPI, responsive CEO Dashboard with a Financial
  Dashboard (including AI cost), Google Apps Script / Sheets reporting, LINE Messaging API
  notifications, Git version control.
- Backtesting, demo execution, forward testing and evaluation under each approved risk experiment.

### 5.2 Out of scope

| Item | Reason |
|---|---|
| Live trading with real money | Needs a separate CEO decision after Phase 9 and the multi-key arming procedure (SECURITY_POLICY §11.5). No live code path is built in Phases 1–9 |
| Any risk increase on a real-money account | Prohibited by the V2.0 directive (TP-14); new profiles are research-only |
| Martingale, revenge trading, averaging down, grid recovery, hedging | Prohibited (TP-05 to TP-08, RMP-18) |
| Assets other than XAUUSD | Focus |
| Managing third-party money or giving advice to others | Regulatory exposure |
| Automatic deposits or withdrawals | Capital movements are CEO-only, recorded by hand (FP-03) |
| Native mobile apps | A responsive web dashboard covers PC, tablet and mobile |
| High-frequency or latency-sensitive strategies | Not compatible with the policy (at most 5 entries per day) or the infrastructure |

## 6. Stakeholders and Human Roles

| Role | Who | Responsibilities | Cannot |
|---|---|---|---|
| Founder & CEO | Human | Final approval: policy, phase gates, strategy registry, risk experiments, budgets, trades in `DEMO_MANUAL`, resume after halt | Override a Risk Engine rejection for an individual trade. The only route is a formal policy change for future trades |
| CTO (engineering role, AI-assisted) | Development function | Architecture, implementation, testing, research, phase reports | Approve its own phase gates; change the Trading Policy; approve a risk experiment; enable live trading |
| AI Agent Organisation | Runtime software agents | Analysis and recommendations (AGENT_ROLES.md) | Execute, approve risk, select or change a risk profile, see secrets, change policy |
| Broker (MT5 demo) | External | Execution venue, market data, account data | — |
| External services | Anthropic (AI API), LINE, Google | AI inference, notifications, reporting | Receive secrets other than their own credentials |

## 7. Governance

### 7.1 Chain of authority

```mermaid
flowchart TD
    CEO["Founder & CEO"] --> POL["Trading Policy (versioned, hash-verified)"]
    CEO --> EXP["Risk experiments (BACKTEST / SIMULATION / DEMO)"]
    POL --> RE["Deterministic Risk Engine (veto)"]
    EXP -->|stricter-only parameters| RE
    RE --> HAG["Human Approval Gateway"]
    HAG --> EX["Execution Service (MT5 DEMO)"]
    AG["AI Agents (advisory only)"] -->|structured proposals| RE
```

### 7.2 Phase-gate process

Every phase follows the same cycle and **no phase starts before the previous gate is approved**:

1. **Plan**: scope and acceptance criteria (DEVELOPMENT_ROADMAP.md).
2. **Build**: small, tested increments on a feature branch.
3. **Verify**: automated tests plus the phase verification script.
4. **Report**: phase completion report (Thai) with results, gaps and risks.
5. **CEO decision**: `APPROVED`, `APPROVED WITH CONDITIONS` or `REJECTED`, recorded in the report.

### 7.3 Change control

- Code changes: Git branch → automated tests → review → merge.
- Policy changes: COMPANY_POLICY §12 (CEO approval, version bump, new hash).
- Strategy changes: new strategy version → pre-registration → backtest → CEO approval → registry entry.
- Risk experiments: written experiment record → CEO approval → effective after the cooling-off period
  (RMP-02, RMP-04). AI can never create, change or activate one (AP-14).
- Prompt, schema or model changes: versioned like code; evaluated before use (AGENT_ROLES §10).

### 7.4 Escalation

| Severity | Example | Response |
|---|---|---|
| SEV1 | Order without stop loss, duplicate order, unknown position, secret leak, drawdown limit breach | Automatic HALT, immediate LINE alert, CEO decision required to resume |
| SEV2 | MT5 or AI provider outage, data feed stale, drawdown warning, daily loss limit reached | NO TRADE, alert, CTO investigates |
| SEV3 | Report or notification delivery failure | Retry, dashboard warning |
| SEV4 | Cosmetic or documentation issue | Next planned release |

## 8. Guiding Principles

| ID | Principle | Meaning in practice |
|---|---|---|
| P1 | Safety over profit | When in doubt: NO TRADE |
| P2 | Deterministic control, AI advice | Only deterministic code can approve or size a trade |
| P3 | Fail closed | Any error, missing data or uncertainty leads to NO TRADE |
| P4 | Ratchet principle | AI and humans at runtime can only make a decision more conservative, never less |
| P5 | Single source of truth | Broker for positions and fills; database for decisions and approvals; policy file for rules |
| P6 | Audit everything | Every decision, input snapshot and approval is recorded in a tamper-evident log |
| P7 | Least privilege | Each component holds only the secrets and permissions it needs; AI holds none |
| P8 | Evidence-based iteration | Hypotheses and evaluation criteria are written down **before** testing; configurations are never chosen by maximum profit alone |
| P9 | Cost discipline | Python first, AI only on events; hard budget caps |
| P10 | Small, tested increments | No big-bang integration; every phase is testable on its own |
| P11 | Targets never drive risk | A growth target never justifies a larger risk, a new profile or a relaxed rule |

## 9. Deliverables by Phase (summary)

| Phase | Name | Key deliverable | Gate artefact |
|---|---|---|---|
| 1 | Project Foundation & Architecture | Charter, policy, architecture, roles, schema, roadmap, security, test plan; V2.0 risk and financial documents and feasibility study | Phase 1 report, Revised Project Blueprint V2.0 + `verify_phase1.py` PASS |
| 2 | Market Data & Database | SQLite migrations, read-only MT5 gateway, broker contract specification and account-type verification, data quality checks, calendar ingestion, backups v1 | Data quality report |
| 3 | AI Agent MVP | LLM gateway with event triggers and response cache, 6 MVP agents, orchestrator, committee in SIMULATION | Agent evaluation report |
| 4 | Strategy & Risk Engine | Strategy registry, Dynamic Position Sizing and Compound Capital Engine, Multi-Session Trading Engine, Risk Experiment Manager, deterministic Risk Engine with the V2.0 protection stack | Risk Engine test report (100% branch coverage) |
| 5 | Backtesting & Research Lab | Event-driven backtester with realistic costs; out-of-sample, walk-forward and Monte Carlo (≥ 10,000 paths) on broker data; RMP-20 evaluation per profile | Backtest and risk-profile evaluation report |
| 6 | Demo Execution | Execution service, idempotency, reconciliation, minimal approval UI, kill switch | Demo execution test report |
| 7 | CEO Dashboard & Reporting | Responsive dashboard with Financial Dashboard and AI cost panel, LINE and Google Sheets reporting | UAT sign-off |
| 8 | Security, Testing & Audit | Hardening, fault injection, restore drill, internal audit | Security and audit report |
| 9 | Forward Testing & Evaluation | ≥ 60 trading days on demo per approved experiment, with pre-registered criteria | Go / No-Go evaluation report |

Details and acceptance criteria: [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md).

## 10. Project-Level Success Criteria

1. Zero Trading Policy violations across all phases.
2. Zero duplicate orders and zero positions without a server-side stop loss.
3. 100% of decisions (including NO TRADE) recorded with reasons in the audit log.
4. Emergency Stop effective within 2 seconds, verified by test.
5. AI spend within the approved budget ($5.00 per month) and visible on the Financial Dashboard.
6. No risk profile above Conservative used outside an approved BACKTEST, SIMULATION or DEMO experiment.
7. A Phase 9 evaluation report with an evidence-based Go / No-Go recommendation, whatever the result.

## 11. Assumptions

| ID | Assumption | Verified in |
|---|---|---|
| A1 | The CEO provides a dedicated MT5 **demo** account whose specifications mirror the intended future live account type (standard, micro or cent) | Phase 2 |
| A2 | The account currency is USD (otherwise the Risk Engine uses broker-side conversion via `order_calc_profit`) | Phase 2 |
| A3 | A Windows 10/11 64-bit machine (or Windows VPS) can run MT5 and Python during market hours | Phase 2 |
| A4 | An AI API account with a dedicated key and spend limit is available | Phase 3 |
| A5 | A LINE Official Account (Messaging API channel) and a Google account are available | Phases 6–7 |
| A6 | An economic calendar source is approved (SYSTEM_ARCHITECTURE §11) | Phase 2 |
| A7 | Broker history, spreads and commissions are available to repeat the feasibility study on broker data | Phase 5 |

## 12. Constraints

- Policy constraints TP-01 to TP-36 are fixed by the CEO and cannot be relaxed by the project team.
- The `MetaTrader5` Python package runs on **Windows only** (PyPI ships `win_amd64` wheels only;
  verified 2026-12-20, version 5.0.6231). Linux CI uses a fake broker gateway.
- Small capital means low tolerance for operating cost.
- Single operator: the CEO is the only human approver. Approval latency affects `DEMO_MANUAL` trades.

## 13. Top Risks (summary)

The full risk register is in the Revised Project Blueprint V2.0 (docs/reports).

| ID | Risk | Mitigation |
|---|---|---|
| R1 | Minimum-lot constraint makes most trades infeasible at $300 | Account-type selection criterion (§4.2); CEO decision at the Phase 2 gate |
| R2 | No positive expectancy exists after costs (confirmed for all nine baselines) | Pre-registered research; accept a "No-Go" result; never compensate with risk |
| R3 | AI cost exceeds trading profit | Event-driven agent runs, cache, budget caps ($5/month), model tier per agent |
| R4 | LLM look-ahead bias inflates backtests | AI overlay evaluated only in forward tests |
| R5 | Drawdown limits halt the system | Protection stack; post-breach review procedure (COMPANY_POLICY §4.5) |
| R6 | Gaps or slippage exceed planned stop loss | Weekend-flat rule, news blackout, slippage reserve (TP-17, TP-20, TP-24) |
| R7 | Prompt injection through news content | Content treated as untrusted data; agents have no tools; ratchet principle |
| R8 | Windows host instability (updates, sleep, power) | Monitoring, watchdog, server-side SL, VPS option |
| R9 | Demo account specifications differ from live | Verify specs against intended live account before any live decision |
| R10 | Legal, regulatory or tax obligations | CEO to obtain local professional advice; out of the system's scope |
| R11 | Pressure to raise risk to chase the research target | AI cannot change profiles (AP-14); escalation only by CEO experiment with cooling-off (RMP-04); P11 |
| R12 | Overfitting during strategy search | Pre-registration, out-of-sample and walk-forward, plateau and high-cost checks (RMP-20) |
| R13 | Repository exposure (public repository, personal data in unrelated files) | Repository made private before Phase 2; security audit findings (SECURITY_POLICY §10.4) |

## 14. Indicative Operating Budget (monthly, to be confirmed by the CEO)

| Item | Estimate | Note |
|---|---|---|
| AI API | ≤ $5.00 (hard cap); practical target $1–2 in Phases 2–5 | AP-07, FINANCIAL_PLAN §5.2 |
| Windows host | $0 (existing PC) to ~$10–30 (Windows VPS) | Quote needed if VPS chosen; at $300 capital, every fixed cost weighs heavily (FINANCIAL_PLAN §5.3) |
| Economic calendar data | $0 (MT5 export) to paid API | Decision pending |
| LINE Messaging API | $0 (free plan quota) | Verify current Thai free-plan message quota |
| Google Apps Script / Sheets | $0 | Within free quotas |

## 15. Approval

| Role | Name | Decision | Date | Signature / Record |
|---|---|---|---|---|
| Founder & CEO | | ☐ Approved ☐ Approved with conditions ☐ Rejected | | |
| CTO | | Submitted (V2.0) | 2026-12-20 | Revised Project Blueprint V2.0 |
