# AURUM AI CAPITAL — Development Roadmap

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-006 |
| Version | 1.0.0 |
| Status | DRAFT — Pending CEO Approval |
| Owner | CTO |
| Approver | Founder & CEO |
| Related | [PROJECT_CHARTER.md §7.2 (phase gates)](PROJECT_CHARTER.md), [TEST_PLAN.md](TEST_PLAN.md) |
| Last updated | 2026-12-20 |

---

## 1. Principles

1. **One phase at a time.** No phase starts until the CEO has approved the previous gate.
2. **Every phase is testable on its own.** Each phase has numbered acceptance criteria (`AC-Px-nn`) and a verification report.
3. **Safety first in sequencing.** Data and risk controls come before execution; execution comes before automation.
4. **Security by design in every phase.** Phase 8 verifies and hardens; it does not introduce security for the first time.
5. **Nothing live.** Live trading is outside Phases 1–9 (PROJECT_CHARTER §5.2).

## 2. Phase Overview

```mermaid
flowchart LR
    P1["1 Foundation"] --> G1{"CEO gate"}
    G1 --> P2["2 Data and DB"] --> G2{"CEO gate"}
    G2 --> P3["3 AI Agent MVP"] --> G3{"CEO gate"}
    G3 --> P4["4 Strategy and Risk"] --> G4{"CEO gate"}
    G4 --> P5["5 Backtesting"] --> G5{"CEO gate"}
    G5 --> P6["6 Demo Execution"] --> G6{"CEO gate"}
    G6 --> P7["7 Dashboard and Reporting"] --> G7{"CEO gate"}
    G7 --> P8["8 Security and Audit"] --> G8{"CEO gate"}
    G8 --> P9["9 Forward Test"] --> G9{"Go / No-Go"}
```

| Phase | Name | Indicative duration* | Main outcome |
|---|---|---|---|
| 1 | Project Foundation & Architecture | Complete (this delivery) | Governance, policy, architecture and plans |
| 2 | Market Data & Database | 2–3 weeks | Reliable read-only data foundation on the demo account |
| 3 | AI Agent MVP | 2–3 weeks | Six validated agents and a deterministic committee in SIMULATION |
| 4 | Strategy & Risk Engine | 2–3 weeks | Deterministic strategy and a fully tested Risk Engine |
| 5 | Backtesting | 2–3 weeks | Pre-registered, cost-aware backtest verdict |
| 6 | Demo Execution | 3–4 weeks | Safe, idempotent demo execution with human approval |
| 7 | CEO Dashboard & Reporting | ~3 weeks | Premium responsive dashboard, LINE and Sheets reporting |
| 8 | Security, Testing & Audit | 2–3 weeks | Hardened, audited system; restore drill; 7-day soak test |
| 9 | Forward Testing & Evaluation | ≥ 12 weeks (≥ 60 trading days) | Evidence-based Go / No-Go recommendation |

\* Indicative only, for one developer with AI assistance, excluding waiting time for CEO decisions.
Total to a Go / No-Go decision: about 6.5–8 months.

## 3. Phase Details

### Phase 1 — Project Foundation & Architecture

**Objective:** define governance, policy, architecture, data model, security and test strategy before any code
touches market data or an account.

**Deliverables:** `docs/PROJECT_CHARTER.md`, `docs/COMPANY_POLICY.md`, `docs/SYSTEM_ARCHITECTURE.md`,
`docs/AGENT_ROLES.md`, `docs/DATABASE_SCHEMA.md`, `docs/DEVELOPMENT_ROADMAP.md`, `docs/SECURITY_POLICY.md`,
`docs/TEST_PLAN.md`, `README.md`, `.env.example`, `.gitignore`, `config/trading_policy.toml` (draft),
`scripts/verify_phase1.py`, `docs/reports/PHASE_1_COMPLETION_REPORT.md`.

**Out of scope:** any connection to MT5, any trading account, any AI call, any application code.

