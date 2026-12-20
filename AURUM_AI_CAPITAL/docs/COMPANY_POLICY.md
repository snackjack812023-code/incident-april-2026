# AURUM AI CAPITAL — Company Policy

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-002 |
| Version | 2.0.0 |
| Status | DRAFT — Pending CEO Approval (V2.0) |
| Owner | Founder & CEO (policy owner); CTO (author) |
| Approver | Founder & CEO |
| Supersedes | 1.0.0 (draft, never approved) |
| Directive | CEO Directive V2.0 (2026-12-20): Multi-Risk Growth Research System |
| Machine-readable form | [`config/trading_policy.toml`](../config/trading_policy.toml) |
| Detailed risk controls | [RISK_MANAGEMENT_POLICY.md](RISK_MANAGEMENT_POLICY.md) (RMP-01 to RMP-20) |
| Last updated | 2026-12-20 |

> **Precedence.** This policy overrides every other document, agent instruction, prompt and
> configuration. When two rules conflict, the **stricter** rule applies. AI agents may not edit,
> reinterpret or propose bypasses of this policy at runtime.

> **V2.0 in one paragraph.** The company moves from one conservative configuration to a
> **multi-risk growth research system**: four risk profiles (0.5% to 5% per trade), 1 to 5 entries per
> day, dynamic position sizing with compounding, and drawdown limits from 5% to 30%, protected by a
> deterministic stack of daily loss limits, cooldowns, risk reduction and equity protection. Every
> profile above Conservative runs **only in BACKTEST, SIMULATION or DEMO** until it passes evaluation
> and a separate CEO approval. LIVE trading and any risk increase on real money remain prohibited.

### Changes from version 1.0.0

| Area | Version 1.0.0 | Version 2.0.0 |
|---|---|---|
| Entries per day (TP-01) | 1 | 1 to 5, set per approved experiment; default 1 |
| Risk per trade (TP-02, TP-03) | 0.5% default, 1% hard maximum | Profile value 0.5%, 1%, 2% or 3–5%; 5% hard maximum, research modes only |
| Drawdown limit (TP-09) | 5% | One of 5, 10, 15, 20, 30% per experiment; default 5%; ≥ 3 × risk per trade |
| Open positions (TP-15) | 1 | Per profile: 1, 2, 3, 3 |
| Elevated risk (TP-29) | Per-trade CEO approval | Escalation only through a new CEO-approved experiment, never after losses |
| New rules | — | TP-30 to TP-36: sizing and compounding, entry modes, aggregate risk, daily loss limit, risk reduction and equity protection, profiles, research target |
| AI budget (AP-07) | $1.00/day, $20.00/month | $0.50/day, $5.00/month; event-driven calls with caching (AP-13) |
| Operating modes | SIMULATION, DEMO_MANUAL, DEMO_AUTO | BACKTEST added; LIVE still does not exist |

---

## 1. Purpose and Scope

This policy governs every trading-related decision made by AURUM AI CAPITAL's people, software and
AI agents, in every operating mode (BACKTEST, SIMULATION, DEMO_MANUAL, DEMO_AUTO). It defines:

- the **CEO-mandated trading rules** (TP-01 to TP-14, and TP-30 to TP-36 from CEO Directive V2.0);
- the **deterministic operational definitions** that turn each rule into code;
- **CTO-proposed supplementary rules** (TP-15 to TP-29) awaiting CEO approval;
- AI usage, financial, data, change-management and incident rules.

The detailed risk controls (profiles, sizing, the protection stack and research selection rules) are
in [RISK_MANAGEMENT_POLICY.md](RISK_MANAGEMENT_POLICY.md). The strategy research framework is in
[TRADING_STRATEGY.md](TRADING_STRATEGY.md) and the financial targets in [FINANCIAL_PLAN.md](FINANCIAL_PLAN.md).

## 2. Authority and Governance

### 2.1 Chain of authority

1. **Founder & CEO**: owns the policy, approves every change and every SIMULATION or DEMO experiment.
2. **Trading Policy** (this document, RISK_MANAGEMENT_POLICY and `config/trading_policy.toml`, hash-verified).
3. **Deterministic Risk Engine**: applies the policy to every proposed order and has **absolute veto**.
4. **Human Approval Gateway**: the CEO approves or rejects Risk-Engine-approved trades in `DEMO_MANUAL`.
5. **AI Agents**: advisory only. They cannot approve, size, send or modify orders, and cannot choose a risk profile.

