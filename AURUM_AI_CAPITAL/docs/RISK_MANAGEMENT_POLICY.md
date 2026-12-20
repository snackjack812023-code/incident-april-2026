# AURUM AI CAPITAL — Risk Management Policy

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-009 |
| Version | 1.0.0 |
| Status | DRAFT — Pending CEO Approval |
| Owner | Founder & CEO (policy owner); CTO and Quantitative Research Engineer (authors) |
| Approver | Founder & CEO |
| Implements | CEO Directive V2.0 (2026-12-20), items 2, 3 and 4 |
| Parent policy | [COMPANY_POLICY.md](COMPANY_POLICY.md) (TP-01 to TP-36) |
| Machine-readable form | [`config/trading_policy.toml`](../config/trading_policy.toml) sections `[risk_profiles]`, `[experiments]`, `[protection]`, `[sizing]`, `[entry_modes]` |
| Evidence | [research/FEASIBILITY_STUDY.md](../research/FEASIBILITY_STUDY.md) |
| Last updated | 2026-12-20 |

> **Scope lock.** Every risk profile above Conservative exists **only for BACKTEST, SIMULATION and
> DEMO** experiments, until it passes the evaluation criteria (RMP-20) and receives a separate CEO
> approval. LIVE trading and any risk increase on a real-money account are prohibited (TP-14).
> COMPANY_POLICY prevails over this document. When two rules conflict, the **stricter** rule applies.

---

## 1. Purpose and Scope

This policy turns the risk requirements of CEO Directive V2.0 into twenty deterministic controls,
**RMP-01 to RMP-20**, each traced to a Trading Policy rule (TP-xx) and to tests in
[TEST_PLAN.md](TEST_PLAN.md) §8.4. It covers:

- the four research risk profiles and the experiment record that activates one of them;
- dynamic position sizing and the compound capital engine (no fixed lot sizes);
- multi-trade operation (1 to 5 entries per day; single entry, multiple entry and controlled pyramiding);
- the protection stack: aggregate open risk, daily loss limit, consecutive-loss cooldown, dynamic risk
  reduction, equity protection, drawdown limits and the Emergency Stop;
- cost, margin and contract-specification controls for Standard, Cent and Micro accounts;
- prohibited practices, AI restrictions and the rules for selecting a configuration from research.

The research target of growing **$300 to $6,000 within 6 months** is a research target, not a
guaranteed return and not an obligation. No control in this policy may be loosened to pursue it (TP-36).

## 2. Principles

1. **Survival first.** No single trade, day, data fault or software fault may end an experiment.
2. **Deterministic controls.** Every control is a pure function inside the Risk Engine (TP-13). The
   same inputs always produce the same decision.
3. **Stricter-only layering.** Code constants > approved policy file > `.env` > agent output. Lower
   layers can only tighten (COMPANY_POLICY §2.3).
4. **Losses never raise risk.** No control increases risk because of a loss. Risk rises only through a
   new CEO-approved experiment, never as a response to losses (RMP-04).
5. **Size follows equity in both directions.** Compounding on current equity makes positions smaller
   after losses and larger after gains: anti-martingale by construction (RMP-05).
6. **No trade beats a forced trade.** If the correct stop needs a lot below the broker minimum, the
   answer is NO TRADE. The stop is never tightened and the lot is never rounded up to make a trade fit
   (TP-04, TP-25).
7. **Evidence before exposure.** A profile reaches DEMO only after its strategy passes the research
   criteria on broker data (RMP-03, RMP-20).

## 3. Risk Profiles and Experiments (RMP-01 to RMP-04)

### RMP-01 Risk profile definitions (TP-35)

Risk per trade is the CEO's mandate. The other columns are CTO-proposed defaults that follow
from it, pending CEO approval.