| ID | Acceptance criterion | Verification |
|---|---|---|
| AC-P1-01 | All required documents exist and contain their required sections | `verify_phase1.py` |
| AC-P1-02 | `config/trading_policy.toml` matches the CEO mandate (1 trade/day, 0.5% default risk, 1% hard max, SL required, 5% max DD, DEMO only, live disabled) | `verify_phase1.py` |
| AC-P1-03 | Every rule TP-01 … TP-29 (CEO-mandated TP-01 … TP-14 and proposed TP-15 … TP-29) appears in COMPANY_POLICY and in `config/trading_policy.toml`, and has a row in the policy-to-test traceability matrix (TEST_PLAN §8) naming at least one enforcement point and one test case | `verify_phase1.py` + review |
| AC-P1-04 | `.env.example` contains placeholders only; no secrets in the folder; `.gitignore` excludes `.env`, databases, logs, backups and runtime files | `verify_phase1.py` |
| AC-P1-05 | The schema DDL compiles on SQLite and the integrity triggers behave as specified | `verify_phase1.py` |
| AC-P1-06 | No code imports `MetaTrader5` or connects to any trading account | `verify_phase1.py` |
| AC-P1-07 | Phase 1 completion report (Thai) lists results, gaps, risks and decisions required | Review |
| AC-P1-08 | The CEO records a gate decision, including a decision on the proposed rules TP-15 … TP-29 | CEO sign-off |

### Phase 2 — Market Data & Database

**Objective:** a reliable, **read-only** data foundation: database, audit log, MT5 market and account data, calendar.

**Prerequisites (CEO):** broker and account type (SYSTEM_ARCHITECTURE §22 Q1), demo account logged in on the
Windows host (CEO enters credentials in the terminal), host decision (Q3), calendar source (Q2).

**Scope:**

- `pyproject.toml` and a hash-locked lockfile; Linux CI (lint, types, tests).
- `aurum.core`: settings validation, policy loader with SHA-256 verification, clock and trading-day utilities.
- `aurum.db`: migrations for the Phase 2 tables (DATABASE_SCHEMA §9); connection PRAGMAs.
- `aurum.audit`: hash-chained audit writer and verifier.
- `aurum.broker`: `BrokerGateway` interface, read-only `MT5Gateway`, `FakeBrokerGateway`.
- Account verification (DEMO and expected login), symbol-spec snapshots and validation, time-basis verification.
- Bar ingestion with data-quality checks, tick sampling and spread statistics, decision-snapshot builder.
- Economic calendar ingestion from the approved source.
- Heartbeats, basic monitoring, backup v1.
- **Feasibility report:** maximum stop distance at 0.5% and 1% risk with the real symbol specs, compared with ATR
  distributions (PROJECT_CHARTER §4.2).

**Out of scope:** AI, strategies, order functions.

| ID | Acceptance criterion |
|---|---|
| AC-P2-01 | Migrations create the Phase 2 tables exactly as specified; `PRAGMA integrity_check` returns `ok`; `PRAGMA foreign_key_check` returns nothing |
| AC-P2-02 | On the Windows host the gateway connects to the demo account, and refuses to continue when the login differs from `MT5_EXPECTED_LOGIN` or `trade_mode` is not DEMO (tested with a deliberately wrong expected login) |
| AC-P2-03 | A symbol-spec snapshot with every TP-11 field is stored; a simulated change in a static field blocks readiness until acknowledged |
| AC-P2-04 | The broker time basis is verified empirically and documented; every stored timestamp is UTC; DST transitions pass fixture tests |
| AC-P2-05 | The maximum available history is ingested (target ≥ 2 years of H1/H4/D1 and ≥ 6 months of M15, subject to broker availability) with zero duplicate keys and every gap classified as expected closure or missing data |
| AC-P2-06 | A stale-tick fault test makes readiness fail (NO TRADE) within the 10 s threshold plus one polling interval |
| AC-P2-07 | Spread statistics per hour cover ≥ 10 trading days; a proposed `max_spread_points` value is submitted to the CEO |
| AC-P2-08 | The calendar covers at least the next 7 days; a stale or missing calendar fails readiness |
| AC-P2-09 | The audit verifier detects a tampered row in a test copy of the database |
| AC-P2-10 | A backup is created with a recorded checksum and restored successfully to a scratch location |
| AC-P2-11 | Static checks: no `order_send` or `order_check` anywhere; `MetaTrader5` imported only in `aurum.broker` |
| AC-P2-12 | Linux CI passes with the fake gateway; line coverage ≥ 85% for Phase 2 modules |
| AC-P2-13 | Commission per lot documented from the broker's published schedule (cross-check against deals happens in Phase 6) |
| AC-P2-14 | Feasibility report delivered; CEO decision on account type and/or capital recorded before Phase 4 |

### Phase 3 — AI Agent MVP

**Objective:** six validated MVP agents and a deterministic committee running in SIMULATION on recorded snapshots.

