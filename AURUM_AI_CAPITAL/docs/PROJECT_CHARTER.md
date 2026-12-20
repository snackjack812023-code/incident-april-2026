# AURUM AI CAPITAL — Project Charter

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-001 |
| Version | 1.0.0 |
| Status | DRAFT — Pending CEO Approval |
| Owner | CTO |
| Approver | Founder & CEO |
| Phase | 1 — Project Foundation & Architecture |
| Last updated | 2026-12-20 |

> **Safety notice.** This project is a research and engineering program. It runs in **DEMO mode only**.
> Nothing in this repository is investment advice. No return is guaranteed. Real-money trading is
> out of scope for Phases 1–9 (see §5.2).

---

## 1. Purpose

AURUM AI CAPITAL is building an AI-assisted, rules-governed system that researches, tests and
(on a demo account) trades **XAUUSD** on **MetaTrader 5**. A team of AI agents analyses the market
and prepares decisions. Deterministic code and the Founder & CEO keep final control over every order:

- **AI agents advise.** They produce structured, schema-validated opinions.
- **A deterministic Risk Engine decides whether a trade is allowed.** It can veto anything.
- **The CEO approves** phase gates, policy changes and, in `DEMO_MANUAL` mode, each trade.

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

The project answers these problems with one design rule: **AI for analysis, deterministic code for
risk and execution, a human for governance.**

## 3. Objectives

### 3.1 Objectives in priority order

| # | Objective | Measure of success |
|---|---|---|
| O1 | **Capital preservation**: never violate the Trading Policy | Zero policy violations in every phase |
| O2 | **Evidence before exposure**: prove or disprove a positive expectancy after costs | Pre-registered backtest (Phase 5) and forward test (Phase 9) with a documented verdict |
| O3 | **Full auditability**: every decision can be traced and explained | 100% of decisions in the hash-chained audit log |
| O4 | **Operational reliability**: failures lead to NO TRADE, never to uncontrolled orders | Fault-injection matrix passes (TEST_PLAN §10) |
| O5 | **Cost discipline**: operating costs stay inside the approved budget | AI and infrastructure spend at or below budget every month |
| O6 | **Growth**: compound capital within policy limits | Net result after costs (evaluated only after O1–O5 hold) |

### 3.2 Financial reference points

| Item | Value | Note |
|---|---|---|
| Initial trading capital | **$300** | Demo account mirrors this balance |
| Long-term goal | **$6,000** | An aspiration, **not guaranteed**. Never used to justify more risk |
| Default risk per trade | 0.5% of risk base (≈ $1.50 at $300) | TP-02 |
| Hard maximum risk per trade | 1.0% (≈ $3.00 at $300) | TP-03 |
| Maximum drawdown | 5% from equity high-water mark (≈ $15 at $300) | TP-09 |
| Operating mode | **DEMO ONLY** | TP-14 |

## 4. Feasibility Assessment (Quant Reality Check)

The CEO asked for honesty about what the policy implies. These facts shape the architecture.

### 4.1 Growth horizon to the $6,000 goal

Growing $300 to $6,000 is a **20×** increase (ln 20 ≈ 3.0). The number of trades needed is
roughly `ln(20) / ln(1 + risk × expectancy)`. Variance drag is ignored, so real figures are worse.

| Risk per trade | Expectancy after costs | Trades to reach 20× | Years at 150 trades/yr | Years at 250 trades/yr |
|---|---|---|---|---|
| 0.5% | +0.2R | ~3,000 | ~20 | ~12 |
| 0.5% | +0.3R | ~2,000 | ~13 | ~8 |
| 0.5% | +0.5R | ~1,200 | ~8 | ~4.8 |
| 1.0% | +0.3R | ~1,000 | ~6.7 | ~4.0 |
| 1.0% | +0.5R | ~600 | ~4.0 | ~2.4 |

**Conclusion:** at 0.5% risk and one trade per day at most, the goal is a multi-year horizon even with
a strong, verified edge (+0.3R after costs is already strong). Reaching it sooner would need extra
capital or a proven edge. The goal is **never** a reason to raise risk.