### 2.2 Limits on runtime authority

- **No one overrides a Risk Engine rejection for an individual trade, the CEO included.** The only way
  to change an outcome is a formal policy change (§12) or a new approved experiment inside the policy
  (TP-29), and either applies to future trades only.
- The CEO may always make things **more conservative** at runtime: reject a trade, trigger the
  Emergency Stop, lower risk, end an experiment, or pause trading.

### 2.3 Configuration precedence ("stricter-only" layering)

| Layer | Example | Can it loosen a higher layer? |
|---|---|---|
| 1. Code constants in the Risk Engine | `HARD_MAX_RISK_PCT = 5.0`, `MAX_ENTRIES_PER_DAY = 5`, `MAX_OPEN_POSITIONS = 3`, `MAX_DRAWDOWN_LIMIT_PCT = 30`, SL required, DEMO-only | — (highest) |
| 2. Policy file (CEO-approved, hash-verified) | Profile values, protection parameters | No |
| 3. Approved experiment record | Profile, risk value, entries cap, drawdown limit | No: it must sit inside layers 1 and 2 |
| 4. Environment configuration (`.env`) | `AI_DAILY_BUDGET_USD`, `AURUM_RISK_PROFILE_CEILING` | No, it can only tighten |
| 5. Agent output | CIO `requested_risk_pct` | No, it can only tighten |

The effective value of any limit is the **most conservative** value across all layers. The V2.0
ceilings apply to research modes only. If a LIVE mode is ever proposed (a separate CEO decision after
Phase 9), its limits must be defined from scratch and cannot inherit these values.

## 3. Trading Policy — CEO-Mandated Rules

### 3.1 Core rules (TP-01 to TP-14), V2.0 wording

| ID | Rule | Deterministic enforcement (summary) | On violation |
|---|---|---|---|
| **TP-01** | At most **N new entries per trading day**, N set by the approved experiment (1 to 5); default 1; ceiling 5 | Count of ENTRY order intents per account per trading day ≤ N, checked in the Risk Engine and enforced by a database trigger that reads the active experiment | REJECT → NO TRADE (NT-01) |
| **TP-02** | Risk per order = the **active profile's risk**; default Conservative **0.5%** | `r = min(requested, profile risk, ceilings) × multipliers`; no approved experiment → 0.5% | Size reduced |
| **TP-03** | Hard maximum risk **5%** per order, in BACKTEST, SIMULATION and DEMO only | Code constant plus policy check: `planned_risk ≤ 5% × risk_base`; database `CHECK` | REJECT |
| **TP-04** | **Stop loss mandatory** on every order, and **never tightened just to make an order fit** the position size | Order request must contain a valid server-side SL from the strategy; position verified after fill; the sizing engine cannot change the stop | REJECT, or close the position if no SL after fill |
| **TP-05** | **No martingale** | Lot size is a pure function of risk base, profile risk, stop distance and broker specs; trade history cannot increase it; profiles never change because of losses | REJECT |
| **TP-06** | **No revenge trading** | TP-18, TP-26, TP-29 and TP-33 combined (§4.4) | REJECT / cooldown |
| **TP-07** | **No averaging down**: no order may add to a losing position | Pyramid adds only onto winning positions with stops at break-even or better (TP-31); every other add is rejected | REJECT |
| **TP-08** | **Never widen a stop loss** | Every SL modification must reduce risk (monotonic rule, §4.3); DB trigger as last line of defence | REJECT modification |
| **TP-09** | Drawdown limit per experiment, chosen from **5%, 10%, 15%, 20% or 30%** of the equity high-water mark; default 5%; never below 3 × risk per trade | Continuous equity monitoring plus projected-drawdown pre-trade check | HALT_AND_FLATTEN |
| **TP-10** | Incomplete data or excessive risk → **NO TRADE** | Data completeness checklist (§4.6) must fully pass | NO TRADE |
| **TP-11** | Verify contract size, tick value, volume step, minimum lot, spread, commission and margin from **real broker data**, for Standard, Cent and Micro accounts | Daily symbol-spec snapshot from MT5; broker-side calculations (§4.7) | NO TRADE |
| **TP-12** | AI may not modify the Trading Policy, send orders that bypass the Risk Engine, **raise risk, or select or change a risk profile** to compensate for losses or for any other reason | AI has no write path to policy, experiments or execution; policy hash verification; ratchet on every agent field | HALT + SEV1 incident |
| **TP-13** | Risk Engine is **deterministic code with veto power** | No AI or network calls inside the Risk Engine; same inputs always give the same output | — (design rule) |
| **TP-14** | **DEMO ONLY** by default; live trading is **never enabled automatically**; every new risk profile stays in BACKTEST, SIMULATION or DEMO until it passes evaluation and a separate CEO approval; no risk increase on any real-money account | Execution refuses any account whose MT5 `trade_mode` is not DEMO; no live code path in Phases 1–9 | Refuse to start + SEV1 |

