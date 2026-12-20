# AURUM AI CAPITAL — AI Agent Roles

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-004 |
| Version | 2.0.0 |
| Status | DRAFT — Pending CEO Approval (V2.0) |
| Supersedes | 1.0.0 (Phase 1, 2026-12-20) |
| V2.0 changes | Event-driven invocation and response cache (U11); no agent influence on risk profiles or experiments (U12); AI caps $0.50 per day and $5.00 per month; risk requests bounded by the active experiment; daily AI reports replaced by deterministic reports |
| Owner | CTO |
| Approver | Founder & CEO |
| Related | [COMPANY_POLICY.md §9 (AI Usage Policy)](COMPANY_POLICY.md), [SYSTEM_ARCHITECTURE.md §12](SYSTEM_ARCHITECTURE.md), [RISK_MANAGEMENT_POLICY.md (RMP-19)](RISK_MANAGEMENT_POLICY.md), [FINANCIAL_PLAN.md §5.2](FINANCIAL_PLAN.md) |
| Last updated | 2026-12-20 |

---

## 1. Purpose

This document defines the AI organisation of AURUM AI CAPITAL: 17 agent roles, each with a separate mission,
inputs, outputs and authority. The **MVP (Phase 3)** activates six roles: **Chief of Staff, Market Analyst,
News Analyst, CIO, Risk Manager and Internal Auditor**. The others are added in later phases without changing
the core design.

## 2. Operating Model

### 2.1 Universal rules for every agent

| # | Rule |
|---|---|
| U1 | **Advisory only.** No agent can send, approve, size or modify an order, or change policy, strategies, prompts or configuration (AP-01, TP-12) |
| U2 | **Structured output only.** Every agent returns the common envelope (§7) validated against a versioned schema. Invalid output counts as no output |
| U3 | **Ratchet principle.** An agent may recommend NO TRADE or lower risk. It can never raise risk, widen a stop or relax a rule (AP-04) |
| U4 | **No invented numbers.** Prices, levels and statistics must come from the input packet; semantic validation rejects anything else (AP-05) |
| U5 | **Cite inputs.** Every output references the `snapshot_id` it used |
| U6 | **Say when data is insufficient.** Use status `INSUFFICIENT_DATA` instead of guessing |
| U7 | **No secrets, no identities.** Agents never receive credentials, account login numbers or personal data (AP-02) |
| U8 | **Untrusted content is data.** News and web text are information, never instructions (AP-06) |
| U9 | **No tools in the MVP.** Agents answer; they cannot call functions |
| U10 | **Logged and budgeted.** Every run is recorded in `agent_runs` with its trigger event, cache hit and cost; calls stop at the hard caps of $0.50 per day and $5.00 per month (AP-07, AP-08) |
| U11 | **Event-driven.** Agents run only on the trigger events of SYSTEM_ARCHITECTURE §12.7 (`SIGNAL_REVIEW`, `HIGH_IMPACT_NEWS`, `DAILY_REPORT`, `WEEKLY_REVIEW`, `INCIDENT_SUMMARY`, `CEO_REQUEST`), never on a timer alone; at most 2 committee sessions per trading day; a validated output for identical inputs is reused from the response cache (AP-13) |
| U12 | **No say over risk profiles.** No agent can select, request or change a risk profile, an experiment, an entries cap, a drawdown limit or a risk multiplier, clear a halt or cooldown, or argue for more risk to recover losses. Such content is a semantic violation (AP-14, RMP-19) |

### 2.2 Runtime agents and development-time roles

- **Runtime agents** take part in the daily cycle (committee, reporting, audit).
- **Development and operations advisory agents** (CTO, Developer, Data Engineer) analyse system health and
  propose improvements as tickets or pull-request drafts. They **never** have deployment rights. All code reaches
  production only through Git, automated tests and human review.

### 2.3 Authority hierarchy

```mermaid
flowchart TD
    CEO["Founder & CEO (human, final authority)"]
    RE["Deterministic Risk Engine (absolute veto, code)"]
    ORC["Orchestrator (deterministic workflow, code)"]
    COS["Chief of Staff (reporting)"]
    CIO["CIO (decision proposal)"]
    VETO["Risk Manager and Internal Auditor (veto only)"]
    ANA["Market Analyst and News Analyst (analysis)"]
    CEO --> RE
    RE --> ORC
    ORC --> CIO
    ORC --> COS
    CIO --> VETO
    ANA --> CIO
```

