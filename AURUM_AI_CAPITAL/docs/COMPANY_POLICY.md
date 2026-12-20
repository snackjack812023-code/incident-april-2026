# AURUM AI CAPITAL — Company Policy

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-002 |
| Version | 1.0.0 |
| Status | DRAFT — Pending CEO Approval |
| Owner | Founder & CEO (policy owner); CTO (author) |
| Approver | Founder & CEO |
| Machine-readable form | [`config/trading_policy.toml`](../config/trading_policy.toml) |
| Last updated | 2026-12-20 |

> **Precedence.** This policy overrides every other document, agent instruction, prompt and
> configuration. When two rules conflict, the **stricter** rule applies. AI agents may not edit,
> reinterpret or propose bypasses of this policy at runtime.

---

## 1. Purpose and Scope

This policy governs every trading-related decision made by AURUM AI CAPITAL's people, software and
AI agents, in every operating mode (SIMULATION, DEMO_MANUAL, DEMO_AUTO). It defines:

- the **CEO-mandated trading rules** (TP-01 to TP-14);
- the **deterministic operational definitions** that turn each rule into code;
- **CTO-proposed supplementary rules** (TP-15 to TP-29) awaiting CEO approval;
- AI usage, financial, data, change-management and incident rules.

## 2. Authority and Governance

### 2.1 Chain of authority

1. **Founder & CEO**: owns the policy and approves every change.
2. **Trading Policy** (this document plus `config/trading_policy.toml`, hash-verified).
3. **Deterministic Risk Engine**: applies the policy to every proposed order and has **absolute veto**.
4. **Human Approval Gateway**: the CEO approves or rejects Risk-Engine-approved trades in `DEMO_MANUAL`.
5. **AI Agents**: advisory only. They cannot approve, size, send or modify orders.

### 2.2 Limits on runtime authority

- **No one overrides a Risk Engine rejection for an individual trade, the CEO included.** The only way
  to change an outcome is a formal policy change (§12), and it applies to future trades only.
- The CEO may always make things **more conservative** at runtime: reject a trade, trigger the
  Emergency Stop, lower risk, or pause trading.

### 2.3 Configuration precedence ("stricter-only" layering)

| Layer | Example | Can it loosen a higher layer? |
|---|---|---|
| 1. Code constants in the Risk Engine | `HARD_MAX_RISK_PCT = 1.0`, SL required, DEMO-only | — (highest) |
| 2. Policy file (CEO-approved, hash-verified) | `default_risk_pct = 0.5` | No |
| 3. Environment configuration (`.env`) | `AI_DAILY_BUDGET_USD` | No, it can only tighten |
| 4. Agent output | CIO `requested_risk_pct` | No, it can only tighten |

The effective value of any limit is the **most conservative** value across all layers.

## 3. Trading Policy — CEO-Mandated Rules

| ID | Rule | Deterministic enforcement (summary) | On violation |
|---|---|---|---|
| **TP-01** | At most **1 trade per trading day** | Count of ENTRY order intents per account per trading day ≤ 1, checked in the Risk Engine and enforced by a database unique index | REJECT → NO TRADE |
| **TP-02** | Default risk **0.5%** per order | `risk_pct = min(requested, 0.5)` unless an elevated-risk approval exists (TP-29) | Size reduced to default |
| **TP-03** | Hard maximum risk **1%** per order | Code constant plus policy check: `planned_risk ≤ 1% × risk_base` | REJECT |
| **TP-04** | **Stop loss mandatory** on every order | Order request must contain a valid server-side SL; position verified after fill | REJECT, or close the position if no SL after fill |
| **TP-05** | **No martingale** | Lot size is a pure function of risk base, risk %, stop distance and broker specs; trade history cannot increase it | REJECT |
| **TP-06** | **No revenge trading** | TP-01, TP-18, TP-26 and TP-29 combined (§4.4) | REJECT / cooldown |
| **TP-07** | **No averaging down** | Max one open position (TP-15); no order may add to an existing position | REJECT |
| **TP-08** | **Never widen a stop loss** | Every SL modification must reduce risk (monotonic rule, §4.3); DB trigger as last line of defence | REJECT modification |
| **TP-09** | Max drawdown **5% from equity high-water mark** | Continuous equity monitoring plus projected-drawdown pre-trade check | HALT_AND_FLATTEN |
| **TP-10** | Incomplete data or excessive risk → **NO TRADE** | Data completeness checklist (§4.6) must fully pass | NO TRADE |
| **TP-11** | Verify contract size, tick value, volume step, minimum lot, spread, commission and margin from **real broker data** | Daily symbol-spec snapshot from MT5; broker-side calculations (§4.7) | NO TRADE |
| **TP-12** | AI may not modify the Trading Policy or send orders that bypass the Risk Engine | AI has no write path to policy or execution; policy hash verification | HALT + SEV1 incident |
| **TP-13** | Risk Engine is **deterministic code with veto power** | No AI or network calls inside the Risk Engine; same inputs always give the same output | — (design rule) |
| **TP-14** | **DEMO ONLY** by default; live trading is **never enabled automatically** | Execution refuses any account whose MT5 `trade_mode` is not DEMO; no live code path in Phases 1–9 | Refuse to start + SEV1 |