### 3.2 CEO Directive V2.0 rules (TP-30 to TP-36)

The obligations are the CEO's. Numeric values marked "proposed" are CTO defaults pending CEO approval.

| ID | Rule | Deterministic enforcement (summary) | On violation |
|---|---|---|---|
| **TP-30** | **Dynamic position sizing and compound capital engine**: no fixed lot sizes; the lot follows equity, stop loss, volatility, margin, risk profile and the broker's real contract specification for Standard, Cent and Micro accounts | `size_position()` (RISK_MANAGEMENT_POLICY RMP-05, RMP-06, RMP-16); volatility multiplier 0.5 at an ATR ratio ≥ 2.0 and NO TRADE at ≥ 3.0 (proposed) | REJECT |
| **TP-31** | **Entry modes**: single entry, multiple entry and controlled pyramiding only | Multiple entry: up to 3 orders per signal with combined risk ≤ one trade's risk; pyramiding: at most 2 adds, only to a position ≥ +1R whose stop is at break-even or better (proposed values; RMP-08) | REJECT (NT-26) |
| **TP-32** | **Aggregate open risk** is capped | Sum of risk to stop over open positions and in-flight intents ≤ min(2 × r, 6%) of the risk base (proposed; RMP-07) | Size reduced or REJECT (NT-22) |
| **TP-33** | **Daily loss limit** | Realised + floating loss from start-of-day equity ≤ min(2 × r, 10%) (proposed), with a projected check; when reached, new entries are blocked for the day (RMP-09) | Size reduced, NO TRADE (NT-21) |
| **TP-34** | **Dynamic risk reduction and equity protection** | Risk × 0.5 from 1/3 of the drawdown limit and × 0.25 from 2/3 (RMP-11); profit lock from 1.5 × starting equity at start + 50% of gains (RMP-12) (proposed values) | Automatic reduction; HALT_AND_FLATTEN at the lock floor (NT-23) |
| **TP-35** | **Risk profiles**: Conservative 0.5%, Balanced 1%, Aggressive 2%, Extreme Research 3–5% per trade, each activated only through an experiment record, with mode eligibility per RMP-03 | Experiment validator and `risk_experiments` table; maximum open positions 1, 2, 3, 3 (proposed) | NO TRADE (NT-25, NT-27) |
| **TP-36** | **Research target, not a guaranteed return**: $300 → $6,000 within 6 months is analysed for feasibility. Configurations are never selected by profit alone, strategies are never tuned to overfit, and the target never justifies a looser control | Pre-registered research protocol, out-of-sample and walk-forward tests, Monte Carlo ≥ 10,000 paths, selection rule RMP-20 | Research result rejected |

## 4. Operational Definitions and Enforcement

### 4.1 Trading day and trade count (TP-01, TP-16)

- **Trading day** = the 24-hour period ending at **17:00 America/New_York** (the standard FX and metals
  rollover, DST-aware). It usually matches the broker's D1 candle. Times are stored in UTC.
- **Entry** = one new ENTRY order intent. Each part of a multiple entry and each pyramid add is a
  separate entry and counts toward TP-01 and TP-15. Stop-loss or take-profit exits, tightening
  modifications and closes are not entries.
- An entry slot is used up as soon as its order intent reaches the `SENDING` state, even if the broker
  later rejects it (fail-safe: a failed send never frees a slot for a different entry).
