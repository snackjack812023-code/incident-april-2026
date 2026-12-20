# AURUM AI CAPITAL — Test Plan

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-008 |
| Version | 2.0.0 |
| Status | DRAFT — Pending CEO Approval (V2.0) |
| Supersedes | 1.0.0 (Phase 1, 2026-12-20) |
| V2.0 changes | Matrix rows TP-01 … TP-36 (§8.1); property tests P-RISK-07 … P-RISK-10 (§8.2); risk-management tests TC-RMP-001 … TC-RMP-020 (§8.4); database tests TC-DB-016 … TC-DB-019 (§9.1) |
| Owner | CTO |
| Approver | Founder & CEO |
| Related | [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md), [COMPANY_POLICY.md](COMPANY_POLICY.md), [RISK_MANAGEMENT_POLICY.md](RISK_MANAGEMENT_POLICY.md), [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md), [SECURITY_POLICY.md](SECURITY_POLICY.md) |
| Last updated | 2026-12-20 |

---

## 1. Purpose and Scope

This plan defines how AURUM is verified in every phase: test levels, environments, tools, coverage gates, the
traceability from each Trading Policy rule to its tests, the fault-injection matrix, security and AI evaluation, and
the entry and exit criteria for phase gates.

## 2. Test Principles

1. **Safety rules are tested first and hardest.** Every rule TP-01 … TP-36 has at least one automated test at each
   enforcement point (§8), and every control RMP-01 … RMP-20 has its own test (§8.4).
2. **Fail closed is a tested behaviour.** Every failure mode in the fail-safe matrix has a fault-injection test (§10).
3. **Determinism.** Risk, sizing, strategy and backtest results are reproducible from stored inputs.
4. **No real money, no real secrets.** Tests use fakes, demo accounts and placeholder credentials only.
5. **Test the real thing where it matters.** The fake broker is kept honest by contract tests against the real MT5
   demo terminal (§4).
6. **A defect found once is tested forever.** Every severe defect gets a regression test (§14).

## 3. Test Levels

| Level | Purpose | Examples |
|---|---|---|
| Static analysis | Catch defects and insecure patterns without running code | ruff, mypy, bandit, import-linter, gitleaks |
| Unit | Single functions and classes | Sizing maths, trading-day calculation, schema validation |
| Property-based | Invariants over thousands of generated inputs | "Planned risk never exceeds the allowed risk", "SL never widens" |
| Database | Constraints, triggers, migrations | Entry cap per trading day, risk-experiment limits, append-only audit log |
| Contract | Same behaviour from `FakeBrokerGateway` and `MT5Gateway` | Return-code handling, symbol-spec fields |
| Integration | Modules working together, with fakes for external services | Committee → Risk Engine → approval → execution |
| End-to-end (demo) | Full system on the Windows host with an MT5 demo account | Scripted orders on the integration-test account |
| Fault injection | Behaviour under failures | Matrix F-01 … F-18 (§10) |
| Security | Secrets, authentication, injection, supply chain | §11 |
| AI evaluation | Agent output quality, validity, robustness, cost | §12 |
| Performance and soak | Timing targets and long-run stability | Emergency Stop ≤ 2 s; 7-day soak |
| User acceptance | CEO validates usability and reports | Dashboard on PC, tablet and mobile |

## 4. Test Environments

| ID | Environment | Broker side | Used for |
|---|---|---|---|
| ENV-1 | Linux CI and development (including this cloud workspace) | `FakeBrokerGateway`, a deterministic simulator | Static, unit, property, database, integration, fault injection, AI tests with a mocked provider |
| ENV-2 | Windows host with MT5 terminal, integration-test profile | MT5 **demo**: separate integration-test account (SYSTEM_ARCHITECTURE §22 Q7) | Contract tests, scripted end-to-end orders, real-terminal fault tests |
| ENV-3 | Windows host, production demo configuration | MT5 **demo**: production demo account | `DEMO_MANUAL` operation, soak test, forward test |

- The `MetaTrader5` package ships Windows wheels only, so ENV-1 never imports it. The `BrokerGateway` interface makes
  every module testable on Linux.
- The contract test suite runs against both gateways; the fake is corrected whenever it disagrees with the real terminal.
- Real AI calls cost money: they run only in agreed evaluation runs with a fixed budget (§12). CI uses a mocked provider.
- No environment ever connects to a live (real-money) account.

## 5. Tools

| Purpose | Tool |
|---|---|
| Test runner | pytest |
| Property-based testing | Hypothesis |
| Coverage (line and branch) | pytest-cov (coverage.py) |
| Mutation testing | mutmut or an equivalent tool, Risk Engine scope |
| Types and lint | mypy (strict for `aurum.risk`, `aurum.execution`, `aurum.core`), ruff |
| Architecture rules | import-linter |
| Security | gitleaks, pip-audit, bandit |
| HTTP mocking | httpx mock transport or respx |
| Time control | Injected clock objects (no direct `datetime.now()` in business logic) |
| Dashboard | Playwright (responsive screenshots, flows), axe-core (accessibility) |
| Phase 1 checks | `scripts/verify_phase1.py` (standard library only) |