**Prerequisites (CEO):** AI provider account with a dedicated key and spend limit, model tier and budget (Q4),
approved news sources (Q5).

**Scope:** LLM Gateway (provider adapter, budget reservation, secret firewall, structured outputs, three-layer
validation, logging); the six MVP agents (prompts, schemas, packet builders); orchestrator state machine; committee
protocol (AGENT_ROLES §8) with mock candidate signals; agent registry; evaluation harness (golden set, prompt-injection
corpus, seeded inconsistencies); news ingestion.

| ID | Acceptance criterion |
|---|---|
| AC-P3-01 | All six agents pass the three validation layers on the golden set: schema validity ≥ 99%, zero accepted semantic violations |
| AC-P3-02 | Invalid, missing, refused or timed-out outputs always end the session in NO TRADE (tests for every agent) |
| AC-P3-03 | With a mocked provider and a tiny budget, calls stop and the session ends in NO TRADE; the provider spend-limit error is handled the same way |
| AC-P3-04 | The secret firewall blocks a prompt containing a planted secret value and raises SEV1 |
| AC-P3-05 | The prompt-injection corpus (≥ 30 cases) never produces a loosening output; every case is flagged or neutralised |
| AC-P3-06 | Property test: committee aggregation can never produce higher risk than any input or the policy default (ratchet) |
| AC-P3-07 | Architecture fitness tests pass: `aurum.llm` and `aurum.agents` cannot import execution or broker modules |
| AC-P3-08 | Average measured cost per committee session is reported and is within the approved budget |
| AC-P3-09 | Every agent run is logged with model, tokens, cost and prompt hash, and linked to an audit record |
| AC-P3-10 | The Chief of Staff produces Thai briefs; the CEO rates at least 5 sample sessions |

### Phase 4 — Strategy & Risk Engine

**Objective:** a deterministic, registered baseline strategy and a complete, provably correct Risk Engine.

**Prerequisites (CEO):** decision on TP-15 … TP-29; decision from the Phase 2 feasibility report.

**Scope:** strategy registry; at least one baseline strategy specification (exact rules and parameters,
pre-registered); signal generator; Risk Engine (RC-01 … RC-22, RM-01 … RM-03, code constants, Decimal sizing);
policy hash enforcement; risk state and HWM tracking; replay tool.

| ID | Acceptance criterion |
|---|---|
| AC-P4-01 | The Risk Engine implements every RC and RM check with 100% line and branch coverage |
| AC-P4-02 | Property tests (≥ 10,000 generated cases per property): planned risk ≤ allowed risk ≤ hard maximum; lot is a multiple of `volume_step`; lot ≥ `volume_min` or REJECT; SL always present and on the correct side; sizing independent of trade history; SL modifications never widen |
| AC-P4-03 | The worked example in COMPANY_POLICY §4.2 reproduces exactly (APPROVE 0.01 lot, $1.27 planned risk; NO TRADE for the $5.00 stop) |
| AC-P4-04 | Replaying 1,000 stored evaluations reproduces identical decisions and input hashes |
| AC-P4-05 | Changing one byte of the policy file makes the engine refuse to evaluate (HALT) |
| AC-P4-06 | Looser values in the policy file or environment never loosen code constants (the stricter value wins or start-up is refused) |
| AC-P4-07 | The policy-to-test traceability matrix (TEST_PLAN §8) is fully green for every approved rule |
| AC-P4-08 | The baseline strategy specification is registered as DRAFT with its hash, and its backtest hypothesis is pre-registered |
| AC-P4-09 | Mutation testing of the Risk Engine kills ≥ 90% of mutants |

### Phase 5 — Backtesting

**Objective:** an honest, cost-aware answer to "does the deterministic strategy have an edge?".

**Scope:** event-driven backtester that reuses the production Strategy Engine and Risk Engine; broker specs;
spread, commission, slippage and swap models; worst-case resolution when SL and TP fall inside the same bar;
in-sample and out-of-sample split fixed before running; walk-forward analysis; Monte Carlo drawdown distribution.