## 4. Operational Definitions and Enforcement

### 4.1 Trading day and trade count (TP-01, TP-16)

- **Trading day** = the 24-hour period ending at **17:00 America/New_York** (the standard FX and metals
  rollover, DST-aware). It usually matches the broker's D1 candle. Times are stored in UTC.
- **Trade** = one new position opened (an ENTRY). Stop-loss or take-profit exits, tightening
  modifications and closes are not new trades.
- The day's entry slot is used up as soon as an ENTRY order intent reaches the `SENDING` state, even if the
  broker later rejects it (fail-safe: a failed send never allows a second, different entry the same day).
- Retries of the **same** intent after retriable broker errors are limited by TP-21 and re-validated
  each time.

### 4.2 Risk calculation (TP-02, TP-03, TP-24, TP-25, TP-27, TP-29)

All money values use `Decimal`. Every rounding goes in the **safe direction**.

```text
risk_base       = min(balance, equity)                                  # TP-24
risk_pct        = min(requested_pct, default_pct)                        # TP-02
                  (or min(requested_pct, approved_elevated_pct, hard_max) with a valid TP-29 approval)
allowed_risk    = risk_base × risk_pct / 100
dd_floor        = equity_hwm × (1 − max_drawdown_pct / 100)              # TP-09 / TP-27
dd_headroom     = equity − dd_floor
allowed_risk    = min(allowed_risk, dd_headroom)                         # projected drawdown check
if allowed_risk ≤ 0                         → NO TRADE (DRAWDOWN_HEADROOM_EXHAUSTED)
sl_budget       = allowed_risk × (1 − slippage_buffer_pct / 100)         # TP-24 reserve
loss_per_lot    = |mt5.order_calc_profit(side, symbol, 1.0, entry_price, sl_price)|
cost_per_lot    = commission_round_turn_per_lot                          # verified (TP-11)
lot_raw         = sl_budget / (loss_per_lot + cost_per_lot)
lot             = floor(lot_raw / volume_step) × volume_step             # TP-25 round DOWN
if lot < volume_min                         → NO TRADE (MIN_LOT_EXCEEDS_RISK)   # never round up
if lot > volume_max                         → lot = largest step-aligned volume ≤ volume_max
planned_risk    = lot × (loss_per_lot + cost_per_lot)
assert planned_risk ≤ allowed_risk
assert planned_risk ≤ risk_base × HARD_MAX_RISK_PCT / 100                 # TP-03, code constant
```

- `entry_price` is the **executable** price (ask for BUY, bid for SELL) at evaluation time. The spread
  is therefore already part of the loss to the stop. Execution re-evaluates with a fresh tick (TP-22).
- `order_calc_profit` is the broker's own calculation, so currency conversion and contract details
  are handled by the broker terminal, not by our assumptions.

**Worked example** (illustrative broker specs: contract 100 oz, tick size 0.01, tick value $1.00 per lot,
volume min/step 0.01, commission $7.00 per lot round turn):

| Input | Value |
|---|---|
| Equity = balance | $300.00 → allowed risk 0.5% = $1.50; SL budget after 10% buffer = $1.35 |
| BUY at ask 4,000.00, SL 3,998.80 (distance $1.20) | loss per lot = $120.00; cost per lot = $7.00 |
| lot_raw = 1.35 / 127.00 = 0.0106 → **0.01 lot** | planned risk = 0.01 × 127.00 = **$1.27 ≤ $1.50 → APPROVE** |
| Same trade with SL 3,995.00 (distance $5.00) | lot_raw = 1.35 / 507.00 = 0.0027 → rounds down to 0.00 < 0.01 → **NO TRADE** |