| Profile | Risk per trade (r) | Max open positions | Aggregate open-risk cap (TP-32) | Daily loss limit (TP-33) | Minimum drawdown limit (3 × r) | Default entries/day cap |
|---|---|---|---|---|---|---|
| Conservative | 0.5% | 1 | 1.0% (0.5% in practice: one position) | 1.0% | 1.5% → any TP-09 level | 1 |
| Balanced | 1.0% | 2 | 2.0% | 2.0% | 3% → any TP-09 level | 2 |
| Aggressive | 2.0% | 3 | 4.0% | 4.0% | 6% → 10%, 15%, 20% or 30% | 3 |
| Extreme Research | 3.0% to 5.0%, one fixed value per experiment | 3 | 6.0% | 6.0% to 10.0% | 9% to 15% → 10% (r = 3%) or 15%, 20%, 30% | 3 |

- Percentages are of the **risk base** = min(balance, equity) (TP-24).
- The hard ceilings are code constants: 5% risk per trade, 5 entries per day, 3 open positions, 6%
  aggregate open risk, 10% daily loss limit, 30% drawdown limit.
- With **no active approved experiment**, the system runs the Conservative defaults: 0.5% risk,
  1 entry per day, 1 open position, 5% drawdown limit. These equal the V1.0 rules.

### RMP-02 Experiment record (TP-35)

A profile is used only through an **experiment record** stored in the database (`risk_experiments`,
DATABASE_SCHEMA §4.6). It contains: experiment ID, profile, risk per trade, entries-per-day cap (1–5),
drawdown limit (5, 10, 15, 20 or 30%), entry mode, strategy ID and version, operating mode, account
type, start and end dates, the pre-registration reference and, for SIMULATION and DEMO, the CEO
approval.

The record is validated when it is created and before every evaluation:

| Check | Rule |
|---|---|
| Risk range | Inside the profile's range and ≤ 5% |
| Entries cap | Integer 1 to 5 |
| Drawdown limit | One of the TP-09 levels and ≥ 3 × risk per trade (coherence) |
| Positions | ≤ the profile's maximum and ≤ 3 |
| Mode eligibility | RMP-03 |
| Immutability | Approved parameters never change. A change means a new experiment (RMP-04) |
| Validity | Expired, revoked or halted experiments cannot authorise trades (NT-25) |

### RMP-03 Mode eligibility (TP-14, TP-35)

| Mode | Profiles allowed | Conditions |
|---|---|---|
| BACKTEST | All | Pre-registered protocol (RMP-20); offline, no broker connection |
| SIMULATION | All | CEO-approved experiment record; paper fills from live data, no broker orders |
| DEMO_MANUAL / DEMO_AUTO | Conservative by default; others only with all three conditions | (1) Phase 5 evaluation report for that strategy and profile passes RMP-20; (2) CEO-approved experiment record; (3) the CEO raises `AURUM_RISK_PROFILE_CEILING` to that profile. DEMO starts in Phase 6 at the earliest |
| LIVE | None | Prohibited. No code path exists (TP-14) |

### RMP-04 Escalation, de-escalation and cooling-off (TP-12, TP-29)

- **Escalation** means a riskier profile, a higher risk value, a higher entries cap or a higher
  drawdown limit. It happens only through a new experiment approved by the CEO, and it:
  - takes effect no earlier than **72 hours** after approval;
  - requires drawdown below 1% from the equity high-water mark at approval **and** at activation, so an
    escalation can never be a response to unrecovered losses;
  - is blocked while a HALT, cooldown or daily-loss block is active, and for 5 trading days after any
    of them ended.
- **De-escalation** (a lower profile, lower risk, lower caps, a tighter limit, or pausing) is always
  allowed, takes effect immediately and can be done by the CEO at any time. The Risk Engine applies
  the automatic reductions of RMP-06, RMP-09 to RMP-13 without approval.
- **AI agents** can never select, request or change a profile, an experiment, a cap or a limit. They
  may recommend NO TRADE or lower risk only (AP-04, AP-14).

## 4. Position Sizing and the Compound Capital Engine (RMP-05, RMP-06)

### RMP-05 Dynamic position sizing (TP-04, TP-24, TP-25, TP-30)

There is **no fixed lot size** anywhere in the system (TP-30). Every lot is computed at evaluation
time from equity, stop distance, volatility, margin, the active profile and the broker's real contract
specification. All money values use `Decimal`; every rounding goes in the safe direction.