- Retries of the **same** intent after retriable broker errors are limited by TP-21 and re-validated
  each time.
- The cap N comes from the active approved experiment. Without one, N = 1.

### 4.2 Risk calculation (TP-02, TP-03, TP-24, TP-25, TP-27, TP-30 to TP-34)

All money values use `Decimal`. Every rounding goes in the **safe direction**. The complete formula,
including every multiplier and headroom check, is RISK_MANAGEMENT_POLICY RMP-05. In short:

```text
risk_base       = min(balance, equity)                                    # TP-24
r_effective     = min(requested, profile risk, ceilings) × m_drawdown × m_volatility   # TP-02, TP-34, TP-30
allowed_risk    = risk_base × r_effective / 100
allowed_risk    = min(allowed_risk,
                      aggregate cap − open risk,                            # TP-32
                      daily loss limit − today's loss − open risk,          # TP-33
                      equity − drawdown floor − open risk,                  # TP-09 / TP-27 projected check
                      equity − profit-lock floor − open risk)               # TP-34 (when active)
if allowed_risk ≤ 0                         → NO TRADE (code of the binding limit)
sl_budget       = allowed_risk × (1 − slippage_buffer_pct / 100)           # TP-24 reserve
loss_per_lot    = |mt5.order_calc_profit(side, symbol, 1.0, entry_price, sl_price)|
cost_per_lot    = commission_round_turn_per_lot                            # verified (TP-11)
lot             = floor(sl_budget / (loss_per_lot + cost_per_lot) / volume_step) × volume_step   # TP-25
if lot < volume_min                         → NO TRADE (MIN_LOT_EXCEEDS_RISK)   # never round up, never tighten the SL
if lot > volume_max                         → lot = largest step-aligned volume ≤ volume_max
planned_risk    = lot × (loss_per_lot + cost_per_lot)
assert planned_risk ≤ allowed_risk
assert planned_risk ≤ risk_base × HARD_MAX_RISK_PCT / 100                   # TP-03, code constant (5%)
```

- `entry_price` is the **executable** price (ask for BUY, bid for SELL) at evaluation time. The spread
  is therefore already part of the loss to the stop. Execution re-evaluates with a fresh tick (TP-22).
- `order_calc_profit` is the broker's own calculation, so currency conversion (including USC on cent
  accounts) and contract details are handled by the broker terminal, not by our assumptions.

**Worked example: Conservative profile on a standard account** (illustrative broker specs: contract
100 oz, tick size 0.01, tick value $1.00 per lot, volume min/step 0.01, commission $7.00 per lot round
turn; no drawdown, no open positions):

| Input | Value |
|---|---|
| Equity = balance | $300.00 → allowed risk 0.5% = $1.50; SL budget after 10% buffer = $1.35 |
| BUY at ask 4,000.00, SL 3,998.80 (distance $1.20) | loss per lot = $120.00; cost per lot = $7.00 |
| lot_raw = 1.35 / 127.00 = 0.0106 → **0.01 lot** | planned risk = 0.01 × 127.00 = **$1.27 ≤ $1.50 → APPROVE** |
| Same trade with SL 3,995.00 (distance $5.00) | lot_raw = 1.35 / 507.00 = 0.0027 → rounds down to 0.00 < 0.01 → **NO TRADE**; the stop is **not** tightened to fit |

RISK_MANAGEMENT_POLICY RMP-05 shows why a cent or fine-step micro account is needed to apply the
profiles at $300.

### 4.3 Stop loss rules (TP-04, TP-08)

1. Every entry request carries a stop loss on the **correct side** (BUY: SL < entry; SELL: SL > entry)
   and at least `trade_stops_level` points away plus the current spread.
2. The **initial stop comes from the strategy signal**. The Risk Engine and the sizing engine never
   move it: if the minimum lot is too risky at that stop, the result is NO TRADE.
3. Stops are **server-side** (attached to the position at the broker). Virtual or client-side stops are
   forbidden: they fail when the PC, internet or MT5 terminal fails.
4. After a fill, the Execution Service confirms the position's SL within 5 seconds. If it is missing, it
   sets the SL once (`TRADE_ACTION_SLTP`). If that fails, it **closes the position immediately** and raises a
   SEV1 incident.