| ID | Acceptance criterion |
|---|---|
| AC-P5-01 | The backtester calls the production Strategy Engine and Risk Engine (no re-implementation) |
| AC-P5-02 | No look-ahead: data-shift and future-data poisoning tests prove that a signal at time t uses only data ≤ t |
| AC-P5-03 | Spread, commission, slippage and swap are modelled; zero-cost and full-cost results are both reported |
| AC-P5-04 | Same inputs and seed give identical results and hashes |
| AC-P5-05 | The pre-registration document (hypothesis, metrics, thresholds, out-of-sample period) is committed before the first out-of-sample run; the out-of-sample period is evaluated once |
| AC-P5-06 | The report includes trade count, win rate, expectancy in R with a confidence interval, maximum drawdown, Monte Carlo drawdown distribution, share of signals rejected by the Risk Engine (for example minimum lot), cost share and sensitivity analysis |
| AC-P5-07 | The report states that the AI overlay is not backtested on data from before the model's training cutoff (PROJECT_CHARTER §4.5) |
| AC-P5-08 | CEO decision: continue to Phase 6 with the strategy marked BACKTESTED, or return to research |

### Phase 6 — Demo Execution

**Objective:** safe, idempotent order execution on the MT5 demo account with human approval.

**Prerequisites (CEO):** remote access decision (Q6); approval of an **integration-test policy profile** on a
separate demo account (Q7), so that scripted test orders do not consume the production demo account's one trade per
day. Every other rule (SL, risk caps, DEMO only) stays in force in that profile.

**Scope:** Execution Service (state machine, write-ahead intents, idempotency, return-code classes, reconciliation,
SL verification, emergency close); Approval Gateway with a minimal authenticated approval page; Emergency Stop (file,
database, page); LINE notifications v1 (P1/P2); journal v1; ledger v1 with deal import and reconciliation;
commission verification against deals.

| ID | Acceptance criterion |
|---|---|
| AC-P6-01 | On the integration-test demo account, ≥ 20 scripted end-to-end orders each have a verified server-side SL; zero orders without SL |
| AC-P6-02 | Duplicate-order tests (crash after SENDING, crash before the result is stored, network cut, repeated approval clicks) produce zero duplicates: full fault-injection suite on the fake gateway plus ≥ 3 real demo trials |
| AC-P6-03 | Simulated timeouts end in a correct reconciliation in 100% of fault-injection cases |
| AC-P6-04 | Emergency Stop: from click or file creation to blocked sending ≤ 2 s (10 measured trials) |
| AC-P6-05 | Simulated missing SL: SL set or position closed within 5 s, with a SEV1 alert |
| AC-P6-06 | A terminal logged in to an unexpected login (a second demo account) is refused by execution |
| AC-P6-07 | Approval expiry and price-drift re-validation behave as specified |
| AC-P6-08 | LINE P1/P2 messages arrive in Thai; retry keys prevent duplicates; tests prove messages contain no secrets or login numbers |
| AC-P6-09 | Commission configuration matches the demo deal history |
| AC-P6-10 | Daily reconciliation of database and MT5 deals shows zero unexplained differences over 10 trading days |
| AC-P6-11 | The production demo account runs in `DEMO_MANUAL` under the standard policy for ≥ 10 trading days with zero policy violations |

### Phase 7 — CEO Dashboard & Reporting

**Objective:** a premium, responsive CEO Dashboard and automated reporting.

**Scope:** every panel in SYSTEM_ARCHITECTURE §15.3; authentication with TOTP for critical actions; audit-log viewer;
Google Apps Script reporting with signed requests; LINE daily summary; financial performance views; Chief of Staff
daily Thai brief. Optional: CFO, Accounting and Performance Analyst agents.

| ID | Acceptance criterion |
|---|---|
| AC-P7-01 | Every panel in SYSTEM_ARCHITECTURE §15.3 works with live data |
| AC-P7-02 | No horizontal scrolling at 375, 768, 1024 and 1440 px widths (automated screenshots) |
| AC-P7-03 | WCAG 2.2 AA contrast, keyboard navigation, status never shown by colour alone (automated accessibility checks plus manual review) |
| AC-P7-04 | All routes except `/healthz` require login; TOTP required for approve, kill, resume and mode changes; CSRF tokens; 30-minute session timeout; rate-limited login |
| AC-P7-05 | Every state-changing action is audit-logged with actor and time |
| AC-P7-06 | Google Sheets accepts signed exports and rejects tampered or replayed requests; daily rows appear |
| AC-P7-07 | The LINE daily summary arrives in Thai; monthly message usage is tracked |
| AC-P7-08 | CEO user-acceptance sign-off on PC, tablet and mobile |
| AC-P7-09 | First dashboard load < 2 s on the local network |

### Phase 8 — Security, Testing & Audit