```text
risk_base      = min(balance, equity)                                        # TP-24
r_profile      = experiment.risk_pct  (0.5 when no approved experiment)      # TP-02, TP-35
r_ceiling      = min(5.0, profile ceiling of AURUM_RISK_PROFILE_CEILING)     # TP-03, stricter-only
m_dd           = 1.0 | 0.5 | 0.25  from drawdown / limit                     # RMP-11
m_vol          = 1.0 | 0.5         from the volatility ratio (≥ 3.0 → NO TRADE)  # RMP-06
r_effective    = min(r_profile, r_ceiling, requested) × m_dd × m_vol
allowed_risk   = risk_base × r_effective / 100

open_risk      = Σ max(0, loss to current SL + exit costs)  over open positions and in-flight intents
allowed_risk   = min(allowed_risk, aggregate_cap × risk_base − open_risk)              # RMP-07
allowed_risk   = min(allowed_risk, daily_loss_limit − (sod_equity − equity) − open_risk)  # RMP-09
allowed_risk   = min(allowed_risk, equity − dd_floor − open_risk)                      # RMP-13
allowed_risk   = min(allowed_risk, equity − profit_lock_floor − open_risk)             # RMP-12 (when active)
if allowed_risk ≤ 0                              → NO TRADE (reason code of the binding limit)

sl_budget      = allowed_risk × (1 − 0.10)                                   # TP-24 slippage reserve
loss_per_lot   = |order_calc_profit(side, symbol, 1.0, entry_price, sl_price)|   # broker calculation
cost_per_lot   = commission_round_turn_per_lot                               # verified (TP-11)
lot            = floor(sl_budget / (loss_per_lot + cost_per_lot) / volume_step) × volume_step   # TP-25
if lot < volume_min                              → NO TRADE (NT-05)  # never round up, never tighten the SL
margin checks  (RMP-15); cost-to-risk check (RMP-17)
planned_risk   = lot × (loss_per_lot + cost_per_lot)
assert planned_risk ≤ allowed_risk ≤ risk_base × 5% / 100                    # code constant
```

**Compounding.** The risk base is read fresh at every evaluation. Position size therefore grows
with equity after gains and shrinks after losses. The sizing function takes **no trade-history
input**. Property tests prove that the lot never depends on previous results except through equity
(P-RISK-07).

**Stop distance belongs to the strategy.** The strategy sets the stop from market structure and
volatility. The sizing engine may reduce the lot, never move the stop. If the correct stop makes the
minimum lot too risky, the result is NO TRADE (CEO Directive V2.0 item 2).

**Worked example: minimum tradable risk at $300 equity.** One minimum lot plus a $0.30/oz round-trip
cost, as a percentage of $300. The contract figures below are **illustrative assumptions** that must
be replaced by the selected broker's MT5 specification (RMP-16):

| Account type (assumed minimum position) | Stop $4 (M5-scale) | Stop $7.50 (M15-scale) | Stop $16 (H1-scale) |
|---|---|---|---|
| Standard (0.01 lot = 1 oz) | 1.43% → Aggressive and Extreme only | 2.60% → Extreme only | 5.43% → **NO TRADE for every profile** |
| Micro (assumed 0.1 oz) | 0.14% → all profiles | 0.26% → all profiles | 0.54% → Balanced and above |
| Cent (0.01 cent lot ≈ 0.01 oz) | 0.014% → all profiles | 0.026% → all profiles | 0.054% → all profiles |

A profile can trade when the minimum-lot risk is at most 90% of its risk per trade (the 10% slippage
reserve). Rounding also distorts risk on coarse accounts: at 1% risk with a $16 stop, a 0.1 oz step
cuts the actual risk to 0.54%, while a 0.01 oz step gives 0.87%. **Conclusion:** at $300 a cent account
(or a micro account with fine volume steps) is required to apply this policy as designed. On a
standard account the policy correctly produces NO TRADE in most situations.

### RMP-06 Volatility adjustment (TP-30)

- `vol_ratio` = ATR14(H1) ÷ the median ATR14(H1) of the previous 20 trading days.
- `vol_ratio` ≥ 2.0 → risk multiplier 0.5. `vol_ratio` ≥ 3.0 → NO TRADE (NT-24).
- Wider stops already shrink the lot in volatile markets. This control covers what stops cannot:
  gaps and slippage grow faster than volatility during spikes.