### 4.2 The minimum-lot problem at $300 (most important technical finding)

Typical broker specification (to be verified in Phase 2, TP-11): XAUUSD contract size 100 oz per lot,
minimum volume 0.01 lot (= 1 oz). At 0.01 lot, every $1.00 move in gold equals about $1.00 profit or loss.

| Risk setting | Risk amount at $300 | Max stop distance at 0.01 lot (after 10% slippage reserve and $0.07 commission, TP-24) |
|---|---|---|
| 0.5% (default) | $1.50 | ≈ $1.28 of gold price |
| 1.0% (hard max, needs per-trade CEO approval) | $3.00 | ≈ $2.63 of gold price |

A stop of ~$1.28 is smaller than normal short-term noise in gold (one M5 candle often moves more).
The worked example in COMPANY_POLICY §4.2 shows the calculation step by step.
Because the Risk Engine **rounds lot size down** and rejects anything below the minimum lot (TP-25),
**most sensible setups will be rejected as NO TRADE** on a standard account. This is correct
behaviour, not a bug. Ways to resolve it are **CEO decisions** (Phase 2 gate):

1. Choose an account type with finer XAUUSD granularity (for example a cent account, or a broker
   offering 0.001 lot or a smaller contract size). Selection criterion:
   `volume_min × contract_size × typical_stop_distance ≤ 0.5% × equity`.
2. Add capital.
3. Accept that the system will rarely trade at $300 and treat the period as research.

Raising risk above policy is **not** an option.

### 4.3 The 5% drawdown circuit breaker will probably trigger

Monte Carlo simulation (20,000 runs, 0.5% risk per trade, compounding, profitable strategies):

| Strategy profile | Expectancy | P(DD ≥ 5%) within 150 trades | within 300 trades | within 600 trades |
|---|---|---|---|---|
| Win 45%, payoff 1.6R | +0.17R | 51% | 78% | 95% |
| Win 40%, payoff 2.0R | +0.20R | 58% | 84% | 98% |
| Win 50%, payoff 1.3R | +0.15R | 40% | 68% | 90% |

**Conclusion:** even a profitable strategy will probably hit the 5% limit within one to two years.
The breaker works as a safety net, but the CEO must approve a **post-breach review and restart
procedure** (COMPANY_POLICY §4.5). Without one, the system stops for good after the first breach.

### 4.4 AI operating cost versus expected trading profit

At $300 and 0.5% risk, one R is $1.50. With ~12.5 trades a month:

| Expectancy | Expected gross trading result per month |
|---|---|
| +0.2R | ≈ $3.75 |
| +0.3R | ≈ $5.63 |
| +0.5R | ≈ $9.38 |

An Investment Committee run on the default model costs roughly $0.50 per session
(SYSTEM_ARCHITECTURE §12.6): about $10.8 a month if it runs every trading day, or ≈ $12.8–$14.8 a month
including end-of-day reports. **At this capital
level, AI costs can exceed expected trading profit.** Mitigations built into the design:

- agents run only when a deterministic strategy has produced a candidate signal;
- a hard budget cap stops AI spending, and the system goes to NO TRADE when the budget is used up;
- the model tier for each agent is a CEO decision.

### 4.5 Backtesting AI decisions is biased

Large language models are trained on historical data. They may "remember" how gold moved in a
period, so **AI committee decisions cannot be fairly backtested on data from before the model's
training cutoff**. The design therefore separates the two:

- the **deterministic strategy** is backtested (Phase 5);
- the **AI overlay** (filters and vetoes) is judged only in **forward testing** (Phase 9).

## 5. Scope

### 5.1 In scope (Phases 1–9)

- The 18 core modules listed in SYSTEM_ARCHITECTURE §4.
- The AI organisation of 17 agent roles (AGENT_ROLES.md). The MVP uses 6: Chief of Staff,
  Market Analyst, News Analyst, CIO, Risk Manager and Internal Auditor.