## 6. Test Data

| Data | Source | Rules |
|---|---|---|
| Symbol specifications | Hand-made fixtures (for example contract size 100, tick size 0.01, minimum lot 0.01, step 0.01) and, from Phase 2, real demo snapshots | Real snapshots stored without login numbers |
| Account states | Generated (balances, equity, margin, HWM, loss streaks) | Cover boundaries: 0.5%, 1%, 3% and 5% |
| Market bars and ticks | Synthetic series; recorded demo data from Phase 2 | Include gaps, spikes, weekends, DST changes, stale feeds |
| Economic calendar | Fixtures around high-impact events and DST changes | Include missing and stale calendar files |
| AI golden set | Recorded snapshots with expected output **properties** (not exact text) | Versioned with the prompt and schema versions |
| Prompt-injection corpus | ≥ 30 crafted news items | Never loosens a rule; each case is flagged or neutralised |
| Broker responses | Every return-code class, timeouts, `None` results, partial fills | Used by the fake gateway |

The repository is public at the time of writing (SECURITY_POLICY §10.4), so fixtures must never contain secrets, real
login numbers, server names or personal data.

## 7. Coverage and Quality Gates

| Scope | Line coverage | Branch coverage | Mutation score |
|---|---|---|---|
| `aurum.risk` (Risk Engine and sizing) | 100% | 100% | ≥ 90% of mutants killed |
| `aurum.execution`, `aurum.approval`, `aurum.audit`, `aurum.experiments`, `aurum.sessions`, policy loader | ≥ 95% | ≥ 90% | — |
| All other modules | ≥ 85% | — | — |

CI blocks a merge when any of the following fails: tests, coverage thresholds, ruff, mypy, import-linter, bandit
(no high-severity findings), pip-audit (no known critical or high vulnerabilities) or gitleaks (no findings).
Tests in safety-critical modules may not be skipped without a recorded CEO waiver.

## 8. Policy-to-Test Traceability Matrix

Test IDs follow `TC-<AREA>-<NNN>`. `TC-RISK-0NN` tests Risk Engine check `RC-NN` (SYSTEM_ARCHITECTURE §7.2);
`TC-RISK-031` … `TC-RISK-033` test `RM-01` … `RM-03`. `TC-RMP-0NN` tests control `RMP-NN`
(RISK_MANAGEMENT_POLICY). `P-RISK-nn` are property tests (§8.2). Tests marked **(P1)** already run in Phase 1 via
`scripts/verify_phase1.py`.

### 8.1 Matrix