- This control was not part of the Monte Carlo study (FEASIBILITY_STUDY §7).

## 5. Protection Stack (RMP-07 to RMP-14)

The Risk Engine evaluates the stack in this order. The first failing check stops the evaluation
with its reason code.

| Step | Check | Control | NO TRADE code |
|---|---|---|---|
| 1 | Emergency Stop, HALT or profit-lock halt active | RMP-14, RMP-13, RMP-12 | NT-16, NT-06, NT-23 |
| 2 | Mode, account and experiment valid | RMP-02, RMP-03 | NT-17, NT-25, NT-27 |
| 3 | Data completeness and broker specification | TP-10, TP-11 | NT-03, NT-04 |
| 4 | Cooldown or daily-loss block active | RMP-10, RMP-09 | NT-08, NT-21 |
| 5 | Entries today < experiment cap | TP-01 | NT-01 |
| 6 | Open positions < profile maximum; entry-mode rules | RMP-08 | NT-02, NT-26 |
| 7 | Volatility filter | RMP-06 | NT-24 |
| 8 | Risk headroom: aggregate, daily loss, drawdown, profit lock | RMP-07, RMP-09, RMP-12, RMP-13 | NT-22, NT-21, NT-06, NT-23 |
| 9 | Sizing and minimum lot | RMP-05 | NT-05 |
| 10 | Cost-to-risk, spread and margin | RMP-17, RMP-15 | NT-09, NT-11 |

### RMP-07 Aggregate open risk (TP-32)

- `open_risk` = the sum, over open positions **and** entry intents not yet final (CREATED, READY,
  SENDING, UNKNOWN), of the loss to the current stop loss plus exit costs. A position whose stop is at
  break-even or better counts as zero, never as negative.
- Cap = min(2 × r, 6%) of the risk base. A new entry is allowed only if `open_risk` plus its planned
  risk stays within the cap.

### RMP-08 Open positions and entry modes (TP-07, TP-15, TP-31)

- Maximum open positions: the profile value (1, 2, 3, 3); code-constant ceiling 3.
- **Every entry order counts** toward the daily entry cap (TP-01) and the open-position limit (TP-15),
  including each part of a multiple entry and each pyramid add.
- **No hedging:** an entry in the opposite direction to an open XAUUSD position is rejected (NT-26),
  even on a hedging-mode account.

| Entry mode | Definition | Rules |
|---|---|---|
| SINGLE | One entry order per strategy signal | Default for every profile |
| MULTIPLE | One signal split into up to 3 entry orders (for example a scale-in ladder) | Combined planned risk ≤ one trade's allowed risk; each order has its own server-side SL; unfilled orders are cancelled when the signal expires |
| CONTROLLED_PYRAMIDING | Adding to a **winning** position of the same signal and direction | (1) the existing position shows open profit ≥ 1R; (2) its SL was moved to break-even or better **before** the add; (3) the add's risk ≤ r × current multipliers; (4) at most 2 adds per signal; (5) not while the drawdown multiplier is below 1.0, the daily-loss headroom is below 1 × r, or a cooldown is active; (6) never to a losing position (TP-07) |

### RMP-09 Daily loss limit (TP-33)

- Daily loss limit (DLL) = min(2 × r, 10%) of the equity at the start of the trading day
  (17:00 America/New_York, TP-16), measured on realised **plus floating** P&L.
- **Projected check:** `(sod_equity − equity) + open_risk + new trade risk ≤ DLL`. If not, the new trade
  is reduced to the headroom, or rejected when the headroom is zero (NT-21).
- If the realised plus floating loss reaches the DLL anyway (gap or slippage), new entries are blocked
  for the rest of the trading day. Open positions keep their server-side stops: these may be tightened
  but never widened. The CEO is alerted and the event is audit-logged.

### RMP-10 Consecutive-loss protection (TP-18)

- After **3 consecutive losing trades** (net P&L < 0 after commission and swap), no new entries for
  the rest of the trading day **and** the next full trading day. The CEO is notified.
- The streak counter resets when a trade closes with net P&L ≥ 0, and when the cooldown starts.

