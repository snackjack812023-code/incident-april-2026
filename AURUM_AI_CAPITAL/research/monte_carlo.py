#!/usr/bin/env python3
"""AURUM AI CAPITAL - research: Monte Carlo feasibility study for the V2.0 research target.

Question: probability of growing $300 to $6,000 within 6 months (126 trading days), and of ruin,
for each risk profile, trade frequency and drawdown limit (PROTOCOL.md section 8).

Two models, both with at least 10,000 paths per configuration and common random numbers:
  parametric  - net expectancy scenarios x payoff, stop size tied to trade frequency, lot rounding
  bootstrap   - out-of-sample baseline trades (backtest_baselines.py) resampled by trading day
Sizing (both rule sets, docs/RISK_MANAGEMENT_POLICY.md RMP-05, RMP-15): fixed-fractional compounding on
current equity, 10% of the allowed risk held back as a slippage reserve (TP-24), size rounded DOWN to the
account's volume step (TP-25), margin per order <= 30% of free margin at 1:100 leverage (TP-23).
Rule sets:
  halt-only   - reference only: trading stops for the rest of the period when the drawdown limit is breached
  protected   - V2.0 stack (the only rule set the policy permits):
                drawdown halt (TP-09) + dynamic risk reduction (x0.5 from 1/3 of the limit, x0.25 from 2/3;
                TP-34) + projected daily loss limit of 2 x risk per trade (TP-33) + 3-loss cooldown for the
                rest of the day and the next day (TP-18) + profit lock (halt when equity falls back to the
                start + 50% of peak gains, once the peak is >= 1.5 x start; TP-34)

Usage: python3 -I monte_carlo.py --work DIR --results DIR [--paths 10000]
Connects to nothing. Assumptions are deliberately optimistic where noted (no gaps beyond the stop,
no execution outages, every trade slot used), so real results are likely to be worse.
"""
import argparse
import json
import pathlib
import time

import numpy as np
import pandas as pd

E0, TARGET, DAYS, KMAX = 300.0, 6000.0, 126, 5
RISK = [0.005, 0.01, 0.02, 0.03, 0.04, 0.05]
PROFILE = {0.005: "Conservative 0.5%", 0.01: "Balanced 1%", 0.02: "Aggressive 2%",
           0.03: "Extreme 3%", 0.04: "Extreme 4%", 0.05: "Extreme 5%"}
DD = [0.05, 0.10, 0.15, 0.20, 0.30, 1.0]  # 1.0 = no drawdown limit (reference only)
TRADES = [1, 2, 3, 4, 5]
EDGES = [-0.05, 0.0, 0.10, 0.20, 0.30]  # net expectancy, R per trade, after all costs
PAYOFF = 1.5  # winning trade = +1.5R, losing trade = -1R (net)
# Stop distance tied to trade frequency (USD/oz): higher frequency means a shorter timeframe.
# Derived from median ATR14 in the latest data (Jan 2026, price ~ $4,450): H1 16.1, M15 7.5, M5 4.1.
STOP_BY_K = {1: 16.0, 2: 11.0, 3: 7.5, 4: 6.0, 5: 4.0}
PRICE, LEVERAGE, MARGIN_CAP = 4450.0, 100.0, 0.30  # TP-23: margin per order <= 30% of free margin
SLIPPAGE_RESERVE = 0.10  # TP-24: share of the allowed risk not used for sizing
DLL_MULT, DLL_CAP = 2.0, 0.10  # TP-33: daily loss limit = 2 x risk per trade, never above 10%
LOCK_TRIGGER, LOCK_SHARE = 1.5, 0.5  # TP-34: profit lock from 1.5 x start, floor = start + 50% of peak gains
STEP = {"standard": 1.0, "micro": 0.1, "cent": 0.01}  # USD-equivalent ounces per volume step
AI_COST_6M = 30.0  # $5/month API budget cap x 6
SEED = 20261220
BASE_COST = 0.30