- Python backend, MT5 integration (demo), SQLite, FastAPI, responsive CEO Dashboard,
  Google Apps Script / Sheets reporting, LINE Messaging API notifications, Git version control.
- Backtesting, demo execution, forward testing and evaluation.

### 5.2 Out of scope

| Item | Reason |
|---|---|
| Live trading with real money | Needs a separate CEO decision after Phase 9 and the multi-key arming procedure (SECURITY_POLICY §11.5). No live code path is built in Phases 1–9 |
| Assets other than XAUUSD | Focus |
| Managing third-party money or giving advice to others | Regulatory exposure |
| Automatic deposits or withdrawals | Capital movements are CEO-only, recorded by hand |
| Native mobile apps | A responsive web dashboard covers PC, tablet and mobile |
| High-frequency or latency-sensitive strategies | Not compatible with the policy (1 trade/day) or the infrastructure |

## 6. Stakeholders and Human Roles

| Role | Who | Responsibilities | Cannot |
|---|---|---|---|
| Founder & CEO | Human | Final approval: policy, phase gates, strategy registry, budgets, trades in `DEMO_MANUAL`, resume after halt | Override a Risk Engine rejection for an individual trade. The only route is a formal policy change for future trades |
| CTO (engineering role, AI-assisted) | Development function | Architecture, implementation, testing, phase reports | Approve its own phase gates; change the Trading Policy; enable live trading |
| AI Agent Organisation | Runtime software agents | Analysis and recommendations (AGENT_ROLES.md) | Execute, approve risk, see secrets, change policy |
| Broker (MT5 demo) | External | Execution venue, market data, account data | — |
| External services | Anthropic (AI API), LINE, Google | AI inference, notifications, reporting | Receive secrets other than their own credentials |

## 7. Governance

### 7.1 Chain of authority