### 4.3 Stop loss rules (TP-04, TP-08)

1. Every entry request carries a stop loss on the **correct side** (BUY: SL < entry; SELL: SL > entry)
   and at least `trade_stops_level` points away plus the current spread.
2. Stops are **server-side** (attached to the position at the broker). Virtual or client-side stops are
   forbidden: they fail when the PC, internet or MT5 terminal fails.
3. After a fill, the Execution Service confirms the position's SL within 5 seconds. If it is missing, it
   sets the SL once (`TRADE_ACTION_SLTP`). If that fails, it **closes the position immediately** and raises a
   SEV1 incident.
4. **Monotonic SL rule:** a modification is allowed only if it reduces risk:
   BUY → `new_sl ≥ current_sl`; SELL → `new_sl ≤ current_sl`. Removing an SL is always rejected.
   Take-profit changes are allowed because they do not increase the loss at the stop.
5. Modifications go through the Risk Engine (`validate_modification`). A database trigger rejects any
   recorded widening as a last line of defence.

### 4.4 Martingale, revenge trading, averaging down (TP-05, TP-06, TP-07)

| Behaviour | Deterministic definition | Controls |
|---|---|---|
| Martingale | Increasing size or risk after losses to recover them | The position-sizing function takes no trade-history input; risk % never rises after a loss (TP-29); property tests prove independence from history |
| Revenge trading | Trading to "win back" a recent loss, usually with bigger size or relaxed criteria | One trade per day (TP-01); cooldown after 3 consecutive losses (TP-18); no elevated risk after a loss (TP-29); entries only from approved strategy signals with fixed criteria (TP-26) |
| Averaging down | Adding to a losing position | Max one open position (TP-15); any entry while a position is open is rejected |

A "loss" is a closed trade with net P&L < 0 after commission and swap. A trade with net P&L ≥ 0 resets the streak.

### 4.5 Drawdown and circuit breakers (TP-09, TP-27)

- **Equity high-water mark (HWM)** = the highest equity observed, starting at the initial capital.
  Equity includes floating P&L (as the CEO specified "equity HWM"). It is sampled at least every
  60 seconds while the market is open and at every position close.
- **Drawdown (DD)** = (HWM − equity) / HWM.
- Capital flows recorded by the CEO adjust the HWM by the same amount (deposit +D, withdrawal −W) so
  they do not distort DD.

| Level | Condition | Automatic action |
|---|---|---|
| Normal | DD < 3% | Trading allowed within all other rules |
| Warning | 3% ≤ DD < 5% | LINE + dashboard alert; projected-DD check limits new risk to the remaining headroom |
| Breach | DD ≥ 5% | **HALT_AND_FLATTEN**: close open positions, block new entries, SEV1 incident |

**Post-breach procedure (proposed; requires CEO approval, see PROJECT_CHARTER §4.3):**

1. Internal Auditor report: what happened, policy compliance, data integrity.
2. Performance review: whether the drawdown is consistent with the strategy's tested distribution.
3. CEO decision recorded in `policy_versions` or `kill_switch_events`: stay halted, change strategy, or
   restart. A restart re-baselines the HWM to current equity, and the reason is recorded.
4. Minimum 5 trading days between a breach and a restart.

### 4.6 Data completeness (TP-10)

A trade decision requires **all** of the following. If any item fails, the result is NO TRADE with a reason code.

| # | Requirement | Threshold (policy file `[data_quality]`) |
|---|---|---|
| D1 | Account info fresh, `trade_mode = DEMO`, login equals `MT5_EXPECTED_LOGIN` | ≤ 60 s old |
| D2 | Symbol specification snapshot for today, all fields valid | ≤ 24 h old |
| D3 | Latest tick fresh, bid > 0, ask > bid | ≤ 10 s old |
| D4 | Bars for every strategy timeframe complete (no unexpected gaps), last closed bar present | ≤ 120 s after bar close |
| D5 | Economic calendar fetched and covering the next 24 h | fetched ≤ 24 h ago |
| D6 | Required agent outputs present and valid (schema and semantic checks) | — |
| D7 | Risk state (HWM, DD, daily counters, loss streak) loaded from the database | — |
| D8 | System clock drift versus a reference (NTP and MT5 server time) | ≤ 5 s |
| D9 | Commission configuration verified against broker data | — |