### RMP-11 Dynamic risk reduction (TP-34)

| Drawdown as a share of the experiment's limit | Risk multiplier |
|---|---|
| below 1/3 | 1.0 |
| from 1/3 to below 2/3 | 0.5 |
| from 2/3 to the limit | 0.25 |

- The multiplier is recomputed from the current drawdown before **every** entry, so it restores
  itself deterministically as equity recovers. It never exceeds 1.0 (the approved level), and no
  manual override can raise it.
- Example with a 15% limit: full risk below 5% drawdown, half from 5% to 10%, a quarter from 10% to 15%,
  HALT at 15%.

### RMP-12 Equity protection: profit lock (TP-34)

- Activates once the experiment's equity high-water mark reaches **1.5 × starting equity**.
- Lock floor = starting equity + 50% × (high-water mark − starting equity). It rises with every new high
  and is never lowered.
- Projected check: a new trade's risk must fit within `equity − lock floor − open_risk` (NT-23).
- If equity falls to the floor: **HALT_AND_FLATTEN**, CEO review. A restart is a new experiment with a
  re-based starting equity.
- The lock floor is tighter than the drawdown floor only for large limits. With a 30% limit it binds
  while the high-water mark is between 1.5× and 2.5× the start; with a 20% limit, between 1.5× and
  1.67×. With limits of 15% or less, the drawdown limit is always the tighter control.

### RMP-13 Drawdown limits and levels (TP-09, TP-27)

- Each experiment uses one limit L from **{5%, 10%, 15%, 20%, 30%}** (TP-09). Default 5%; ceiling 30%
  (code constant); L ≥ 3 × r (coherence).
- Drawdown = (equity high-water mark − equity) ÷ high-water mark, equity including floating P&L,
  adjusted for capital flows (COMPANY_POLICY §4.5).

| Level | Drawdown as a share of L | Automatic action |
|---|---|---|
| Normal | below 33.3% | Full profile risk |
| Reduced | 33.3% to below 60% | Risk × 0.5 (RMP-11) |
| Warning | 60% to below 66.7% | Risk × 0.5; LINE and dashboard alert to the CEO (TP-27) |
| Critical | 66.7% to below 100% | Risk × 0.25; alert repeated |
| Breach | 100% or more | **HALT_AND_FLATTEN**, SEV1; restart only by the CEO after at least 5 trading days and the review of COMPANY_POLICY §4.5 |

For the default 5% limit: Reduced from 1.67%, Warning from 3.0% (the V1.0 warning level), Critical from
3.33%, Breach at 5%.

### RMP-14 Emergency Stop and cooldown mechanisms

- The Emergency Stop works as defined in COMPANY_POLICY §8. Automatic triggers include a drawdown
  breach, a profit-lock breach, a SEV1 incident, a policy hash mismatch, an unknown position and
  repeated execution errors.
- Cooldown mechanisms, all deterministic:

| Mechanism | Trigger | Duration | Who can end it early |
|---|---|---|---|
| Consecutive-loss cooldown (RMP-10) | 3 losing trades in a row | Rest of day + next trading day | No one |
| Daily-loss block (RMP-09) | DLL reached | Rest of trading day | No one |
| Post-breach pause (RMP-13) | Drawdown or profit-lock breach | At least 5 trading days, then a CEO decision | No one (minimum); CEO decides afterwards |
| Escalation cooling-off (RMP-04) | New riskier experiment approved | 72 hours | No one |
| Policy cooling-off (COMPANY_POLICY §12) | A risk-loosening policy change | 72 hours | No one |

- AI agents cannot clear any stop, halt or cooldown.

## 6. Cost, Margin and Contract Controls (RMP-15 to RMP-17)

### RMP-15 Margin (TP-23)

- Margin for a new order (`order_calc_margin`) ≤ 30% of free margin, and total used margin ≤ 50% of
  equity after the order.
- The policy never relies on high leverage. The research study assumed 1:100, under which the 30%
  rule caps position size for the Extreme profiles with tight stops (FEASIBILITY_STUDY §5).

### RMP-16 Account types and contract specification (TP-11, TP-30)