5. **Monotonic SL rule:** a modification of an open position is allowed only if it reduces risk:
   BUY → `new_sl ≥ current_sl`; SELL → `new_sl ≤ current_sl`. Removing an SL is always rejected.
   Take-profit changes are allowed because they do not increase the loss at the stop.
6. Modifications go through the Risk Engine (`validate_modification`). A database trigger rejects any
   recorded widening as a last line of defence.

### 4.4 Martingale, revenge trading, averaging down (TP-05, TP-06, TP-07)

| Behaviour | Deterministic definition | Controls |
|---|---|---|
| Martingale | Increasing size or risk after losses to recover them | The sizing function takes no trade-history input; compounding makes size smaller after losses; profiles change only through TP-29, never after losses; property tests prove independence from history |
| Revenge trading | Trading to "win back" a recent loss, usually with bigger size or relaxed criteria | Entries only from approved strategy signals with fixed criteria (TP-26); cooldown after 3 consecutive losses (TP-18); daily loss limit (TP-33); no escalation after losses (TP-29) |
| Averaging down | Adding to a losing position | Any add to a position with open loss is rejected; pyramid adds need open profit ≥ 1R and a stop at break-even or better (TP-31) |

A "loss" is a closed trade with net P&L < 0 after commission and swap. A trade with net P&L ≥ 0 resets the streak.

### 4.5 Drawdown and circuit breakers (TP-09, TP-27, TP-34)

- **Equity high-water mark (HWM)** = the highest equity observed, starting at the experiment's starting
  equity. Equity includes floating P&L. It is sampled at least every 60 seconds while the market is
  open and at every position close.
- **Drawdown (DD)** = (HWM − equity) / HWM. **L** = the experiment's drawdown limit (TP-09).
- Capital flows recorded by the CEO adjust the HWM by the same amount (deposit +D, withdrawal −W) so
  they do not distort DD.

| Level | Condition | Automatic action |
|---|---|---|
| Normal | DD < L/3 | Full profile risk |
| Reduced | L/3 ≤ DD < 0.6 L | Risk × 0.5 |
| Warning | 0.6 L ≤ DD < 2L/3 | Risk × 0.5; LINE + dashboard alert |
| Critical | 2L/3 ≤ DD < L | Risk × 0.25; alert repeated |
| Breach | DD ≥ L | **HALT_AND_FLATTEN**: close open positions, block new entries, SEV1 incident |

The profit lock (RMP-12) adds a second floor once equity has grown 50%: falling back to it also
triggers HALT_AND_FLATTEN.

**Post-breach procedure (proposed; requires CEO approval):**

1. Internal Auditor report: what happened, policy compliance, data integrity.
2. Performance review: whether the drawdown is consistent with the strategy's tested distribution.
3. CEO decision recorded in `policy_versions` or `kill_switch_events`: stay halted, change strategy, or
   restart. A restart is a new experiment with a re-baselined HWM, and the reason is recorded.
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
| D7 | Risk state (HWM, DD, daily counters, daily loss, open risk, loss streak, active experiment) loaded from the database | — |
| D8 | System clock drift versus a reference (NTP and MT5 server time) | ≤ 5 s |
| D9 | Commission configuration verified against broker data | — |

### 4.7 Broker specification verification (TP-11)

| Item | Source | Rule |
|---|---|---|
| Account type and currency (Standard, Cent in USC, Micro) | `mt5.account_info()` | Must match the experiment's account type; a mismatch leads to NO TRADE |
| Contract size, tick size, tick value (profit/loss), digits, point | `mt5.symbol_info()` | Snapshot daily; a change in any static field leads to NO TRADE until the CEO acknowledges it |
| Volume min, step, max | `mt5.symbol_info()` | Used for rounding (TP-25) |
| Stops level, freeze level, filling modes, trade mode | `mt5.symbol_info()` | Order must satisfy them; trade mode must allow full trading |
| Spread | Live tick (ask − bid) plus rolling statistics | `max_spread_points` must be calibrated in Phase 2 before trading (TP-19) |
| Loss at stop | `mt5.order_calc_profit()` | Used directly in sizing |
| Margin | `mt5.order_calc_margin()` | Must satisfy TP-23 |
| Commission | Broker's published schedule, cross-checked with `history_deals_get().commission` from demo deals | A mismatch leads to NO TRADE until the configuration is corrected |