def permitted(f, dd_limit, protected):
    """True when the configuration is allowed by the V2.0 policy (protected rules, a TP-09 drawdown
    level, and the coherence rule drawdown limit >= 3 x risk per trade)."""
    return bool(protected and dd_limit < 1.0 and dd_limit >= 3 * f - 1e-12)


def simulate(gen, n, T, f, dd_limit, protected, step, e0=E0, target=TARGET, full=True):
    E = np.full(n, e0)
    H = E.copy()
    halted = np.zeros(n, bool)   # drawdown limit breached (ruin)
    locked = np.zeros(n, bool)   # profit lock triggered (protected rules only)
    reached = np.zeros(n, bool)
    cl = np.zeros(n, np.int16)
    cooldown = np.zeros(n, np.int8)
    maxdd = np.zeros(n)
    ntr = np.zeros(n, np.int32)
    eq = np.empty((n, T + 1)) if full else None
    if full:
        eq[:, 0] = e0
    lim = min(dd_limit, 1.0)
    dll = min(DLL_MULT * f, DLL_CAP)
    unit_margin = PRICE / LEVERAGE
    for t in range(T):
        R, D = gen(t)
        sod = E.copy()
        stop = halted | locked | (cooldown > 0)
        cooldown = np.maximum(cooldown - 1, 0).astype(np.int8)
        for j in range(R.shape[1]):
            r, d = R[:, j], D[:, j]
            act = ~stop & ~np.isnan(r)
            if not act.any():
                continue
            if protected:
                ddn = 1.0 - E / H
                mult = np.where(ddn >= 2 * lim / 3, 0.25, np.where(ddn >= lim / 3, 0.5, 1.0))
                # projected daily loss limit: the new trade's loss at the stop must fit in today's headroom
                allowed = np.minimum(f * mult * E, dll * sod - (sod - E))
            else:
                allowed = f * E
            with np.errstate(invalid="ignore", divide="ignore"):
                size = np.floor(allowed * (1.0 - SLIPPAGE_RESERVE) / d / step + 1e-9) * step
            cap = np.floor(MARGIN_CAP * E / unit_margin / step) * step
            size = np.where(act, np.minimum(np.nan_to_num(size), cap), 0.0)
            act &= size > 0
            pnl = np.where(act, size * np.nan_to_num(d) * np.nan_to_num(r), 0.0)
            E = E + pnl
            H = np.maximum(H, E)
            ntr += act
            cl = np.where(act & (r > 0), 0, np.where(act & ~(r > 0), cl + 1, cl)).astype(np.int16)
            reached |= E >= target
            maxdd = np.maximum(maxdd, 1.0 - E / H)
            halted |= E <= H * (1.0 - dd_limit)
            stop = stop | halted
            if protected:
                locked |= (H >= LOCK_TRIGGER * e0) & (E <= e0 + LOCK_SHARE * (H - e0)) & ~halted
                streak = act & (cl >= 3)
                stop = stop | locked | streak
                cooldown = np.where(streak, 1, cooldown).astype(np.int8)
                cl = np.where(streak, 0, cl).astype(np.int16)
        if full:
            eq[:, t + 1] = E
    out = {"p_reach": float(reached.mean()), "p_ruin": float(halted.mean()), "p_loss": float((E < e0).mean()),
           "p_profit_lock": float(locked.mean()), "median_end": float(np.median(E)), "mean_end": float(E.mean())}
    if not full:
        return out
    runmax = np.maximum.accumulate(eq, axis=1)
    under = eq < runmax - 1e-9
    cur = np.zeros(n, np.int32)
    longest = np.zeros(n, np.int32)
    for t in range(1, T + 1):
        cur = np.where(under[:, t], cur + 1, 0)
        longest = np.maximum(longest, cur)
    rets = np.diff(eq, axis=1) / eq[:, :-1]
    sd = rets.std(axis=1)
    sharpe = np.where(sd > 0, rets.mean(axis=1) / np.where(sd > 0, sd, 1) * np.sqrt(252), 0.0)
    tot = E / e0 - 1
    med_dd = float(np.median(maxdd))
    out.update({
        "p_half_capital_lost": float((eq.min(axis=1) <= e0 / 2).mean()),
        "p05_end": float(np.percentile(E, 5)), "p01_end": float(np.percentile(E, 1)), "worst_end": float(E.min()),
        "median_maxdd": med_dd, "p95_maxdd": float(np.percentile(maxdd, 95)),
        "expected_net_profit": float(E.mean() - e0 - AI_COST_6M),
        "median_longest_underwater_days": float(np.median(longest)),
        "p95_longest_underwater_days": float(np.percentile(longest, 95)),
        "median_sharpe": float(np.median(sharpe)),
        "median_return_over_median_dd": float(np.median(tot) / med_dd) if med_dd > 0 else None,
        "mean_trades": float(ntr.mean())})
    return out