| Item | Standard | Cent | Micro |
|---|---|---|---|
| Account currency | USD | US cents (USC) on most brokers | USD |
| Contract size, minimum lot, volume step | From `symbol_info()` | From `symbol_info()`; often 1 cent lot = 0.01 standard lot | From `symbol_info()` |
| Profit and loss at the stop | `order_calc_profit()` in account currency | Same; reports convert USC to USD (÷ 100) | Same |
| Typical trade-off | Tight spreads plus commission; coarse minimum size | Fine size steps; usually wider spreads, no commission | Between the two |

- The Risk Engine never assumes a contract size. It reads it from the broker each day and treats an
  unexplained change as NO TRADE until the CEO acknowledges it (NT-04).
- The account type is chosen in Phase 2 from measured costs and volume steps, with the RMP-05 table as
  the screening rule.

### RMP-17 Cost-to-risk and spread filters (TP-19, TP-24)

- (spread + commission) ≤ 25% of planned risk; spread ≤ the calibrated `max_spread_points` (0 = not
  calibrated = NO TRADE).
- Research finding: at a $0.30/oz round-trip cost, costs are 7.5% of R with a $4 stop but 1.9% of R with
  a $16 stop. Higher-frequency, tighter-stop trading pays about four times more cost per R
  (FEASIBILITY_STUDY §4).

## 7. Prohibited Practices and AI Restrictions (RMP-18, RMP-19)

### RMP-18 Prohibited practices (TP-04 to TP-08, TP-28)

| Practice | Definition | Structural control |
|---|---|---|
| Martingale | Raising size or risk after losses to recover them | Sizing has no trade-history input; profiles change only through RMP-04 |
| Revenge trading | Trading to win back a loss, with bigger size or looser criteria | Entries only from registered strategy signals (TP-26); cooldown (RMP-10); daily-loss block (RMP-09) |
| Averaging down / adding to a loser | Any entry that adds to a losing position | Pyramiding only onto winners with stops at break-even or better (RMP-08) |
| Widening a stop | Moving a stop further from the entry | Monotonic stop rule and database trigger (TP-08) |
| Tightening a stop to fit size | Shrinking the stop so the minimum lot fits the budget | Stop comes only from the strategy; below minimum lot → NO TRADE (RMP-05) |
| Changing limits mid-experiment | Editing risk, caps or limits of a running experiment | Experiment records are immutable (RMP-02) |
| Manual trades in the system account | Any position not opened by the system | Unknown position → HALT (TP-28) |

### RMP-19 AI restrictions (TP-12, AP-04, AP-14)

- AI agents cannot raise risk, choose or change a profile or experiment, change any cap or limit, clear
  a halt or cooldown, or originate a trade.
- Agent output schemas contain no field that could raise risk. Any risk-related field the Risk Engine
  reads is applied only through `min()` with the deterministic value (ratchet).
- Breach attempts are SEV1 incidents (COMPANY_POLICY §13).

## 8. Research Configuration Selection and Promotion (RMP-20, TP-36)

1. **Pre-registration.** Strategy rules, parameter grids, data splits, costs and decision criteria are
   fixed and committed before any result is computed ([research/PROTOCOL.md](../research/PROTOCOL.md)).
2. **Validation chain.** In-sample → out-of-sample → walk-forward → Monte Carlo with at least 10,000
   paths built from out-of-sample trades, at three cost levels. In Phase 5 the chain is repeated on the
   selected broker's own data.
3. **Strategy gate.** A strategy qualifies only if it meets all PROTOCOL §7 criteria at the base cost:
   OOS net expectancy > 0 with t ≥ 2.0, profit factor ≥ 1.10, at least 60% profitable OOS years,
   walk-forward OOS expectancy > 0, and at least 300 OOS trades.
4. **Configuration gate.** For a qualifying strategy, a (profile, entries cap, drawdown limit)
   configuration is eligible only if it is permitted by this policy and its probability of reaching
   the drawdown limit within 6 months is ≤ 10%.
5. **Selection rule.** Among eligible configurations, choose the highest median return per unit of
   median maximum drawdown. Ties go to the lower risk. Results must hold at the high cost level and for
   neighbouring parameter values (a plateau, not a peak).