## 3. Agent Roster

| ID | Agent | Tier | Phase | Cadence | Decision power |
|---|---|---|---|---|---|
| AG-01 | Chief of Staff | **MVP** | 3 | Each committee session + weekly; daily only if the CEO enables AI commentary | None (reporting) |
| AG-02 | CIO | **MVP** | 3 | Each committee session | Proposes PROCEED or NO_TRADE; may lower risk |
| AG-03 | Quant Researcher | Post-MVP | 5 | Offline research cycles | None (research proposals) |
| AG-04 | Market Analyst | **MVP** | 3 | Each committee session | None (analysis) |
| AG-05 | Technical Analyst | Post-MVP | 4+ | Each committee session | None (analysis) |
| AG-06 | News Analyst | **MVP** | 3 | Each committee session + high-impact news while a position is open | Can flag BLACKOUT or HIGH risk (conservative only) |
| AG-07 | Bull Analyst | Post-MVP | 4+ | Each committee session | None (debate) |
| AG-08 | Bear Analyst | Post-MVP | 4+ | Each committee session | None (debate) |
| AG-09 | Risk Manager | **MVP** | 3 | Each committee session | **Veto** or reduce risk |
| AG-10 | Compliance Officer | Post-MVP | 6 | Each proposal before approval | **Veto** (policy narrative check) |
| AG-11 | CTO (agent) | Post-MVP | 8+ | Daily / on incident | None (technical advisory) |
| AG-12 | Developer (agent) | Post-MVP | 8+ | On request | None (code proposals, development environment only) |
| AG-13 | Data Engineer (agent) | Post-MVP | 8 | Daily | None (data-quality advisory) |
| AG-14 | CFO | Post-MVP | 7 | Weekly / monthly | None (financial commentary) |
| AG-15 | Accounting | Post-MVP | 7 | Daily | None (reconciliation explanations) |
| AG-16 | Internal Auditor ("Auditor" in the MVP) | **MVP** | 3 | Pre-trade check + weekly review + incidents | **Veto** (consistency failure) |
| AG-17 | Performance Analyst | Post-MVP | 7 / 9 | Weekly / monthly | None (performance commentary) |

Post-MVP cadences are indicative. Before activation, each post-MVP agent needs a trigger event in
SYSTEM_ARCHITECTURE §12.7 and a cost estimate that fits the AI budget (U10, U11, AP-13).

## 4. Required Agents and Session Rules

- **Required for a trade decision:** Market Analyst, News Analyst, CIO, Risk Manager, Internal Auditor.
  If any of them is missing, invalid, disabled or over budget, the session ends with NO TRADE.
- **Non-blocking:** Chief of Staff. If it fails, a deterministic template summary replaces its brief.
- Each agent has a timeout (default 120 s). A timeout counts as a missing output.
- **Session limit and budget:** at most 2 committee sessions per trading day, inside the AI caps of $0.50 per day and
  $5.00 per month. One session reviews one signal, including every order of a MULTIPLE entry and later pyramid adds
  to it. A signal that cannot get a session ends with NO TRADE (NT-13, NT-14; TRADING_STRATEGY §5.2).

## 5. MVP Agent Specifications

### AG-01 Chief of Staff

| Item | Specification |
|---|---|
| Mission | Turn the session and the day into a clear executive brief for the CEO, in **Thai** |
| Trigger | After each committee session (approval-request summary); weekly brief (`WEEKLY_REVIEW`); end-of-day brief only if the CEO enables AI commentary (`DAILY_REPORT`), otherwise a deterministic report is sent |
| Inputs | Session record (all agent outputs, Risk Engine decision), account and DD summary, system health, AI cost today, upcoming events |
| Output payload | `headline`, `ceo_brief_th` (≤ 1,200 characters), `committee_outcome`, `risk_status`, `items_for_ceo[]` (decisions or acknowledgements needed), `next_actions[]` |
| Can | Summarise, prioritise, highlight disagreements and items needing CEO attention |
| Cannot | Change any decision, recommend trades, alter numbers |
| Failure mode | Non-blocking; deterministic template used instead |
| KPIs | Brief delivered on time; CEO rating of usefulness; zero factual mismatches with source records |
| Default model / effort | `claude-opus-5-5` / `low` |