def param_gen(n, p, b, k, stop, sigma=0.0, seed=SEED):
    def gen(t):
        rng = np.random.default_rng([seed, t])
        u = rng.random((n, KMAX))
        pday = np.clip(p + sigma * rng.standard_normal((n, 1)), 0.01, 0.99) if sigma else p
        R = np.where(u < pday, b, -1.0)
        R[:, k:] = np.nan
        D = np.where(np.isnan(R), np.nan, stop)
        return R, D
    return gen


def boot_gen(n, dayR, dayD, seed):
    def gen(t):
        idx = np.random.default_rng([seed, 7, t]).integers(0, len(dayR), size=n)
        return dayR[idx], dayD[idx]
    return gen


def win_prob(e, b):
    return (e + 1.0) / (b + 1.0)


def run_grid(n, log):
    rows = []
    for k in TRADES:
        for e in EDGES:
            gen = param_gen(n, win_prob(e, PAYOFF), PAYOFF, k, STOP_BY_K[k])
            for f in RISK:
                for L in DD:
                    for prot in (False, True):
                        m = simulate(gen, n, DAYS, f, L, prot, STEP["cent"])
                        rows.append({"model": "parametric", "account": "cent", "trades_per_day": k, "net_edge_r": e,
                                     "payoff": PAYOFF, "risk_pct": f * 100, "profile": PROFILE[f],
                                     "dd_limit_pct": L * 100 if L < 1 else None,
                                     "rules": "protected" if prot else "halt-only",
                                     "permitted_by_policy": permitted(f, L, prot), **m})
        log(f"parametric grid: trades/day {k} done ({len(rows)} configurations)")
    return pd.DataFrame(rows)