6. **Never** select by the highest ending equity, the highest probability of reaching the target, or a
   single best backtest.
7. **Promotion** to DEMO follows RMP-03. Leaving DEMO is outside this policy: LIVE is prohibited, and
   any future proposal needs a separate CEO decision (SECURITY_POLICY §11.5).

**Status on 2026-12-20:** none of the nine pre-registered baseline variants passed the strategy gate
(FEASIBILITY_STUDY §4). No profile above Conservative is therefore eligible for DEMO, and Phase 5 must
first find and validate a strategy on broker data.

## 9. Monitoring, Reporting and Roles

| Item | Content | Frequency |
|---|---|---|
| Dashboard risk panel | Active experiment and profile, effective risk and multipliers, drawdown against the five levels, daily-loss headroom, open risk against its cap, open positions, cooldown timers, profit-lock floor | Live (≤ 60 s) |
| Daily risk report | Deterministic figures plus every NO TRADE reason code of the day | Daily, after rollover |
| Experiment report | Results against the pre-registered expectations and the Monte Carlo distribution | Weekly and at experiment end |

| Role | Responsibility |
|---|---|
| Founder & CEO | Approves experiments, escalations and restarts; may de-escalate at any time |
| CTO | Implements and tests the controls; maintains the policy file through change management |
| Quantitative Research Engineer | Pre-registers research, runs validation, writes the evaluation reports |
| Risk Manager agent (AG-09) | Advisory only: comments on risk state, may recommend NO TRADE or lower risk |
| Internal Auditor agent (AG-16) | Reviews every breach, halt and escalation for policy compliance |

## 10. Traceability

| Control | Trading Policy rules | Enforcement point | Tests (TEST_PLAN) |
|---|---|---|---|
| RMP-01 | TP-35, TP-02, TP-03 | Risk Engine profile table; code constants | TC-RMP-001, P-RISK-01 |
| RMP-02 | TP-35, TP-09 | Experiment validator; `risk_experiments` CHECKs | TC-RMP-002, TC-DB-016 |
| RMP-03 | TP-14, TP-35 | Mode guard in Risk Engine and Execution Service | TC-RMP-003 |
| RMP-04 | TP-29, TP-12 | Experiment activation rules | TC-RMP-004 |
| RMP-05 | TP-04, TP-24, TP-25, TP-30 | `size_position()` | TC-RMP-005, P-RISK-07 |
| RMP-06 | TP-30 | Volatility filter | TC-RMP-006 |
| RMP-07 | TP-32 | Portfolio risk check | TC-RMP-007, P-RISK-08 |
| RMP-08 | TP-07, TP-15, TP-31 | Entry-mode validator; open-position count | TC-RMP-008, TC-DB-004 |
| RMP-09 | TP-33 | Daily-loss check | TC-RMP-009, P-RISK-09 |
| RMP-10 | TP-18 | Streak counter | TC-RMP-010 |
| RMP-11 | TP-34 | Drawdown multiplier | TC-RMP-011, P-RISK-10 |
| RMP-12 | TP-34 | Profit-lock check | TC-RMP-012 |
| RMP-13 | TP-09, TP-27 | Drawdown monitor | TC-RMP-013 |
| RMP-14 | TP-13, TP-27 | Emergency Stop service | TC-RMP-014, TC-KILL-003, TC-FI-017 |
| RMP-15 | TP-23 | Margin check | TC-RMP-015 |
| RMP-16 | TP-11, TP-30 | Symbol-spec snapshot | TC-RMP-016 |
| RMP-17 | TP-19, TP-24 | Cost guard | TC-RMP-017 |
| RMP-18 | TP-04 to TP-08, TP-28 | Sizing, stop rules, reconciliation | TC-RMP-018, P-RISK-02 |
| RMP-19 | TP-12 | Schema design; `min()` ratchet | TC-RMP-019 |
| RMP-20 | TP-36 | Research protocol and evaluation report | TC-RMP-020 |

## 11. Change Control

Changes follow COMPANY_POLICY §12. A change that loosens any value in this policy is a risk-loosening
change: it needs CEO approval, a new policy version and SHA-256, and a 72-hour cooling-off period, and
it never takes effect while a HALT is active.