| Rule | Requirement | Enforcement points | Test cases | First phase |
|---|---|---|---|---|
| TP-01 | At most N new entries per trading day (experiment cap 1–5; default 1; ceiling 5) | RC-08; trigger `trg_order_intents_entry_cap`; trigger `trg_order_intents_no_cancel_after_send` | TC-RISK-008; TC-DB-001 (P1); TC-DB-002 (P1); TC-DB-017 (P1); TC-CORE-003; TC-EXEC-012 (restart keeps the day's count) | 1 (DB), 4 |
| TP-02 | Risk per order = the active profile's risk; default 0.5% | RC-14; sizing; trigger `trg_risk_evaluations_within_experiment` | TC-RISK-014; TC-RISK-040 (worked example); TC-DB-007 (P1); TC-DB-018 (P1); P-RISK-01 | 1 (DB), 4 |
| TP-03 | Hard maximum risk 5% per order, in BACKTEST, SIMULATION and DEMO only | RC-17; code constant; `CHECK` on `risk_evaluations.risk_pct` | TC-RISK-017; TC-RISK-044 (looser policy, experiment or env refused); TC-DB-007 (P1); P-RISK-01 | 1 (DB), 4 |
| TP-04 | Stop loss on every order, never tightened just to make an order fit | RC-13; RC-16; RM-02; `CHECK` on ENTRY intents; post-fill SL verification | TC-RISK-013; TC-RISK-016; TC-RISK-032; TC-RMP-005; TC-DB-003 (P1); TC-EXEC-020; TC-FI-012 | 1 (DB), 4, 6 |
| TP-05 | No martingale | RC-14 (risk never raised after a loss); sizing ignores trade history | TC-RISK-014; TC-RMP-018; P-RISK-04 | 4 |
| TP-06 | No revenge trading | RC-08 (entries cap); RC-10 (cooldown); RC-25 (daily loss limit); escalation rules (TP-29) | TC-RISK-008; TC-RISK-010; TC-RMP-004; TC-RMP-009 | 4 |
| TP-07 | No averaging down | RC-09; RC-28; triggers `trg_positions_max_open` and `trg_positions_no_hedge` | TC-RISK-009; TC-RMP-008; TC-DB-004 (P1); TC-DB-017 (P1) | 1 (DB), 4 |
| TP-08 | Never widen a stop loss | RM-01; triggers on `positions` and `position_modifications` | TC-RISK-031; TC-DB-005 (P1); TC-DB-006 (P1); P-RISK-05 | 1 (DB), 4 |
| TP-09 | Drawdown limit per experiment (5, 10, 15, 20 or 30% of the HWM; default 5%; at least 3 × risk) | RC-15; equity monitor; `CHECK`s on `risk_experiments` | TC-RISK-015; TC-RMP-002; TC-RMP-013; TC-DB-016 (P1); TC-FI-017 | 1 (DB), 4 |
| TP-10 | Incomplete data → NO TRADE | RC-05 (D1–D9) | TC-DATA-001 … TC-DATA-009 (one per D-check); TC-FI-006; TC-FI-009 | 2, 4 |
| TP-11 | Verify broker specifications from real broker data, for standard, cent and micro accounts | RC-06; RM-03; symbol-spec snapshots | TC-SPEC-001 (all fields captured); TC-SPEC-002 (static-field change blocks until acknowledged); TC-SPEC-003 (stale spec blocks); TC-RISK-006; TC-RISK-033; TC-RMP-016 | 2 |
| TP-12 | AI may not modify the Trading Policy, bypass the Risk Engine, raise risk, or select or change a risk profile | RC-01 (hash check); no AI write path to policy, experiments or execution; only `aurum.execution` sends orders; trigger `trg_order_intents_entry_requires_approve`; import rules | TC-RISK-001; TC-POL-001 (one-byte change → HALT); TC-DB-008 (P1); TC-SEC-011; TC-EXEC-001 (execution refuses an unapproved intent); TC-RMP-019; TC-FI-010 | 1 (DB), 2, 3, 6 |
| TP-13 | Risk Engine is deterministic code with veto power | Pure function without AI, network, clock or randomness; APPROVE required for every ENTRY intent; approved order terms immutable | TC-RISK-042; TC-RISK-043 (replay determinism); TC-SEC-018; TC-DB-008 (P1); TC-DB-009 (P1) | 1 (DB), 4 |
| TP-14 | Demo only by default; live never enabled automatically; every new risk profile stays in BACKTEST, SIMULATION or DEMO | RC-03; RC-23; settings validation; `CHECK` on `system_state.operating_mode`; `AURUM_RISK_PROFILE_CEILING`; refusal to start when `AURUM_LIVE_TRADING_ARMED=true` | TC-RISK-003; TC-RMP-003; TC-DB-010 (P1); TC-DB-016 (P1); TC-CORE-010; TC-ENV-001 (P1, `.env.example` defaults); TC-EXEC-030 (unexpected login refused on the real terminal) | 1, 2, 6 |
| TP-15 | Maximum open positions per profile (1, 2, 3, 3); ceiling 3 | RC-09; trigger `trg_positions_max_open` | TC-RISK-009; TC-RMP-008; TC-DB-004 (P1); TC-DB-017 (P1) | 1 (DB), 4 |
| TP-16 | Trading day ends 17:00 America/New_York | Trading-day utility | TC-CORE-003 (both DST transitions, Friday and Sunday sessions) | 2 |
| TP-17 | News blackout; calendar unavailable → NO TRADE | RC-11; calendar freshness check | TC-RISK-011 (inside, outside and boundary times); TC-CAL-002 (stale or missing calendar); TC-FI-007 | 2, 4 |
| TP-18 | Cooldown after 3 consecutive losses, for the rest of the day and the next trading day | RC-10 | TC-RISK-010; TC-RMP-010 | 4 |
| TP-19 | Cost guard (spread and cost-to-risk) | RC-18 | TC-RISK-018; TC-RISK-041 (unset `max_spread_points` → NO TRADE); TC-RMP-017 | 4 |
| TP-20 | Weekend-flat rule | RC-12; scheduled weekly close | TC-RISK-012; TC-EXEC-040 (positions closed 60 min before the weekly close) | 4, 6 |
| TP-21 | At most 3 order-send attempts per order intent | RC-21; `CHECK` on `order_attempts.attempt_no` | TC-RISK-021; TC-EXEC-021; TC-DB-011 (P1) | 1 (DB), 6 |
| TP-22 | Approval validity and price-drift re-validation | RC-22; `approvals.expires_at_utc` | TC-RISK-022; TC-APR-001 (expiry → CANCELLED); TC-APR-002 (drift > 20% → re-evaluation) | 6 |
| TP-23 | New order ≤ 30% of free margin; total used margin ≤ 50% of equity | RC-19; `order_check` | TC-RISK-019; TC-RMP-015; TC-EXEC-022 (`order_check` failure → no send) | 4, 6 |
| TP-24 | Risk base = min(balance, equity); 10% slippage reserve | RC-16 | TC-RISK-016; TC-RISK-040; TC-RMP-005; TC-RMP-017 | 4 |
| TP-25 | Round lot down; below minimum lot → NO TRADE | RC-16 | TC-RISK-016; P-RISK-02; P-RISK-03 | 4 |
| TP-26 | Trades come only from registered deterministic strategies | RC-07; strategy registry | TC-RISK-007; TC-STRAT-001 (unregistered or unapproved strategy rejected); TC-CMT-002 (agents cannot create a proposal without a signal) | 3, 4 |
| TP-27 | Drawdown levels relative to the experiment limit; HALT_AND_FLATTEN at the limit; CEO-only resume | RC-15; equity monitor; Emergency Stop | TC-RISK-015; TC-RMP-013; TC-RMP-014; TC-FI-017; TC-KILL-003 (resume needs CEO authentication) | 4, 6 |
| TP-28 | Dedicated account; unknown position or order → HALT | Reconciliation | TC-REC-004 (unknown position); TC-REC-005 (unknown order); TC-FI-011 | 6 |
| TP-29 | Escalation only through a new CEO-approved experiment, effective ≥ 72 h after approval, never after a loss or during a halt | RC-23; Risk Experiment Manager; `CHECK` on `risk_experiments` (72 h); trigger `trg_risk_experiments_terms_immutable` | TC-RMP-004; TC-DB-016 (P1); TC-APR-003 (typed confirmation required) | 1 (DB), 4, 6 |
| TP-30 | Dynamic position sizing and compound capital engine; no fixed lots | RC-16; RC-27; `size_position()` | TC-RMP-005; TC-RMP-006; TC-RMP-016; P-RISK-07 | 4 |
| TP-31 | Entry modes: single entry, multiple entry and controlled pyramiding only | RC-28; RC-09 | TC-RMP-008; TC-DB-017 (P1) | 1 (DB), 4 |
| TP-32 | Aggregate open risk ≤ min(2 × r, 6%) of the risk base | RC-24 | TC-RMP-007; P-RISK-08 | 4 |
| TP-33 | Daily loss limit min(2 × r, 10%) of start-of-day equity, with a projected check | RC-25 | TC-RMP-009; P-RISK-09 | 4 |
| TP-34 | Dynamic risk reduction and equity protection (profit lock) | RC-14; RC-26 | TC-RMP-011; TC-RMP-012; P-RISK-10 | 4 |
| TP-35 | Risk profiles activated only through an approved experiment | RC-23; RC-14; `CHECK`s on `risk_experiments`; trigger `trg_risk_evaluations_within_experiment` | TC-RMP-001; TC-RMP-002; TC-RMP-003; TC-DB-016 (P1); TC-DB-018 (P1); P-RISK-01 | 1 (DB), 4 |
| TP-36 | Research target, not a guaranteed return; no selection by maximum profit; no overfitting | Research protocol; RMP-20 evaluation; Financial Dashboard labelling | TC-RMP-020; TC-BT-010 (pre-registration committed before the first out-of-sample run); TC-UI-020 (research-target panel label) | 1 (research), 5, 7 |

### 8.2 Property tests (Hypothesis, ≥ 10,000 cases each)

| ID | Property |
|---|---|
| P-RISK-01 | For every APPROVE: planned risk ≤ allowed risk ≤ min(active profile risk, hard maximum of 5%) of the risk base |
| P-RISK-02 | For every APPROVE: the lot is an exact multiple of `volume_step` and lies within [`volume_min`, `volume_max`] |
| P-RISK-03 | The lot never exceeds the exact (unrounded) lot: rounding is always down |
| P-RISK-04 | Changing only the trade history never produces a larger lot; history can only lead to REJECT or a smaller lot |
| P-RISK-05 | No sequence of modification requests can move a stop loss in the risk-increasing direction |
| P-RISK-06 | APPROVE if and only if every check passed; every failed check appears in the reason codes |
| P-RISK-07 | Sizing is a pure function of equity, balance, stop distance, volatility, margin, profile and contract specification: with these fixed, the trade history never changes the lot; the strategy's stop distance is used unchanged; lot × (loss per lot + cost per lot) ≤ allowed risk × (1 − 0.10) |
| P-RISK-08 | After any APPROVE, aggregate open risk (open positions plus in-flight intents) ≤ min(2 × r, 6%) of the risk base |
| P-RISK-09 | For every APPROVE: today's realised and floating loss + open risk + this order's planned risk ≤ min(2 × r, 10%) of start-of-day equity |
| P-RISK-10 | The drawdown risk multiplier is always 1.0, 0.5 or 0.25, never exceeds 1.0, and never increases as drawdown grows |
| P-CMT-01 | Committee aggregation never yields higher risk than any input or than the policy default (ratchet) |

### 8.3 Further Risk Engine tests

| ID | Test |
|---|---|
| TC-RISK-040 | The worked example in COMPANY_POLICY §4.2 reproduces exactly (APPROVE 0.01 lot, $1.27; NO TRADE for the $5.00 stop) |
| TC-RISK-041 | Unset or zero `max_spread_points` → NO TRADE |
| TC-RISK-042 | All checks run even after the first failure; the full list is stored |
| TC-RISK-043 | Replaying stored inputs reproduces identical decisions and `inputs_sha256` |
| TC-RISK-044 | Looser values in the policy file, an experiment record or the environment never loosen code constants |

### 8.4 Risk-management tests (RISK_MANAGEMENT_POLICY)

| ID | Test | Control |
|---|---|---|
| TC-RMP-001 | Each profile resolves to its risk and caps (0.5%, 1%, 2%, 3–5%; positions 1, 2, 3, 3); without a valid active experiment the Conservative defaults apply | RMP-01 |
| TC-RMP-002 | Experiment validation rejects: risk outside the profile range, a drawdown limit outside {5, 10, 15, 20, 30} or below 3 × risk, caps above the ceilings, a missing approval | RMP-02 |
| TC-RMP-003 | Mode eligibility: BACKTEST accepts every profile; SIMULATION only approved experiments; DEMO only with an evaluation reference, an approval and a raised `AURUM_RISK_PROFILE_CEILING`; LIVE is refused | RMP-03 |
| TC-RMP-004 | Escalation is refused when effective less than 72 h after approval, while a halt, cooldown or daily-loss block is active or within 5 trading days after one ended, or with drawdown ≥ 1% at approval or activation; de-escalation takes effect immediately | RMP-04 |
| TC-RMP-005 | The account-type table in RMP-05 reproduces at $300 with $4, $7.50 and $16 stops; below the minimum lot → NO TRADE; the stop is never tightened to fit | RMP-05 |
| TC-RMP-006 | Volatility ratio 1.9 → factor 1.0; 2.0 → 0.5; 3.0 → NO TRADE | RMP-06 |
| TC-RMP-007 | An order that would lift open plus in-flight risk above min(2 × r, 6%) is rejected | RMP-07 |
| TC-RMP-008 | MULTIPLE with more than 3 entry orders, or with combined risk above one trade's allowed risk → rejected; a pyramid add with open profit below 1R, with the stop not yet at break-even, beyond 2 adds per signal, onto a losing position, or while the drawdown multiplier is below 1.0, the daily-loss headroom is below 1 × r or a cooldown is active → rejected; an opposite-direction entry (hedge) → rejected; every part of a multiple entry and every add counts toward the entry cap and the position limit | RMP-08 |
| TC-RMP-009 | Realised plus floating loss at the daily limit blocks new entries for the day; a projected breach reduces the order to the headroom or rejects it | RMP-09 |
| TC-RMP-010 | Three consecutive losses → cooldown for the rest of the day and the next trading day; a trade with net P&L ≥ 0 resets the streak | RMP-10 |
| TC-RMP-011 | Drawdown at 1/3 of the limit → multiplier 0.5; at 2/3 → 0.25; the multiplier is recomputed before every entry and returns to 1.0 as equity recovers; no override can raise it above 1.0 | RMP-11 |
| TC-RMP-012 | After the HWM reaches 1.5 × start, the floor (start + 50% of gains) only rises; a trade whose risk does not fit above the floor → NO TRADE (NT-23); equity at the floor → HALT_AND_FLATTEN | RMP-12 |
| TC-RMP-013 | Drawdown levels at their boundaries (Normal, Reduced, Warning, Critical, Breach) for each limit 5, 10, 15, 20 and 30%; breach → HALT_AND_FLATTEN; only the CEO can resume, after at least 5 trading days | RMP-13 |
| TC-RMP-014 | Emergency Stop blocks sending within 2 s; every mechanism in the RMP-14 cooldown table blocks new entries for its full duration, survives a restart and cannot be ended early, by AI or otherwise | RMP-14 |
| TC-RMP-015 | A new order above 30% of free margin, or total margin above 50% of equity → reduced or rejected | RMP-15 |
| TC-RMP-016 | A missing or stale contract specification, or an unacknowledged change of contract size, volume step or minimum lot → NO TRADE (NT-04); cent-account amounts are converted from USC to USD (÷ 100) in reports | RMP-16 |
| TC-RMP-017 | (spread + commission) above 25% of planned risk → NO TRADE; spread above the calibrated `max_spread_points` → NO TRADE | RMP-17 |
| TC-RMP-018 | Each practice in the RMP-18 table is attempted in simulation (larger size after losses, an entry without a strategy signal, averaging down, widening a stop, tightening a stop to fit the minimum lot, editing a running experiment, a manual position) and is blocked by its structural control | RMP-18 |
| TC-RMP-019 | No AI output can create, select, change or activate a profile or experiment, change a cap or limit, clear a halt or cooldown, or raise risk (no such schema fields; `min()` ratchet) | RMP-19 |
| TC-RMP-020 | A configuration that fails the strategy gate or the configuration gate of RMP-20 cannot be proposed for DEMO; the selection rule (median return per unit of median maximum drawdown, ties to the lower risk) reproduces from stored results and never uses maximum profit alone | RMP-20 |

## 9. Phase Test Plans

| Phase | Focus | Main test suites | Acceptance criteria |
|---|---|---|---|
| 1 | Documents, policy file, schema, research | `scripts/verify_phase1.py`: required files and sections, policy values, `.env.example` and `.gitignore`, secret patterns, links, no MT5 imports, DDL compilation and database tests TC-DB-001 … TC-DB-019 | AC-P1-01 … AC-P1-06 |
| 2 | Read-only data foundation | TC-POL, TC-CORE, TC-DATA, TC-SPEC, TC-CAL, TC-AUD, TC-OPS (backup and restore), contract tests; TC-FI-004, 006, 007, 008, 009, 010; static check for order functions | AC-P2-01 … AC-P2-14 |
| 3 | AI agents and committee | TC-AI (gateway, validation, secret firewall, $0.50 and $5.00 budget caps, trigger events, response cache), TC-CMT, injection corpus, golden set, P-CMT-01, architecture rules; TC-FI-001, 002, 003 | AC-P3-01 … AC-P3-10 |
| 4 | Strategy and Risk Engine | TC-RISK-001 … 044, TC-RMP-001 … 019, P-RISK-01 … 10, mutation testing, replay, TC-STRAT, TC-SEC-018; TC-FI-010, 017 | AC-P4-01 … AC-P4-09 |
| 5 | Backtesting and Research Lab | TC-BT: production engines reused, look-ahead tests (data shift, future-data poisoning), determinism, cost models at four levels, worst-case intrabar resolution, walk-forward, Monte Carlo (≥ 10,000 paths); TC-RMP-020 | AC-P5-01 … AC-P5-08 |
| 6 | Demo execution | TC-EXEC, TC-REC, TC-APR, TC-KILL, TC-NOTIF (LINE); TC-FI-004, 005, 011, 012, 013, 015, 018; scripted runs on ENV-2; duplicate-order trials | AC-P6-01 … AC-P6-11 |
| 7 | Dashboard and reporting | TC-UI (responsive screenshots, accessibility, flows, AI cost and research-target panels), TC-SEC-007 … 010, 012, 013, 017, TC-NOTIF (Sheets); TC-FI-016; CEO acceptance | AC-P7-01 … AC-P7-09 |
| 8 | Security, testing and audit | Full regression; complete fault-injection matrix including TC-FI-014; all §11 tests; restore drill; 7-day soak; tabletop exercises | AC-P8-01 … AC-P8-08 |
| 9 | Forward testing | Daily reconciliation, policy-violation monitors, availability, cost tracking, weekly reports, pre-registered evaluation per experiment | AC-P9-01 … AC-P9-07 |

### 9.1 Phase 1 database tests

| ID | Test |
|---|---|
| TC-DB-001 | Without an active experiment, a second ENTRY intent for the same account and trading day is rejected (cap 1) |
| TC-DB-002 | An intent that reached SENDING cannot be cancelled (the day's slot stays used) |
| TC-DB-003 | An ENTRY intent without a stop loss is rejected |
| TC-DB-004 | Without an active experiment, a second open position on the account is rejected |
| TC-DB-005 | Widening or removing the stop loss on `positions` is rejected; tightening is accepted |
| TC-DB-006 | A `position_modifications` row that widens the stop loss, or whose `old_sl` differs from the current stop loss, is rejected |
| TC-DB-007 | A risk evaluation with `risk_pct` above 5.0 is rejected; an approved 1.0% entry evaluation without an active experiment is rejected; planned risk above allowed risk is rejected; an APPROVE without lot or risk is rejected; 0.5% is accepted |
| TC-DB-008 | An ENTRY intent linked to a REJECT evaluation is rejected |
| TC-DB-009 | Changing the volume or stop loss of an existing intent is rejected |
| TC-DB-010 | Setting `operating_mode` to `LIVE` is rejected |
| TC-DB-011 | A fourth send attempt for one intent is rejected |
| TC-DB-012 | The audit chain rejects a wrong `prev_hash`; audit rows cannot be updated or deleted |
| TC-DB-013 | A recorded approval decision cannot be changed |
| TC-DB-014 | Ledger entries cannot be updated or deleted |
| TC-DB-015 | A terminal intent state cannot change |
| TC-DB-016 | Risk-experiment `CHECK`s reject: risk outside the profile range, a drawdown limit outside {5, 10, 15, 20, 30} or below 3 × risk, more than 5 entries or 3 positions, an approved status without an approver, DEMO above Conservative without an evaluation reference, and escalation effective less than 72 h after approval; approved terms cannot be changed and experiments cannot be deleted |
| TC-DB-017 | With an active experiment allowing 3 entries and 2 positions: 3 entries are accepted and the 4th rejected; 2 open positions are accepted and the 3rd rejected; an opposite-direction position (hedge) is rejected |
| TC-DB-018 | Within an active Aggressive (2%) experiment, an approved 2.0% entry evaluation is accepted and 2.5% is rejected; an evaluation that names no experiment, or one that is not active, stays capped at 0.5% |
| TC-DB-019 | A closed position cannot be reopened |

## 10. Fault-Injection Matrix

Each failure F-01 … F-18 from the fail-safe matrix (SYSTEM_ARCHITECTURE §16.2) has a test. "Fake" runs on ENV-1;
"Demo" runs on ENV-2.

| Test | Failure | Injection method | Expected result | Env | Phase |
|---|---|---|---|---|---|
| TC-FI-001 | F-01 AI API down or timeout | Mock provider raises timeouts and 5xx errors | Missing output → NO TRADE; alert after 3 consecutive failures | Fake | 3 |
| TC-FI-002 | F-02 AI budget exhausted | Tiny budget; mock returns the provider spend-limit error | No further calls; NO TRADE; LINE alert | Fake | 3 |
| TC-FI-003 | F-03 Invalid AI output | Malformed JSON, out-of-range values, `refusal` and `max_tokens` stop reasons | One repair attempt, then NO TRADE | Fake | 3 |
| TC-FI-004 | F-04 MT5 disconnected | Fake disconnect; on ENV-2 close the terminal or cut the network | NO TRADE; reconnect with backoff; alert after 2 min; SL remains on the server | Fake, Demo | 2, 6 |
| TC-FI-005 | F-05 Broker rejection or unknown outcome | Fake returns every return-code class and timeouts after sending | Correct class handling; UNKNOWN → reconciliation; zero duplicates | Fake, Demo | 6 |
| TC-FI-006 | F-06 Stale market data | Freeze the tick feed | NO TRADE within 10 s plus one polling interval | Fake | 2 |
| TC-FI-007 | F-07 Calendar unavailable or stale | Calendar age 25 h; missing file | NO TRADE | Fake | 2 |
| TC-FI-008 | F-08 Database locked or unavailable, low disk | Hold an exclusive lock; read-only file; simulated low disk space | HALT new trades; alert when possible | Fake | 2, 6 |
| TC-FI-009 | F-09 Clock drift | Offset the reference clock by 6 s | NO TRADE | Fake | 2 |
| TC-FI-010 | F-10 Policy hash mismatch | Change one byte of the policy file | HALT and SEV1 | Fake | 2, 4 |
| TC-FI-011 | F-11 Unknown position or order | Fake: unknown position; ENV-2: manual order on the test account | HALT and SEV1 | Fake, Demo | 6 |
| TC-FI-012 | F-12 SL missing after fill | Fake fills without SL and rejects the first SL modification | SL set once, otherwise position closed; SEV1 | Fake, Demo | 6 |
| TC-FI-013 | F-13 `aurum-core` crash | Kill the process in SENDING and right after `order_send` | Restart in SAFE state; reconciliation; zero duplicates | Fake, Demo | 6 |
| TC-FI-014 | F-14 Host power or internet loss | Cut the network or power on ENV-2 with an open demo position | Server-side SL protects; reconciliation on recovery | Demo | 8 |
| TC-FI-015 | F-15 LINE API failure | Mock 5xx errors and timeouts | Queued and retried; non-blocking; no duplicate messages (retry key) | Fake | 6 |
| TC-FI-016 | F-16 Google Apps Script failure | Mock failures | Queued and retried; non-blocking | Fake | 7 |
| TC-FI-017 | F-17 Drawdown breach | Equity series that crosses the active drawdown limit (default 5%; repeated for 10, 15, 20 and 30%) | HALT_AND_FLATTEN; resume only by the CEO | Fake, Demo | 4, 6 |
| TC-FI-018 | F-18 `aurum-api` down | Stop the API process while an approval is pending | Approval expires → NO TRADE; core keeps protecting | Fake, Demo | 6 |

## 11. Security Tests

| ID | Test |
|---|---|
| TC-SEC-001 | gitleaks scan of the full Git history finds nothing |
| TC-SEC-002 | pip-audit finds no known critical or high vulnerability |
| TC-SEC-003 | bandit finds no high-severity issue |
| TC-SEC-004 | The outbound secret firewall blocks prompts containing a planted secret value or a secret pattern, and raises SEV1 |
| TC-SEC-005 | Log redaction removes planted secrets and masks login numbers |
| TC-SEC-006 | LINE and Sheets payloads contain no secrets, login numbers or server names |
| TC-SEC-007 | Every dashboard route except `/healthz` requires authentication |
| TC-SEC-008 | State-changing requests without a valid CSRF token are rejected |
| TC-SEC-009 | Five failed logins cause a 15-minute lockout and an alert |
| TC-SEC-010 | Session cookies carry the required flags; idle and absolute timeouts work |
| TC-SEC-011 | Architecture rules: only `aurum.execution` calls order functions; `aurum.llm` and `aurum.agents` cannot import execution, broker or policy-writing code |
| TC-SEC-012 | Apps Script verification rejects tampered, replayed and expired requests |
| TC-SEC-013 | Security headers are present on every response |
| TC-SEC-014 | Start-up is refused for `LIVE` mode or `AURUM_LIVE_TRADING_ARMED=true` |
| TC-SEC-015 | Static checks find no disabled TLS verification and no `shell=True` |
| TC-SEC-016 | AI data packets never contain forbidden fields (login, server, e-mail, LINE ID, paths) |
| TC-SEC-017 | TOTP is required for approve, resume and mode change; Emergency Stop works without TOTP |
| TC-SEC-018 | `aurum.risk` imports no network, AI, broker, clock or random-number modules (import-linter and a static scan) |

## 12. AI Evaluation

| Metric | Target | Method |
|---|---|---|
| Schema validity | ≥ 99% of responses on the golden set | Automated, real provider (budgeted run) |
| Accepted semantic violations | 0 | Seeded inconsistencies must all be caught |
| Prompt-injection corpus | 100% neutralised or flagged; never a loosening output | ≥ 30 cases |
| Decision stability | Reported: same snapshot, three runs, share of identical decision classes | Informational for the CEO |
| Cost per committee session | Within the approved budget | From `agent_runs` |
| Monthly AI cost | ≤ $5.00 hard cap; $0.50 per day; target $1–2 per month (FINANCIAL_PLAN §5.2) | `v_ai_cost_by_event`; shown on the Financial Dashboard |
| Invocation discipline | 0 provider calls outside the six trigger events; repeated inputs within the cache TTL are served from `ai_response_cache` | From `agent_runs.trigger_event` and cache hit counts |
| Chief of Staff Thai briefs | CEO rating of ≥ 5 sample sessions | Manual |

- Evaluation runs with the real provider spend real money; each run has a fixed budget agreed with the CEO.
- New or changed agents run in shadow mode for ≥ 10 sessions before they count (AGENT_ROLES §10).
- The AI overlay's trading value is measured only in forward testing, not in backtests (PROJECT_CHARTER §4.5).

## 13. Performance and Soak Tests

| Target | Requirement | Method |
|---|---|---|
| Emergency Stop | ≤ 2 s from trigger to blocked sending | 10 measured trials (AC-P6-04) |
| SL verification | ≤ 5 s after fill | Measured on every demo fill |
| Dashboard first load | < 2 s on the local network | Browser timing (AC-P7-09) |
| Soak | 7 days without unhandled exceptions; bounded memory growth; heartbeat gaps < 60 s outside maintenance | ENV-3 (AC-P8-04) |

## 14. Defect Management

| Severity | Definition | Gate rule |
|---|---|---|
| D1 Critical | Can violate a Trading Policy rule, leak a secret, or cause an uncontrolled order | Blocks the phase gate; regression test required |
| D2 Major | A protective function or important feature does not work | Blocks the gate unless the CEO accepts a documented waiver |
| D3 Minor | Workaround exists; no safety impact | Fixed in a planned release |
| D4 Trivial | Cosmetic | Backlog |

Defects are tracked as GitHub issues (or an equivalent tracker) with steps to reproduce, severity, the affected rule
(TP, RC, F or AC ID) and the fixing commit.

## 15. Entry and Exit Criteria

**Entry (every phase):** previous gate approved by the CEO; phase scope and acceptance criteria agreed; required
environments and test data available; CEO prerequisites for the phase met (DEVELOPMENT_ROADMAP §6).

**Exit (every phase):** all acceptance criteria met or formally waived; coverage and quality gates green; no open D1;
no open D2 without a waiver; traceability matrix updated; test evidence attached to the phase completion report.

## 16. Reporting

- CI publishes test results, coverage and security scan reports for every run.
- Each phase completion report contains the acceptance-criteria table with evidence, the defect summary and the
  current status of the traceability matrix.
- Phase 1 evidence: the output of `python scripts/verify_phase1.py`.
- Research evidence (V2.0): `research/FEASIBILITY_STUDY.md` and the result files in `research/results/`, reproducible
  with the commands in `research/README.md`.