def run_sensitivities(n, log):
    rows = []
    L = 0.20
    # payoff (risk-to-reward) at the same net expectancy +0.20R
    for b in (1.0, 1.5, 2.0, 3.0):
        for k in (1, 3, 5):
            gen = param_gen(n, win_prob(0.20, b), b, k, STOP_BY_K[k])
            for f in RISK:
                m = simulate(gen, n, DAYS, f, L, True, STEP["cent"], full=False)
                rows.append({"analysis": "payoff", "payoff": b, "win_rate": round(win_prob(0.20, b), 3),
                             "trades_per_day": k, "risk_pct": f * 100, "net_edge_r": 0.20, **m})
    # account granularity (standard / micro / cent)
    for acct, step in STEP.items():
        for k in (1, 3, 5):
            for e in (0.10, 0.20):
                gen = param_gen(n, win_prob(e, PAYOFF), PAYOFF, k, STOP_BY_K[k])
                for f in RISK:
                    m = simulate(gen, n, DAYS, f, L, True, step, full=False)
                    rows.append({"analysis": "account", "account": acct, "trades_per_day": k, "risk_pct": f * 100,
                                 "net_edge_r": e, **m})
    # within-day clustering of outcomes (same instrument, same regime)
    for sigma in (0.0, 0.10):
        for k in (3, 5):
            gen = param_gen(n, win_prob(0.20, PAYOFF), PAYOFF, k, STOP_BY_K[k], sigma=sigma)
            for f in RISK:
                m = simulate(gen, n, DAYS, f, L, True, STEP["cent"], full=False)
                rows.append({"analysis": "clustering", "sigma_win_rate": sigma, "trades_per_day": k,
                             "risk_pct": f * 100, "net_edge_r": 0.20, **m})
    log("sensitivities done")
    # required net edge for P(reach) >= 10% and >= 50%
    req = []
    for prot, L in ((True, 0.30), (False, 1.0)):
        for k in (1, 3, 5):
            for f in RISK:
                found = {"p10": None, "p50": None}
                for e in np.arange(0.05, 1.01, 0.05):
                    gen = param_gen(n, win_prob(e, PAYOFF), PAYOFF, k, STOP_BY_K[k])
                    m = simulate(gen, n, DAYS, f, L, prot, STEP["cent"], full=False)
                    if found["p10"] is None and m["p_reach"] >= 0.10:
                        found["p10"] = round(float(e), 2)
                    if m["p_reach"] >= 0.50:
                        found["p50"] = round(float(e), 2)
                        break
                req.append({"rules": "protected" if prot else "halt-only", "dd_limit_pct": L * 100 if L < 1 else None,
                            "trades_per_day": k, "risk_pct": f * 100, "net_edge_needed_for_p10": found["p10"],
                            "net_edge_needed_for_p50": found["p50"],
                            "win_rate_needed_for_p50": round(win_prob(found["p50"], PAYOFF), 3) if found["p50"] else None})
    log("required-edge search done")
    # alternatives: longer horizon, more (non-debt) capital, lower target
    alt = []
    for months in (6, 12, 24, 36, 60):
        for f in (0.01, 0.02):
            for k in (1, 3):
                for e in (0.10, 0.20):
                    gen = param_gen(n, win_prob(e, PAYOFF), PAYOFF, k, STOP_BY_K[k])
                    m = simulate(gen, n, 21 * months, f, 0.20, True, STEP["cent"], full=False)
                    alt.append({"analysis": "horizon", "months": months, "start": E0, "target": TARGET,
                                "risk_pct": f * 100, "trades_per_day": k, "net_edge_r": e, **m})
    for start in (300.0, 1000.0, 2000.0, 3000.0):
        for f in (0.01, 0.02):
            for k in (1, 3):
                for e in (0.10, 0.20):
                    gen = param_gen(n, win_prob(e, PAYOFF), PAYOFF, k, STOP_BY_K[k])
                    m = simulate(gen, n, DAYS, f, 0.20, True, STEP["cent"], e0=start, full=False)
                    alt.append({"analysis": "capital", "months": 6, "start": start, "target": TARGET,
                                "risk_pct": f * 100, "trades_per_day": k, "net_edge_r": e, **m})
    for target in (450.0, 600.0, 900.0, 1500.0):
        for f in (0.01, 0.02):
            for k in (1, 3):
                for e in (0.10, 0.20):
                    gen = param_gen(n, win_prob(e, PAYOFF), PAYOFF, k, STOP_BY_K[k])
                    m = simulate(gen, n, DAYS, f, 0.20, True, STEP["cent"], target=target, full=False)
                    alt.append({"analysis": "target", "months": 6, "start": E0, "target": target,
                                "risk_pct": f * 100, "trades_per_day": k, "net_edge_r": e, **m})
    log("alternatives done")
    return pd.DataFrame(rows), pd.DataFrame(req), pd.DataFrame(alt)