### 4.7 Broker specification verification (TP-11)

| Item | Source | Rule |
|---|---|---|
| Contract size, tick size, tick value (profit/loss), digits, point | `mt5.symbol_info()` | Snapshot daily; a change in any static field leads to NO TRADE until the CEO acknowledges it |
| Volume min, step, max | `mt5.symbol_info()` | Used for rounding (TP-25) |
| Stops level, freeze level, filling modes, trade mode | `mt5.symbol_info()` | Order must satisfy them; trade mode must allow full trading |
| Spread | Live tick (ask − bid) plus rolling statistics | `max_spread_points` must be calibrated in Phase 2 before trading (TP-19) |
| Loss at stop | `mt5.order_calc_profit()` | Used directly in sizing |
| Margin | `mt5.order_calc_margin()` | Must satisfy TP-23 |
| Commission | Broker's published schedule, cross-checked with `history_deals_get().commission` from demo deals | A mismatch leads to NO TRADE until the configuration is corrected |

### 4.8 AI limits (TP-12, TP-13)

- AI agents have **no write access** to the policy file, the strategy registry, the Risk Engine or the
  Execution Service. Their outputs are data that deterministic code reads selectively.
- The Risk Engine makes **no AI calls and no network calls**. It is a pure function of
  (proposal, account snapshot, symbol spec, market snapshot, risk state, policy).
- The policy file's SHA-256 must equal the CEO-approved hash at start-up and on every evaluation.
  A mismatch causes a HALT and a SEV1 incident.

### 4.9 Demo-only and live lock (TP-14)

- Execution starts only if `account_info().trade_mode == ACCOUNT_TRADE_MODE_DEMO` **and** the login
  matches `MT5_EXPECTED_LOGIN`. This is checked again before **every** order.
- `LIVE` is not an accepted operating mode in Phases 1–9. The future arming procedure is defined in
  SECURITY_POLICY §11.5 and needs a separate CEO decision after Phase 9.

## 5. CTO-Proposed Supplementary Rules (TP-15 to TP-29), pending CEO approval

These rules make the CEO-mandated rules enforceable or close safety gaps. The CEO may approve, amend or
reject each one. Defaults are in `[operational]` of the policy file.

| ID | Rule | Default | Rationale |
|---|---|---|---|
| TP-15 | Maximum open positions | 1 | Makes averaging down structurally impossible (TP-07) |
| TP-16 | Trading-day boundary | 17:00 America/New_York | Unambiguous, DST-aware, matches market convention |
| TP-17 | News blackout: no new entries from 30 min before to 30 min after HIGH-impact USD events; calendar unavailable → NO TRADE | ±30 min | Gold gaps and spikes around FOMC, CPI, NFP make stops unreliable |
| TP-18 | Cooldown after 3 consecutive losses: no entries for 1 full trading day; CEO notified | 3 / 1 day | Deterministic anti-revenge control |
| TP-19 | Cost guard: (spread + commission) ≤ 25% of planned risk; spread ≤ calibrated `max_spread_points` | 0.25 | Above this, costs consume any realistic edge |
| TP-20 | Weekend-flat: no new entries within 120 min before the weekly close; close all positions 60 min before it | 120 / 60 min | Weekend gaps can jump straight past stops |
| TP-21 | Max order-send attempts per day: 3, only after retriable broker errors, each re-validated | 3 | Stops runaway retry loops |
| TP-22 | Approval validity 15 min; if price drifts > 20% of SL distance, re-run the Risk Engine | 15 min / 20% | Stale approvals must not execute at a different risk |
| TP-23 | Required margin ≤ 30% of free margin | 30% | Prevents margin stress and stop-out cascades |
| TP-24 | Risk base = min(balance, equity); 10% of allowed risk reserved for slippage | — | Conservative sizing |
| TP-25 | Round lot down to volume step; below minimum lot → NO TRADE | DOWN | Never exceed risk by rounding up |
| TP-26 | Every trade must come from a registered, CEO-approved, versioned **deterministic strategy**; AI cannot originate trades | true | Backtestable, reproducible, resistant to manipulation |
| TP-27 | Drawdown warning at 3%; projected-DD check; HALT_AND_FLATTEN at 5%; only the CEO can resume | 3% / 5% | Graduated response; never breach by design |
| TP-28 | Dedicated account: no manual trades in the system's account; an unknown position or order triggers a HALT | true | Reconciliation integrity |
| TP-29 | Risk above 0.5% (up to the 1% hard max) needs explicit per-trade CEO approval and is never allowed after a losing trade | true | Turns "default vs hard max" into a governed, anti-martingale process |