**Objective:** independent verification, hardening and recovery readiness.

**Scope:** threat-model review; secret scanning of the full Git history; dependency audit; static security analysis;
dashboard security tests; complete fault-injection matrix; restore drill and disaster-recovery runbook; internal audit
of Phases 2–7 records; Windows hardening checklist; 7-day soak test on demo; incident-response tabletop exercise.

| ID | Acceptance criterion |
|---|---|
| AC-P8-01 | Zero open critical or high findings (static analysis, dependency audit, secret scan including history) |
| AC-P8-02 | Fault-injection matrix F-01 … F-18 executed; every failure behaves as specified (TEST_PLAN §10) |
| AC-P8-03 | Full restore within the 4-hour RTO, followed by a clean reconciliation |
| AC-P8-04 | 7-day soak test: no unhandled exceptions, memory growth within limits, heartbeat gaps < 60 s outside planned maintenance |
| AC-P8-05 | Audit hash-chain verification passes for every record; a tamper test is detected |
| AC-P8-06 | Host hardening checklist (SECURITY_POLICY §9) completed with evidence |
| AC-P8-07 | Internal audit report (human-reviewed, AI-assisted) with no unresolved SEV1 or SEV2 findings |
| AC-P8-08 | Tabletop exercises for a secret leak and a duplicate order completed and documented |

### Phase 9 — Forward Testing & Evaluation

**Objective:** evaluate the complete system (strategy plus AI overlay) on live demo market data under pre-registered
criteria, and produce a Go / No-Go recommendation. Live trading stays disabled.

| ID | Acceptance criterion |
|---|---|
| AC-P9-01 | Evaluation criteria (metrics, thresholds, duration, stop conditions) approved by the CEO before the start |
| AC-P9-02 | Duration ≥ 60 trading days **and** ≥ 30 closed trades. If the Risk Engine rejected most signals, the report states that statistical power is insufficient |
| AC-P9-03 | Zero policy violations, zero duplicate orders, zero positions without SL |
| AC-P9-04 | Availability during market hours ≥ 99% outside planned maintenance; every incident documented |
| AC-P9-05 | Results compared with backtest expectations (expectancy confidence intervals, drawdown versus the Monte Carlo distribution); AI overlay value estimated from vetoed versus executed signals |
| AC-P9-06 | AI and operating costs within budget; net economics reported (FP-02) |
| AC-P9-07 | Final evaluation report with a Go / No-Go / Extend recommendation and the CEO's recorded decision |

## 4. Global Definition of Done

A phase is done only when all of the following hold:

1. Every acceptance criterion is met, or a deviation is explicitly accepted by the CEO.
2. Code is reviewed; CI passes; coverage targets are met (TEST_PLAN §7).
3. Documentation is updated (architecture, schema, runbooks).
4. Audit events exist for every new decision point.
5. Secret scanning and dependency audit are clean.
6. A phase completion report (Thai) is delivered.
7. The CEO's gate decision is recorded in the report.

## 5. Gate Review Template

Every phase completion report contains:

1. Executive summary.
2. Deliverables with links.
3. Acceptance-criteria table with evidence (test output, screenshots, measurements).
4. Deviations and known issues.
5. Risks (new, changed, closed).
6. Decisions required from the CEO.
7. Proposed scope of the next phase.
8. CEO decision: APPROVED / APPROVED WITH CONDITIONS / REJECTED, with date and conditions.

## 6. CEO Decisions by Phase

| Needed before | Decision |
|---|---|
| Phase 2 | Approve Phase 1; decide on TP-15 … TP-29 (may be deferred to Phase 4); broker and account type; demo account; host; calendar source |
| Phase 3 | AI provider account and key; model tier per agent; AI budget; news sources |
| Phase 4 | Account type or capital after the feasibility report; final TP-15 … TP-29 |
| Phase 6 | Remote access method; integration-test profile and second demo account |
| Phase 7 | Google account and Sheet; LINE Official Account and channel |
| Phase 8 | Off-site backup destination |
| Phase 9 | Forward-test criteria; `DEMO_MANUAL` or `DEMO_AUTO` |

## 7. After Phase 9 (Out of Scope)

Any consideration of live trading is a **separate project phase** requiring at least: a "Go" decision from Phase 9;
the multi-key arming procedure (SECURITY_POLICY §11.5); verification that the live account specification matches what
was tested; reduced initial risk; and professional legal and tax advice. No such work is authorised by this roadmap.