### 4.8 AI limits (TP-12, TP-13)

- AI agents have **no write access** to the policy file, the experiment records, the strategy
  registry, the Risk Engine or the Execution Service. Their outputs are data that deterministic code
  reads selectively.
- AI agents cannot raise risk or choose, request or change a risk profile, an experiment, an entries
  cap or a drawdown limit (AP-04, AP-14).
- The Risk Engine makes **no AI calls and no network calls**. It is a pure function of
  (proposal, account snapshot, symbol spec, market snapshot, risk state, experiment, policy).
- The policy file's SHA-256 must equal the CEO-approved hash at start-up and on every evaluation.
  A mismatch causes a HALT and a SEV1 incident.

### 4.9 Demo-only and live lock (TP-14)

- Execution starts only if `account_info().trade_mode == ACCOUNT_TRADE_MODE_DEMO` **and** the login
  matches `MT5_EXPECTED_LOGIN`. This is checked again before **every** order.
- `LIVE` is not an accepted operating mode in Phases 1–9. The future arming procedure is defined in
  SECURITY_POLICY §11.5 and needs a separate CEO decision after Phase 9.
- Profiles above Conservative may reach DEMO only under RISK_MANAGEMENT_POLICY RMP-03. Nothing in V2.0
  allows a risk increase on a real-money account.

## 5. CTO-Proposed Supplementary Rules (TP-15 to TP-29), pending CEO approval

These rules make the CEO-mandated rules enforceable or close safety gaps. The CEO may approve, amend or
reject each one. Defaults are in the policy file.

| ID | Rule | Default | Rationale |
|---|---|---|---|
| TP-15 | Maximum open positions per profile; code-constant ceiling 3 | 1 / 2 / 3 / 3 | Bounds concurrent exposure; together with TP-07 and TP-31 prevents averaging down |
| TP-16 | Trading-day boundary | 17:00 America/New_York | Unambiguous, DST-aware, matches market convention |
| TP-17 | News blackout: no new entries from 30 min before to 30 min after HIGH-impact USD events; calendar unavailable → NO TRADE | ±30 min | Gold gaps and spikes around FOMC, CPI, NFP make stops unreliable |
| TP-18 | Cooldown after 3 consecutive losses: no entries for the rest of the trading day and the next full trading day; CEO notified | 3 / rest of day + 1 day | Deterministic anti-revenge control |
| TP-19 | Cost guard: (spread + commission) ≤ 25% of planned risk; spread ≤ calibrated `max_spread_points` | 0.25 | Above this, costs consume any realistic edge |
| TP-20 | Weekend-flat: no new entries within 120 min before the weekly close; close all positions 60 min before it | 120 / 60 min | Weekend gaps can jump straight past stops |
| TP-21 | Max order-send attempts per order intent: 3, only after retriable broker errors, each re-validated | 3 | Stops runaway retry loops |
| TP-22 | Approval validity 15 min; if price drifts > 20% of SL distance, re-run the Risk Engine | 15 min / 20% | Stale approvals must not execute at a different risk |
| TP-23 | Margin: a new order ≤ 30% of free margin; total used margin ≤ 50% of equity | 30% / 50% | Prevents margin stress and stop-out cascades |
| TP-24 | Risk base = min(balance, equity); 10% of allowed risk reserved for slippage | — | Conservative sizing |
| TP-25 | Round lot down to volume step; below minimum lot → NO TRADE | DOWN | Never exceed risk by rounding up |
| TP-26 | Every trade must come from a registered, CEO-approved, versioned **deterministic strategy**; AI cannot originate trades | true | Backtestable, reproducible, resistant to manipulation |
| TP-27 | Drawdown levels relative to the experiment limit: warning at 60% of the limit, projected-DD check, HALT_AND_FLATTEN at the limit; only the CEO can resume | 60% / 100% | Graduated response; never breach by design |
| TP-28 | Dedicated account: no manual trades in the system's account; an unknown position or order triggers a HALT | true | Reconciliation integrity |
| TP-29 | Escalation (riskier profile, higher risk, cap or drawdown limit) only through a new CEO-approved experiment, effective ≥ 72 h after approval, with drawdown < 1% at approval and activation, and never within 5 trading days after a halt, cooldown or daily-loss block | true | Turns profile changes into a governed, anti-martingale process |