## 6. NO TRADE Conditions (consolidated)

The system outputs **NO TRADE** and records the reason code when any of these is true:

| Code | Condition |
|---|---|
| NT-01 | Daily entry slot already used (TP-01) |
| NT-02 | A position is already open (TP-15) |
| NT-03 | Data completeness check failed (§4.6) |
| NT-04 | Symbol specification invalid, stale or changed without acknowledgement (TP-11) |
| NT-05 | Calculated lot below the broker minimum (TP-25) |
| NT-06 | Drawdown headroom exhausted or HALT active (TP-09, TP-27) |
| NT-07 | Inside a news blackout window, or calendar unavailable (TP-17) |
| NT-08 | Cooldown active (TP-18) |
| NT-09 | Spread or cost guard failed (TP-19) |
| NT-10 | Weekend window (TP-20) |
| NT-11 | Margin guard failed (TP-23) |
| NT-12 | No valid deterministic strategy signal (TP-26) |
| NT-13 | Any required agent output missing, invalid, or a veto from CIO, Risk Manager or Auditor |
| NT-14 | AI budget exhausted |
| NT-15 | Approval missing, rejected or expired; price drift beyond limit (TP-22) |
| NT-16 | Emergency Stop active |
| NT-17 | Account not DEMO, or login mismatch (TP-14) |
| NT-18 | Policy hash mismatch (TP-12) |
| NT-19 | Component health failure (MT5, database, clock, disk) |
| NT-20 | Unknown position or order detected in the account (TP-28) |

## 7. Operating Modes

| Mode | Broker orders | Human approval per trade | When used |
|---|---|---|---|
| `SIMULATION` | None (internal paper fills from live data) | No | Phases 3–5, and as a fallback |
| `DEMO_MANUAL` (**default**) | MT5 **demo** | **Yes**, CEO via dashboard | Phase 6 onward |
| `DEMO_AUTO` | MT5 **demo** | No (Risk Engine approval only) | Phase 9 forward testing, only after explicit CEO enablement |
| `LIVE` | — | — | **Not available** in Phases 1–9 |

Switching modes is a CEO action. It is audit-logged and allowed only while no position is open.

## 8. Emergency Stop Policy

- **Triggers:** CEO dashboard button; creation of the kill-switch file; automatic triggers (DD breach,
  SEV1 incident, policy hash mismatch, unknown position, repeated execution errors).
- **Effect (within 2 seconds):** block all new orders, cancel pending orders. Open positions are closed when
  the trigger is `HALT_AND_FLATTEN` (DD breach, SEV1) and otherwise remain protected by their server-side stops.
- **Independent backup:** disabling "Algo Trading" in the MT5 terminal blocks all Python order sending.
- **Resume:** only by the CEO, with a recorded reason, after the triggering condition is resolved.

## 9. AI Usage Policy

| ID | Rule |
|---|---|
| AP-01 | AI agents are **advisory**. They cannot execute, approve risk, size positions or change policy |
| AP-02 | Agents receive only curated data packets: never secrets, credentials, account login numbers or personal data |
| AP-03 | Agents return **structured output** validated against a versioned schema. Invalid output counts as no output → NO TRADE |
| AP-04 | **Ratchet principle:** agents may recommend NO TRADE or lower risk; they can never raise risk, widen a stop or relax a rule |
| AP-05 | Numbers come from deterministic code. Agents may not introduce prices or levels that are absent from their input (semantic validation) |
| AP-06 | External content (news, web text) is **untrusted data**, never instructions. Agents have no tools in the MVP |
| AP-07 | Daily and monthly AI budgets are enforced in code (ceilings in the policy file) **and** by a provider-side spend limit. Exhaustion → NO TRADE |
| AP-08 | Every prompt, output, model ID, token count and cost is logged and linked to the audit trail |
| AP-09 | Prompts, schemas and model settings are versioned and reviewed like code. Agents cannot modify their own prompts |
| AP-10 | AI provider and model selection per agent is a CEO-approved configuration |
| AP-11 | Agent statements shown to the CEO carry references to the data snapshot they used |
| AP-12 | AI never originates a trade (TP-26) |