```mermaid
flowchart TD
    CEO["Founder & CEO"] --> POL["Trading Policy (versioned, hash-verified)"]
    POL --> RE["Deterministic Risk Engine (veto)"]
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
- Strategy changes: new strategy version → backtest → CEO approval → registry entry.
- Prompt, schema or model changes: versioned like code; evaluated before use (AGENT_ROLES §10).

### 7.4 Escalation

| Severity | Example | Response |
|---|---|---|
| SEV1 | Order without stop loss, duplicate order, unknown position, secret leak | Automatic HALT, immediate LINE alert, CEO decision required to resume |
| SEV2 | MT5 or AI provider outage, data feed stale, drawdown warning | NO TRADE, alert, CTO investigates |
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
| P8 | Evidence-based iteration | Hypotheses and evaluation criteria are written down **before** testing |
| P9 | Cost discipline | AI calls only when they add value; hard budget caps |
| P10 | Small, tested increments | No big-bang integration; every phase is testable on its own |

## 9. Deliverables by Phase (summary)

| Phase | Name | Key deliverable | Gate artefact |
|---|---|---|---|
| 1 | Project Foundation & Architecture | Charter, policy, architecture, roles, schema, roadmap, security, test plan | Phase 1 report + `verify_phase1.py` PASS |
| 2 | Market Data & Database | SQLite migrations, read-only MT5 gateway, data quality checks, calendar ingestion, backups v1 | Data quality report |
| 3 | AI Agent MVP | LLM gateway, 6 MVP agents, orchestrator, committee in SIMULATION | Agent evaluation report |
| 4 | Strategy & Risk Engine | Strategy registry, baseline strategy spec, deterministic Risk Engine | Risk Engine test report (100% branch coverage) |
| 5 | Backtesting | Event-driven backtester with realistic costs, pre-registered evaluation | Backtest report |
| 6 | Demo Execution | Execution service, idempotency, reconciliation, minimal approval UI, kill switch | Demo execution test report |
| 7 | CEO Dashboard & Reporting | Premium responsive dashboard, LINE and Google Sheets reporting | UAT sign-off |
| 8 | Security, Testing & Audit | Hardening, fault injection, restore drill, internal audit | Security and audit report |
| 9 | Forward Testing & Evaluation | ≥ 60 trading days on demo with pre-registered criteria | Go / No-Go evaluation report |

Details and acceptance criteria: [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md).

## 10. Project-Level Success Criteria

1. Zero Trading Policy violations across all phases.
2. Zero duplicate orders and zero positions without a server-side stop loss.
3. 100% of decisions (including NO TRADE) recorded with reasons in the audit log.
4. Emergency Stop effective within 2 seconds, verified by test.
5. AI spend within the approved monthly budget.
6. A Phase 9 evaluation report with an evidence-based Go / No-Go recommendation, whatever the result.

## 11. Assumptions

| ID | Assumption | Verified in |
|---|---|---|
| A1 | The CEO provides a dedicated MT5 **demo** account whose specifications mirror the intended future live account type | Phase 2 |
| A2 | The account currency is USD (otherwise the Risk Engine uses broker-side conversion via `order_calc_profit`) | Phase 2 |
| A3 | A Windows 10/11 64-bit machine (or Windows VPS) can run MT5 and Python during market hours | Phase 2 |
| A4 | An AI API account with a dedicated key and spend limit is available | Phase 3 |
| A5 | A LINE Official Account (Messaging API channel) and a Google account are available | Phases 6–7 |
| A6 | An economic calendar source is approved (SYSTEM_ARCHITECTURE §11) | Phase 2 |

## 12. Constraints

- Policy constraints TP-01 to TP-14 are fixed by the CEO and cannot be relaxed by the project team.
- The `MetaTrader5` Python package runs on **Windows only** (PyPI ships `win_amd64` wheels only;
  verified 2026-12-20, version 5.0.6231). Linux CI uses a fake broker gateway.
- Small capital means low tolerance for operating cost.
- Single operator: the CEO is the only human approver. Approval latency affects `DEMO_MANUAL` trades.

## 13. Top Risks (summary)

The full risk register is in the Phase 1 completion report.

| ID | Risk | Mitigation |
|---|---|---|
| R1 | Minimum-lot constraint makes most trades infeasible at $300 | Broker or account-type selection criterion (§4.2); CEO decision at the Phase 2 gate |
| R2 | No positive expectancy exists after costs | Pre-registered backtest and forward test; accept a "No-Go" result |
| R3 | AI cost exceeds trading profit | Event-driven agent runs, budget caps, model tier per agent |
| R4 | LLM look-ahead bias inflates backtests | AI overlay evaluated only in forward tests |
| R5 | 5% drawdown breaker halts the system | Post-breach review procedure (COMPANY_POLICY §4.5) |
| R6 | Gaps or slippage exceed planned stop loss | Weekend-flat rule, news blackout, slippage buffer (TP-17, TP-20, TP-24) |
| R7 | Prompt injection through news content | Content treated as untrusted data; agents have no tools; ratchet principle |
| R8 | Windows host instability (updates, sleep, power) | Monitoring, watchdog, server-side SL, VPS option |
| R9 | Demo account specifications differ from live | Verify specs against intended live account before any live decision |
| R10 | Legal, regulatory or tax obligations | CEO to obtain local professional advice; out of the system's scope |

## 14. Indicative Operating Budget (monthly, to be confirmed by the CEO)

| Item | Estimate | Note |
|---|---|---|
| AI API | ≈ $0.40 – $15 | Depends on model tier and session frequency (SYSTEM_ARCHITECTURE §12.6); hard cap $20/month proposed |
| Windows host | $0 (existing PC) to ~$10–30 (Windows VPS) | Quote needed if VPS chosen |
| Economic calendar data | $0 (MT5 export) to paid API | Decision pending |
| LINE Messaging API | $0 (free plan quota) | Verify current Thai free-plan message quota |
| Google Apps Script / Sheets | $0 | Within free quotas |

## 15. Approval

| Role | Name | Decision | Date | Signature / Record |
|---|---|---|---|---|
| Founder & CEO | | ☐ Approved ☐ Approved with conditions ☐ Rejected | | |
| CTO | | Submitted | 2026-12-20 | Phase 1 report |