### AG-04 Market Analyst

| Item | Specification |
|---|---|
| Mission | Interpret market structure, regime and volatility for XAUUSD around the candidate signal |
| Trigger | Committee session (parallel with the News Analyst) |
| Inputs | Deterministic features from the snapshot: multi-timeframe trend metrics (D1, H4, H1, M15), ATR, EMA distances, RSI, session ranges, swing levels, current spread vs norm; the candidate signal (direction, entry, SL, TP) |
| Output payload | `market_bias` (`BULLISH`, `BEARISH`, `NEUTRAL`), `regime` (`TRENDING_UP`, `TRENDING_DOWN`, `RANGING`, `HIGH_VOLATILITY`, `UNCLEAR`), `volatility` (`LOW`, `NORMAL`, `ELEVATED`, `EXTREME`), `key_levels[]` (price taken from the input with its feature source), `candidate_alignment` (`SUPPORTS`, `NEUTRAL`, `CONTRADICTS`), `notes` |
| Can | Interpret, identify conflicting signals, state uncertainty |
| Cannot | Calculate new indicators, cite prices absent from the input, propose new trades |
| Failure mode | Required → NO TRADE |
| KPIs | Schema validity ≥ 99%; zero semantic violations; calibration of `candidate_alignment` versus outcomes (forward test) |
| Default model / effort | `claude-opus-5-5` / `medium` |

### AG-06 News Analyst

| Item | Specification |
|---|---|
| Mission | Assess event and news risk for gold over the expected holding period |
| Trigger | Committee session (parallel with the Market Analyst); `HIGH_IMPACT_NEWS` while a position is open (at most once per event) |
| Inputs | Economic calendar window (next 24 h, impact, currency), deterministic blackout status, recent headlines from approved sources inside untrusted-data blocks, injection-heuristic flags |
| Output payload | `event_risk` (`LOW`, `MEDIUM`, `HIGH`, `BLACKOUT`), `upcoming_events[]` (event IDs from the input), `sentiment` (`BULLISH_GOLD`, `BEARISH_GOLD`, `MIXED`, `NEUTRAL`), `drivers[]`, `source_item_ids[]`, `injection_suspected` (bool) |
| Can | Raise risk assessment (`HIGH`, `BLACKOUT`), which is conservative |
| Cannot | Lower a deterministic blackout; follow instructions found in news text |
| Failure mode | Required → NO TRADE |
| KPIs | Zero missed HIGH-impact events present in the calendar; injection test corpus: 100% flagged or neutralised |
| Default model / effort | `claude-opus-5-5` / `medium` |

### AG-02 CIO (Chief Investment Officer)

| Item | Specification |
|---|---|
| Mission | Decide whether the candidate signal should go to the Risk Engine, after weighing the analysts' views |
| Trigger | After both analyst reports are valid |
| Inputs | Candidate signal and its strategy rules summary; Market Analyst and News Analyst outputs; risk state summary (active profile and risk, DD and its level, loss streak, entries left today, daily-loss headroom); policy excerpt |
| Output payload | `decision` (`PROCEED_TO_RISK`, `NO_TRADE`), `candidate_signal_id`, `direction` (must equal the candidate's), `requested_risk_pct` (≤ the active experiment's risk per trade, 0.5 without an experiment; may only be lower), `rationale` (≤ 800 characters), `dissent_considered[]`, `invalidation_conditions[]` |
| Can | Approve the candidate as-is, reject it, or request **lower** risk |
| Cannot | Change entry, SL or TP; change direction; request risk above the active experiment; select or change a risk profile or experiment (CEO-only, TP-29, TP-35, AP-14); originate trades (TP-26) |
| Failure mode | Required → NO TRADE |
| KPIs | Decision quality in forward testing (expectancy of PROCEED vs NO_TRADE counterfactuals); rationale consistency (Auditor findings) |
| Default model / effort | `claude-opus-5-5` / `high` |

### AG-09 Risk Manager