def run_bootstrap(n, work, log):
    tr = pd.read_parquet(work / "baseline_trades.parquet")
    tr = tr[pd.to_datetime(tr.day, unit="D") >= pd.Timestamp("2021-01-01")]
    all_days = pd.bdate_range("2021-01-04", "2026-01-09")
    day_num = ((all_days - pd.Timestamp("1970-01-01")) // pd.Timedelta("1D")).to_numpy()
    pos = {int(d): i for i, d in enumerate(day_num)}
    rows = []
    for v in sorted(tr.variant.unique()):
        t = tr[tr.variant == v].sort_values("entry_min")
        dayR = np.full((len(day_num), KMAX), np.nan)
        dayD = np.full((len(day_num), KMAX), np.nan)
        slot = {}
        for row in t.itertuples():
            i = pos.get(int(row.day))
            if i is None:
                continue
            j = slot.get(i, 0)
            if j >= KMAX:
                continue
            dayR[i, j] = row.gross_r - BASE_COST / row.dist          # historical cost share (conservative)
            dayD[i, j] = row.dist * PRICE / row.entry                 # stop scaled to the current price level
            slot[i] = j + 1
        gen = boot_gen(n, dayR, dayD, SEED)
        for f in RISK:
            for L in DD:
                for prot in (False, True):
                    m = simulate(gen, n, DAYS, f, L, prot, STEP["cent"])
                    rows.append({"model": "bootstrap", "variant": v, "account": "cent",
                                 "oos_net_edge_r": round(float(np.nanmean(dayR)), 4),
                                 "trades_per_day": round(float(np.sum(~np.isnan(dayR)) / len(dayR)), 2),
                                 "risk_pct": f * 100, "profile": PROFILE[f], "dd_limit_pct": L * 100 if L < 1 else None,
                                 "rules": "protected" if prot else "halt-only",
                                 "permitted_by_policy": permitted(f, L, prot), **m})
        log(f"bootstrap {v} done")
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", required=True)
    ap.add_argument("--results", required=True)
    ap.add_argument("--paths", type=int, default=10_000)
    a = ap.parse_args()
    if a.paths < 10_000:
        raise SystemExit("CEO Directive V2.0 requires at least 10,000 paths per configuration")
    work, res = pathlib.Path(a.work), pathlib.Path(a.results)
    res.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    def log(msg):
        print(f"[{time.time() - t0:7.1f}s] {msg}", flush=True)

    grid = run_grid(a.paths, log)
    grid.round(5).to_csv(res / "mc_parametric_grid.csv", index=False)
    sens, req, alt = run_sensitivities(a.paths, log)
    sens.round(5).to_csv(res / "mc_sensitivities.csv", index=False)
    req.to_csv(res / "mc_required_edge.csv", index=False)
    alt.round(5).to_csv(res / "mc_alternatives.csv", index=False)
    boot = run_bootstrap(a.paths, work, log)
    boot.round(5).to_csv(res / "mc_bootstrap.csv", index=False)
    meta = {"protocol": "AURUM-RES-001 v1.0.0", "paths_per_configuration": a.paths, "seed": SEED,
            "horizon_trading_days": DAYS, "start_equity": E0, "target_equity": TARGET,
            "risk_profiles": PROFILE, "dd_limits": DD, "trades_per_day": TRADES, "net_edges_r": EDGES,
            "payoff": PAYOFF, "stop_by_trades_per_day_usd": STOP_BY_K, "price": PRICE, "leverage": LEVERAGE,
            "margin_cap_share_of_free_margin": MARGIN_CAP, "slippage_reserve": SLIPPAGE_RESERVE,
            "daily_loss_limit": {"multiple_of_risk": DLL_MULT, "hard_cap": DLL_CAP},
            "profit_lock": {"trigger_multiple_of_start": LOCK_TRIGGER, "locked_share_of_gains": LOCK_SHARE},
            "volume_step_oz": STEP, "ai_cost_6m_usd": AI_COST_6M,
            "bootstrap_cost_usd_per_oz": BASE_COST,
            "configurations": {"grid": len(grid), "sensitivities": len(sens), "required_edge": len(req),
                               "alternatives": len(alt), "bootstrap": len(boot)},
            "runtime_seconds": round(time.time() - t0, 1)}
    (res / "mc_meta.json").write_text(json.dumps(meta, indent=1, default=str))
    log("all done")


if __name__ == "__main__":
    main()