## 6. NO TRADE Conditions (consolidated)

The system outputs **NO TRADE** and records the reason code when any of these is true:

| Code | Condition |
|---|---|
| NT-01 | Daily entry cap of the active experiment reached (TP-01) |
| NT-02 | Maximum open positions of the active profile reached (TP-15) |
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
| NT-21 | Daily loss limit reached or its headroom exhausted (TP-33) |
| NT-22 | Aggregate open-risk cap reached (TP-32) |
| NT-23 | Profit-lock headroom exhausted or profit-lock halt active (TP-34) |
| NT-24 | Volatility filter: ATR ratio ≥ 3.0 (TP-30) |
| NT-25 | No valid approved experiment for the requested profile, experiment expired or halted, or the mode is not eligible (TP-35) |
| NT-26 | Entry-mode rule failed: multiple-entry or pyramiding conditions not met (TP-31) |
| NT-27 | Experiment parameters incoherent (drawdown limit < 3 × risk) or above a ceiling (TP-03, TP-09) |

## 7. Operating Modes

| Mode | Broker orders | Human approval per trade | When used |
|---|---|---|---|
| `BACKTEST` | None (historical data, offline) | No | Research, from now on; every profile |
| `SIMULATION` | None (internal paper fills from live data) | No | Phases 3–5, and as a fallback |
| `DEMO_MANUAL` (**default**) | MT5 **demo** | **Yes**, CEO via dashboard | Phase 6 onward |
| `DEMO_AUTO` | MT5 **demo** | No (Risk Engine approval only) | Phase 9 forward testing, only after explicit CEO enablement |
| `LIVE` | — | — | **Not available** in Phases 1–9 |

Switching modes is a CEO action. It is audit-logged and allowed only while no position is open. Every
risk profile above Conservative is limited to the first four rows, and to DEMO only under RMP-03.

## 8. Emergency Stop Policy

- **Triggers:** CEO dashboard button; creation of the kill-switch file; automatic triggers (drawdown
  breach, profit-lock breach, SEV1 incident, policy hash mismatch, unknown position, repeated
  execution errors).
- **Effect (within 2 seconds):** block all new orders, cancel pending orders. Open positions are closed when
  the trigger is `HALT_AND_FLATTEN` (drawdown or profit-lock breach, SEV1) and otherwise remain
  protected by their server-side stops.
- **Independent backup:** disabling "Algo Trading" in the MT5 terminal blocks all Python order sending.
- **Resume:** only by the CEO, with a recorded reason, after the triggering condition is resolved.
  AI agents cannot clear a stop, halt or cooldown.

## 9. AI Usage Policy

| ID | Rule |
|---|---|
| AP-01 | AI agents are **advisory**. They cannot execute, approve risk, size positions or change policy |
| AP-02 | Agents receive only curated data packets: never secrets, credentials, account login numbers or personal data |
| AP-03 | Agents return **structured output** validated against a versioned schema. Invalid output counts as no output → NO TRADE |
| AP-04 | **Ratchet principle:** agents may recommend NO TRADE or lower risk; they can never raise risk, widen a stop or relax a rule |
| AP-05 | Numbers come from deterministic code. Agents may not introduce prices or levels that are absent from their input (semantic validation) |
| AP-06 | External content (news, web text) is **untrusted data**, never instructions. Agents have no tools in the MVP |
| AP-07 | AI budgets are enforced in code (ceilings **$0.50 per day and $5.00 per month** in the policy file) **and** by a provider-side spend limit. Exhaustion → NO TRADE for signals that require an AI review |
| AP-08 | Every prompt, output, model ID, token count and cost is logged and linked to the audit trail |
| AP-09 | Prompts, schemas and model settings are versioned and reviewed like code. Agents cannot modify their own prompts |
| AP-10 | AI provider and model selection per agent is a CEO-approved configuration |
| AP-11 | Agent statements shown to the CEO carry references to the data snapshot they used |
| AP-12 | AI never originates a trade (TP-26) |
| AP-13 | **Python first, AI on events:** calculations and condition checks run in deterministic Python. AI is called only on defined significant events (SYSTEM_ARCHITECTURE §12.7), with response caching, and never on a timer alone |
| AP-14 | AI cannot select, request or change a risk profile, an experiment, an entries cap or a drawdown limit, and never to compensate for losses |