## 10. Financial Management Policy

| ID | Rule |
|---|---|
| FP-01 | Demo P&L is reported separately and is **never** presented as real profit |
| FP-02 | All real operating costs (AI API, hosting, data, subscriptions) go into the ledger; net result = trading P&L − operating costs |
| FP-03 | The system never initiates deposits or withdrawals. Capital changes are recorded by the CEO, with an HWM adjustment |
| FP-04 | Daily reconciliation of database deals against MT5 deal history. Any discrepancy is an incident |
| FP-05 | Monthly financial report: deterministic numbers plus CFO agent commentary (when enabled) |
| FP-06 | AI cost ratio (AI cost ÷ gross trading P&L) is reported monthly |

## 11. Data and Record-Keeping Policy

| ID | Rule |
|---|---|
| DP-01 | All timestamps are stored in UTC (ISO-8601) and displayed in Asia/Bangkok for the CEO |
| DP-02 | The broker is the source of truth for positions and fills; the database for decisions, approvals and audit |
| DP-03 | The audit log is append-only and hash-chained, kept at least 5 years (confirm with an accountant against Thai record-keeping rules) |
| DP-04 | Daily database backups, with an encrypted off-site copy (destination to be decided by the CEO) |
| DP-05 | Third-party data is used under the provider's terms; licensed content is not redistributed |
| DP-06 | Data-quality check results are stored; a failed check blocks trading |
| DP-07 | Personal data (CEO LINE user ID, e-mail) is minimal and confidential |

## 12. Policy Change Management

1. **Request:** anyone, AI agents included (through a report), may suggest a change. No one edits the
   policy file without the steps below.
2. **Impact analysis (CTO):** affected rules, code, tests, and the risk impact.
3. **Review (Internal Auditor):** consistency with the mandated rules.
4. **CEO approval:** a signed record in `policy_versions` with the new version, the file's SHA-256 and the rationale.
5. **Release:** update `config/trading_policy.toml`, bump the version (SemVer), update `AURUM_POLICY_SHA256`, run the test suite.
6. **Cooling-off (proposed):** a change that **loosens** risk takes effect no earlier than 72 hours after approval
   and never while a HALT is active. This protects the company from decisions made under stress.

TP-01 to TP-14 can only be changed by the CEO, in writing. Code constants (§2.3) change only through
a reviewed code release.

## 13. Violations and Incidents

- Any detected policy violation (for example a position without SL, a second entry in one day, or an
  unknown order) is a **SEV1 incident**: automatic HALT, immediate CEO alert, root-cause analysis, and
  corrective action before resuming.
- Incident handling follows SECURITY_POLICY §15.
- Repeated SEV2 incidents (3 or more in 7 days) escalate to SEV1.

## 14. Glossary

| Term | Definition |
|---|---|
| R | The planned risk amount of a trade. Results are measured in multiples of R |
| Balance / Equity | Closed-trade account value / balance plus floating P&L |
| HWM | Equity high-water mark (§4.5) |
| Drawdown (DD) | Percentage decline of equity from the HWM |
| Risk base | min(balance, equity) |
| Lot / Volume | Order size in broker lots (XAUUSD typically 1 lot = 100 oz) |
| Contract size | Units of the asset per 1.00 lot |
| Tick size / tick value | Minimum price change / money value of one tick for 1.00 lot |
| Stops level / freeze level | Broker minimum distance for SL/TP / distance within which orders cannot be modified |
| Spread | Ask − bid |
| Slippage | Difference between the requested and the executed price |
| NO TRADE | A deliberate, logged decision not to open a position |
| Kill switch / Emergency Stop | Mechanism that blocks all new orders immediately |
| Trading day | Period ending 17:00 America/New_York (TP-16) |