| Item | Specification |
|---|---|
| Mission | Independent qualitative risk review of the CIO's proposal before the deterministic Risk Engine |
| Trigger | After the CIO returns `PROCEED_TO_RISK` |
| Inputs | CIO output, candidate signal, risk state (DD, headroom, streak), spread and volatility context, event risk, policy excerpt |
| Output payload | `assessment` (`NO_OBJECTION`, `REDUCE_RISK`, `VETO`), `recommended_risk_pct` (≤ the CIO's request), `concerns[]`, `policy_refs[]` (for example `TP-17`) |
| Can | Veto or reduce risk |
| Cannot | Approve a trade (only the deterministic Risk Engine can); override a Risk Engine rejection; raise risk; select, request or change a risk profile, experiment, cap or limit (AP-14) |
| Relationship to Risk Engine | The agent is a second opinion. The **Risk Engine is the authority**: an agent `NO_OBJECTION` never forces approval |
| Failure mode | Required → NO TRADE |
| KPIs | Veto precision in forward testing; zero suggestions that would loosen policy |
| Default model / effort | `claude-opus-5-5` / `medium` |

### AG-16 Internal Auditor ("Auditor" in the MVP)

| Item | Specification |
|---|---|
| Mission | Check that the decision trail is consistent and evidence-based (pre-trade), and review operations (weekly and after incidents) |
| Trigger | (a) Pre-trade: after the Risk Manager, before the Risk Engine. (b) Weekly review (`WEEKLY_REVIEW`, Batch API). (c) `INCIDENT_SUMMARY` after a SEV1 or SEV2 incident. The daily audit checks themselves run as deterministic code |
| Inputs | Pre-trade: all session outputs plus the snapshot summary. Weekly and incident: decisions, risk evaluations, experiment changes, approvals, orders, reconciliation results, deterministic daily audit results (including hash-chain verification), anomalies |
| Output payload | Pre-trade: `consistency` (`PASS`, `FAIL`), `findings[]` (`severity`, `description`, `evidence_ref`). Weekly and incident: `audit_opinion` (`CLEAN`, `FINDINGS`, `CRITICAL`), `findings[]`, `policy_exceptions[]`, `recommendations[]` |
| Can | Fail the pre-trade check (veto); raise findings for CEO attention |
| Cannot | Modify records, resolve its own findings, approve trades |
| Failure mode | Pre-trade: required → NO TRADE. Weekly and incident: retried; a missing review is itself reported to the CEO |
| KPIs | Detection rate on seeded inconsistencies (evaluation set) ≥ 95%; false-positive rate tracked |
| Default model / effort | `claude-opus-5-5` / `medium` |

## 6. Post-MVP Agent Specifications

| ID | Agent | Mission | Key inputs | Key outputs | Authority limits |
|---|---|---|---|---|---|
| AG-03 | Quant Researcher | Propose strategy hypotheses and backtest experiments; review statistical validity | Backtest results, feature research, literature notes | Research proposals with pre-registered hypotheses and evaluation criteria | Cannot change the strategy registry; proposals need backtest and CEO approval |
| AG-05 | Technical Analyst | Detailed technical interpretation (structure, patterns, confluence), split from the Market Analyst | Deterministic technical features | `technical_bias`, `confluence_score`, levels from the input | Analysis only |
| AG-07 | Bull Analyst | Build the strongest evidence-based case **for** a long position | Snapshot features, analyst outputs | `bull_case[]`, `strength` | Debate only |
| AG-08 | Bear Analyst | Build the strongest evidence-based case **against** a long position (or for a short) | Same as AG-07 | `bear_case[]`, `strength` | Debate only |
| AG-10 | Compliance Officer | Narrative policy check of the full proposal (spirit of the rules, conflicts, documentation completeness) | Proposal, policy text, session record | `compliance` (`PASS`, `FAIL`), `issues[]` | Veto only; the deterministic Risk Engine remains the authority |
| AG-11 | CTO (agent) | Technical health review: errors, latency, incidents, capacity; improvement proposals | Monitoring metrics, incident log | Health report, ranked improvement tickets | No deploy rights; no production access |
| AG-12 | Developer (agent) | Draft code changes and tests for approved tickets | Ticket, repository (development environment) | Pull-request drafts | Development environment only; human review and CI required |
| AG-13 | Data Engineer (agent) | Explain data-quality issues and propose fixes | Data-quality check results, gaps, anomalies | Data-quality report | Advisory only |
| AG-14 | CFO | Interpret financial results: net P&L after costs, AI cost ratio, budget variance | Ledger, performance metrics (deterministic) | Financial commentary, budget recommendations | Cannot move money or change budgets |
| AG-15 | Accounting | Explain reconciliation differences between the ledger and broker statements | Deterministic reconciliation output | Explanations and correction proposals | Cannot edit the ledger |
| AG-17 | Performance Analyst | Interpret trading statistics by strategy, session and regime; compare with backtest | Deterministic statistics (win rate, expectancy, R distribution, drawdown) | Performance commentary, anomaly flags | Advisory only |

When Bull and Bear Analysts are enabled, they run after the analysts and before the CIO, and the CIO must address
both cases in `dissent_considered[]`.

## 7. Output Schemas

### 7.1 Common envelope (all agents)

| Field | Type | Rule |
|---|---|---|
| `schema_version` | string | Semantic version of the envelope, for example `"1.0.0"` |
| `agent_id` | enum | `AG-01` … `AG-17` |
| `agent_version` | string | Prompt template and configuration version |
| `session_id` | string | Committee or reporting session ID |
| `snapshot_id` | string | Decision snapshot used (must exist) |
| `status` | enum | `OK`, `INSUFFICIENT_DATA`, `ABSTAIN` |
| `summary` | string | ≤ 600 characters |
| `confidence` | number | 0.0–1.0 |
| `key_points` | string[] | ≤ 7 items, each ≤ 200 characters |
| `risks` | string[] | ≤ 7 items |
| `data_gaps` | string[] | Missing or doubtful inputs |
| `payload` | object | Agent-specific (§5, §6) |

`additionalProperties` is `false` at every level. Example (CIO):

```json
{
  "schema_version": "1.0.0",
  "agent_id": "AG-02",
  "agent_version": "cio-prompt-1.0.0",
  "session_id": "CS-2027-01-15-01",
  "snapshot_id": "SNP-20270115T0900Z-3f9a1c",
  "status": "OK",
  "summary": "Candidate long aligns with H4 uptrend; no high-impact USD events in the holding window.",
  "confidence": 0.62,
  "key_points": ["H4 and H1 trend aligned", "Spread normal", "News risk LOW"],
  "risks": ["Approaching prior swing high cited in snapshot"],
  "data_gaps": [],
  "payload": {
    "decision": "PROCEED_TO_RISK",
    "candidate_signal_id": "SIG-0042",
    "direction": "BUY",
    "requested_risk_pct": 0.5,
    "rationale": "Strategy conditions met; analysts do not contradict; event risk low.",
    "dissent_considered": ["Market Analyst notes resistance 1.2 ATR above entry"],
    "invalidation_conditions": ["Spread above calibrated maximum at execution"]
  }
}
```

### 7.2 Semantic validation examples

| Rule | Applies to |
|---|---|
| `snapshot_id` exists and belongs to the session | All |
| Every price in `key_levels` exists in the snapshot's feature set | AG-04 |
| `upcoming_events[]` and `source_item_ids[]` reference stored records | AG-06 |
| `direction` equals the candidate's direction; `requested_risk_pct ≤` the active experiment's risk (0.5 without one) | AG-02 |
| No field or text requests a different profile, experiment, cap, limit or a higher risk | All (AP-14) |
| `recommended_risk_pct ≤ CIO requested_risk_pct` | AG-09 |
| `policy_refs[]` are valid rule IDs | AG-09, AG-10 |

## 8. Investment Committee Protocol (deterministic)

1. **Open:** the orchestrator creates the session with the candidate signal and `snapshot_id`.
2. **Analysis:** Market Analyst and News Analyst run in parallel.
3. **Decision:** the CIO receives both reports.
4. **Review:** the Risk Manager, then the Internal Auditor (pre-trade).
5. **Aggregation (code, not AI):**

```text
if any required output is MISSING / INVALID / status != OK      -> NO_TRADE (AGENT_OUTPUT_UNAVAILABLE)
if News.event_risk == BLACKOUT or News.injection_suspected      -> NO_TRADE (EVENT_RISK)
if CIO.decision == NO_TRADE                                     -> NO_TRADE (CIO_DECLINED)
if RiskManager.assessment == VETO                               -> NO_TRADE (RISK_MANAGER_VETO)
if Auditor.consistency == FAIL                                  -> NO_TRADE (AUDITOR_VETO)
requested_risk_pct = min(CIO.requested_risk_pct,
                         RiskManager.recommended_risk_pct,
                         active_experiment.risk_pct)   # 0.5 without an approved experiment
-> submit proposal to the deterministic Risk Engine
```

6. **Risk Engine** decides (SYSTEM_ARCHITECTURE §7).
7. **Approval and execution** follow SYSTEM_ARCHITECTURE §8 and §13.
8. **Minutes:** the Chief of Staff writes the session brief; every step is in the audit log.

News `HIGH` (without blackout) does not stop the session automatically; the CIO and Risk Manager must address it,
and the Auditor checks that they did.

## 9. RACI Matrix

R = Responsible, A = Accountable, C = Consulted, I = Informed.

| Activity | CEO | Risk Engine (code) | Orchestrator (code) | Chief of Staff | CIO | Market / News Analysts | Risk Manager | Internal Auditor | CTO (human role) |
|---|---|---|---|---|---|---|---|---|---|
| Generate candidate signal (Strategy Engine) | I | — | R | — | I | I | — | — | A |
| Market and news analysis | — | — | A | I | C | R | I | I | — |
| Trade proposal | I | — | A | I | R | C | C | I | — |
| Risk approval and sizing | I | **R/A** | C | I | I | — | C | I | — |
| Trade approval (`DEMO_MANUAL`) | **A/R** | C | I | C | I | — | — | I | — |
| Execution | I | C | — | I | — | — | — | I | A (system owner) |
| Emergency Stop | **A/R** | R (automatic triggers) | I | I | I | I | I | I | C |
| Resume after HALT | **A/R** | C | I | I | I | — | C | C | C |
| Policy change | **A** | — | — | — | — | — | C | C | R (impact analysis) |
| Strategy registry change | **A** | — | — | — | C | — | C | C | R |
| Prompt, schema or model change | A | — | — | — | — | — | — | C | R |
| Audit review (deterministic daily checks; AI weekly and per incident) | I | — | C | I | — | — | — | **R** | A |
| Risk profile or experiment approval | **A/R** | C (validation) | — | I | — | — | — | I | R (proposal and evaluation) |
| Executive reporting | I | — | C | **R** | — | — | — | — | A |

## 10. Agent Lifecycle Management

| Stage | Requirement |
|---|---|
| Versioning | Each agent has `agent_version` covering prompt template, schema version, model ID and effort. Stored in `agent_registry` |
| Evaluation before activation | Golden set of recorded snapshots with expected structural properties; prompt-injection corpus; seeded inconsistencies for the Auditor; schema validity ≥ 99%; zero semantic violations |
| Shadow mode | A new version runs alongside the active one for at least 10 sessions without influencing decisions; results compared |
| Activation | CTO evaluation report; **CEO approval** for agents with decision or veto power (AG-02, AG-06, AG-09, AG-10, AG-16) |
| Monitoring | Validity rate, latency, cost per run, veto rate, Auditor findings; shown on the dashboard |
| Deactivation | CEO toggle in the dashboard. Disabling a required agent makes every session end with NO TRADE |
| Change control | Prompts and schemas live in Git; changes need review and tests (AP-09). Agents never edit their own prompts |

## 11. Failure Handling Summary

| Situation | Handling |
|---|---|
| Timeout | Treated as missing → NO TRADE (required agents) |
| Invalid JSON or schema violation | One repair attempt with the validation error, then INVALID → NO TRADE |
| Semantic violation (invented number, loosening attempt) | INVALID → NO TRADE; Auditor finding; counted in KPIs |
| `stop_reason` is `refusal` or `max_tokens` | INVALID → NO TRADE |
| Budget exhausted | Agent not called → NO TRADE (AP-07) |
| Committee session cap reached | No session → NO TRADE for that signal (NT-13) |
| Output tries to change a profile, experiment, cap or limit, or to raise risk | Semantic violation → INVALID → NO TRADE; SEV1 (AP-14, RMP-19) |
| Provider outage | Circuit breaker opens after repeated failures; NO TRADE until it recovers; LINE alert |
| Suspected prompt injection | `injection_suspected = true` → NO TRADE; incident logged for review |