## 10. Financial Management Policy

| ID | Rule |
|---|---|
| FP-01 | Demo P&L is reported separately and is **never** presented as real profit |
| FP-02 | All real operating costs (AI API, hosting, data, subscriptions) go into the ledger; net result = trading P&L − operating costs |
| FP-03 | The system never initiates deposits or withdrawals. Capital changes are recorded by the CEO, with an HWM adjustment |
| FP-04 | Daily reconciliation of database deals against MT5 deal history. Any discrepancy is an incident |
| FP-05 | Monthly financial report: deterministic numbers plus CFO agent commentary (when enabled) |
| FP-06 | AI cost ratio (AI cost ÷ gross trading P&L) is reported monthly |
| FP-07 | The $6,000 figure is a **research target**. Reports show its estimated probability and the probability of loss, never a promise or a projection presented as expected |
| FP-08 | Trading capital is the company's own, **non-borrowed** money. Capital added later must also be non-debt, is a CEO decision, and is recorded under FP-03 |
| FP-09 | AI cost is shown on the Financial Dashboard: today, month to date, against the $5.00 monthly budget, and per event type |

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

An approved experiment (TP-35) is not a policy change: it selects values inside the policy. Its
escalation rules are TP-29 and RISK_MANAGEMENT_POLICY RMP-04.

TP-01 to TP-14 and TP-30 to TP-36 can only be changed by the CEO, in writing. Code constants (§2.3)
change only through a reviewed code release.

## 13. Violations and Incidents

- Any detected policy violation (for example a position without SL, an entry beyond the daily cap, an
  add to a losing position, or an unknown order) is a **SEV1 incident**: automatic HALT, immediate CEO
  alert, root-cause analysis, and corrective action before resuming.
- Incident handling follows SECURITY_POLICY §15.
- Repeated SEV2 incidents (3 or more in 7 days) escalate to SEV1.

## 14. Glossary

| Term | Definition |
|---|---|
| R | The planned risk amount of a trade. Results are measured in multiples of R |
| r | Risk per trade of the active profile, in percent of the risk base |
| Balance / Equity | Closed-trade account value / balance plus floating P&L |
| HWM | Equity high-water mark (§4.5) |
| Drawdown (DD) | Percentage decline of equity from the HWM |
| Risk base | min(balance, equity) |
| Risk profile | Conservative 0.5%, Balanced 1%, Aggressive 2% or Extreme Research 3–5% risk per trade (TP-35) |
| Experiment | An approved record that activates one profile with one entries cap, one drawdown limit and one strategy version (RMP-02) |
| Aggregate open risk | Sum of the losses to the stops of all open positions and in-flight entries (TP-32) |
| Daily loss limit (DLL) | Maximum realised plus floating loss in one trading day (TP-33) |
| Profit lock | Equity floor that protects part of the gains once equity has grown 50% (TP-34) |
| Controlled pyramiding | Adding to a winning position under TP-31; never to a losing one |
| Compounding | Sizing from current equity, so position size follows equity up and down (TP-30) |
| Research target | The $300 → $6,000 in 6 months goal: a hypothesis to test, not a promise (TP-36) |
| Standard / Cent / Micro account | Broker account types that differ in contract size, volume step and account currency (RMP-16) |
| Lot / Volume | Order size in broker lots (XAUUSD typically 1 standard lot = 100 oz) |
| Contract size | Units of the asset per 1.00 lot |
| Tick size / tick value | Minimum price change / money value of one tick for 1.00 lot |
| Stops level / freeze level | Broker minimum distance for SL/TP / distance within which orders cannot be modified |
| Spread | Ask − bid |
| Slippage | Difference between the requested and the executed price |
| NO TRADE | A deliberate, logged decision not to open a position |
| Kill switch / Emergency Stop | Mechanism that blocks all new orders immediately |
| Trading day | Period ending 17:00 America/New_York (TP-16) |
