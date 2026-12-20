#!/usr/bin/env python3
"""AURUM AI CAPITAL - research: pre-registered baseline backtests (PROTOCOL.md, AURUM-RES-001).

Runs the fixed-parameter strategies S1 (session ORB), S2 (M15 Donchian) and S3 (M15 RSI(2)) on
third-party XAUUSD bars prepared by data_prep.py, reports in-sample / out-of-sample metrics at
three cost levels, and a walk-forward analysis for S2 and S3. Every variant is reported.

Usage: python3 -I backtest_baselines.py --work DIR --results DIR
Connects to nothing. This is research code, not the production backtesting engine (Phase 5).
"""
import argparse
import json
import pathlib

import numpy as np
import pandas as pd

COSTS = {"gross": 0.0, "low": 0.15, "base": 0.30, "high": 0.60}  # USD/oz round trip; "gross" is diagnostic only
IS_END = pd.Timestamp("2021-01-01")
FLAT_MOD = 21 * 60  # all positions flat by 21:00 UTC
SIG_START, SIG_END = 7 * 60, 19 * 60
SESSIONS = {"ASIA": (0, 5 * 60), "LONDON": (7 * 60, 12 * 60), "NEWYORK": (13 * 60, 18 * 60)}
MIN_COVERAGE = 0.95


class Bars:
    def __init__(self, df):
        mins = np.asarray((df.index - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1min"), dtype=np.int64)
        self.t = mins
        self.o, self.h = df.open.to_numpy(float), df.high.to_numpy(float)
        self.l, self.c = df.low.to_numpy(float), df.close.to_numpy(float)
        self.day = mins // 1440
        self.mod = mins % 1440


def atr(b, n=14):
    prev = np.concatenate([[np.nan], b.c[:-1]])
    tr = np.nanmax(np.vstack([b.h - b.l, np.abs(b.h - prev), np.abs(b.l - prev)]), axis=0)
    return pd.Series(tr).rolling(n).mean().to_numpy()


def rsi(close, n=2):
    d = np.diff(close, prepend=close[0])
    g = pd.Series(np.clip(d, 0, None)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    s = pd.Series(np.clip(-d, 0, None)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = np.where(s == 0, np.inf, g / s)
    return 100 - 100 / (1 + rs)


def simulate_exit(b, e, last, d, sl, tp):
    """Bars e..last inclusive. Returns (exit_index, exit_price, reason). SL wins ties; gap fills at open."""
    hi, lo, op = b.h[e:last + 1], b.l[e:last + 1], b.o[e:last + 1]
    if d > 0:
        sl_hit, tp_hit = lo <= sl, hi >= tp
    else:
        sl_hit, tp_hit = hi >= sl, lo <= tp
    hit = sl_hit | tp_hit
    if not hit.any():
        return last, b.c[last], "time"
    k = int(np.argmax(hit))
    if sl_hit[k]:
        px = min(sl, op[k]) if d > 0 else max(sl, op[k])
        return e + k, px, "sl"
    return e + k, tp, "tp"


def day_index(b):
    days, starts = np.unique(b.day, return_index=True)
    ends = np.append(starts[1:], len(b.day))
    return {int(dd): (int(s), int(en)) for dd, s, en in zip(days, starts, ends)}


def window(b, rng, ws, we):
    s, e = rng
    m = b.mod[s:e]
    idx = np.nonzero((m >= ws) & (m < we))[0] + s
    valid = len(idx) >= MIN_COVERAGE * (we - ws) / 5
    return idx, valid


def run_orb(b5, atr_m5, days):
    trades, skipped = [], {k: 0 for k in SESSIONS}
    for dd, rng in days.items():
        if (dd + 3) % 7 >= 5:
            continue
        for name, (ws, we) in SESSIONS.items():
            idx, valid = window(b5, rng, ws, we)
            if not valid:
                skipped[name] += 1
                continue
            orb = idx[b5.mod[idx] < ws + 30]
            if len(orb) < 6:
                skipped[name] += 1
                continue
            orh, orl = b5.h[orb].max(), b5.l[orb].min()
            last = idx[-1]
            for j in idx[(b5.mod[idx] >= ws + 30) & (b5.mod[idx] < we - 120)]:
                d = 1 if b5.c[j] > orh else (-1 if b5.c[j] < orl else 0)
                if d == 0:
                    continue
                e = j + 1
                if e > last or b5.day[e] != dd:
                    break
                a = atr_m5[e]
                if not np.isfinite(a) or a <= 0:
                    break
                entry = b5.o[e]
                raw = entry - orl if d > 0 else orh - entry
                dist = float(np.clip(raw, 0.5 * a, 1.5 * a))
                sl, tp = entry - d * dist, entry + d * 1.5 * dist
                x, px, why = simulate_exit(b5, e, last, d, sl, tp)
                trades.append((name, dd, int(b5.t[e]), d, entry, dist, px, why, (px - entry) * d / dist))
                break
    cols = ["variant", "day", "entry_min", "dir", "entry", "dist", "exit", "reason", "gross_r"]
    return pd.DataFrame(trades, columns=cols), skipped


def run_m15(kind, p, b5, b15, atr15, days, max_per_day=5):
    """kind 'donchian' (p: n, tp) or 'rsi' (p: lo, hi, tp). One position at a time, at most max_per_day."""
    t5_index = {int(t): i for i, t in enumerate(b5.t)}
    if kind == "donchian":
        n = p["n"]
        hh = pd.Series(b15.h).rolling(n).max().shift(1).to_numpy()
        ll = pd.Series(b15.l).rolling(n).min().shift(1).to_numpy()
        sig = np.where(b15.c > hh, 1, np.where(b15.c < ll, -1, 0))
        sl_mult, tp_r, tstop = 2.0, p["tp"], None
    else:
        r = rsi(b15.c, 2)
        sig = np.where(r < p["lo"], 1, np.where(r > p["hi"], -1, 0))
        sl_mult, tp_r, tstop = 1.5, p["tp"], 24  # 8 M15 bars = 24 M5 bars
    cand = np.nonzero((sig != 0) & (b15.mod >= SIG_START) & (b15.mod < SIG_END) & np.isfinite(atr15))[0]
    valid_day = {}
    trades, busy_until, count = [], -1, {}
    for i in cand:
        dd = int(b15.day[i])
        if (dd + 3) % 7 >= 5:
            continue
        if dd not in valid_day:
            rng = days.get(dd)
            valid_day[dd] = rng is not None and window(b5, rng, SIG_START, FLAT_MOD)[1]
        if not valid_day[dd] or count.get(dd, 0) >= max_per_day:
            continue
        t_entry = int(b15.t[i]) + 15
        if t_entry < busy_until:
            continue
        e = t5_index.get(t_entry)
        if e is None or b5.day[e] != dd or b5.mod[e] >= FLAT_MOD:
            continue
        rng = days[dd]
        win = np.nonzero(b5.mod[e:rng[1]] < FLAT_MOD)[0]
        last = e + int(win[-1])
        if tstop is not None:
            last = min(last, e + tstop - 1)
        d = int(sig[i])
        dist = sl_mult * float(atr15[i])
        entry = b5.o[e]
        sl, tp = entry - d * dist, entry + d * tp_r * dist
        x, px, why = simulate_exit(b5, e, last, d, sl, tp)
        trades.append((dd, int(b5.t[e]), d, entry, dist, px, why, (px - entry) * d / dist))
        busy_until = int(b5.t[x]) + 5
        count[dd] = count.get(dd, 0) + 1
    cols = ["day", "entry_min", "dir", "entry", "dist", "exit", "reason", "gross_r"]
    return pd.DataFrame(trades, columns=cols)


def first_k(tr, k):
    return tr.sort_values("entry_min").groupby("day", group_keys=False).head(k)


def metrics(tr, cost, n_days):
    if len(tr) == 0:
        return {"trades": 0}
    r = tr.gross_r.to_numpy() - cost / tr.dist.to_numpy()
    wins, losses = r[r > 0], r[r <= 0]
    streak = best = 0
    for x in r:
        streak = streak + 1 if x <= 0 else 0
        best = max(best, streak)
    sd = r.std(ddof=1) if len(r) > 1 else np.nan
    return {"trades": int(len(r)), "trades_per_day": round(len(r) / max(n_days, 1), 3),
            "win_rate": round(float((r > 0).mean()), 4),
            "avg_win_r": round(float(wins.mean()), 3) if len(wins) else 0.0,
            "avg_loss_r": round(float(losses.mean()), 3) if len(losses) else 0.0,
            "expectancy_r": round(float(r.mean()), 4),
            "profit_factor": round(float(wins.sum() / -losses.sum()), 3) if losses.sum() < 0 else None,
            "t_stat": round(float(r.mean() / (sd / np.sqrt(len(r)))), 2) if sd and sd > 0 else None,
            "max_consecutive_losses": int(best),
            "median_stop_usd": round(float(np.median(tr.dist)), 2),
            "cost_share_of_r_median": round(float(np.median(cost / tr.dist)), 4)}


def yearly(tr, cost):
    r = tr.gross_r - cost / tr.dist
    yrs = pd.to_datetime(tr.day, unit="D").dt.year
    g = r.groupby(yrs).mean()
    return {str(k): round(float(v), 4) for k, v in g.items()}


def split(tr):
    dt = pd.to_datetime(tr.day, unit="D")
    return tr[dt < IS_END], tr[dt >= IS_END]


def walk_forward(grid_trades, start="2015-01-01", end="2026-01-10", cost=COSTS["base"]):
    out_trades, rows = [], []
    t0 = pd.Timestamp(start)
    while True:
        tr_s, te_s = t0, t0 + pd.DateOffset(months=24)
        te_e = te_s + pd.DateOffset(months=6)
        if te_s >= pd.Timestamp(end):
            break
        best = None
        for key, tr in grid_trades.items():
            dt = pd.to_datetime(tr.day, unit="D")
            train = tr[(dt >= tr_s) & (dt < te_s)]
            if len(train) < 30:
                continue
            ex = float((train.gross_r - cost / train.dist).mean())
            if best is None or ex > best[0]:
                best = (ex, key)
        if best:
            tr = grid_trades[best[1]]
            dt = pd.to_datetime(tr.day, unit="D")
            test = tr[(dt >= te_s) & (dt < te_e)].copy()
            test["wfa_combo"] = best[1]
            out_trades.append(test)
            te = float((test.gross_r - cost / test.dist).mean()) if len(test) else float("nan")
            rows.append({"test_start": str(te_s.date()), "combo": best[1], "train_expectancy_r": round(best[0], 4),
                         "test_trades": int(len(test)), "test_expectancy_r": round(te, 4)})
        t0 = t0 + pd.DateOffset(months=6)
    oos = pd.concat(out_trades, ignore_index=True) if out_trades else pd.DataFrame()
    return oos, rows


def _self_test():
    df = pd.DataFrame({"open": [100, 100, 100, 100], "high": [100.5, 103.1, 101, 100],
                       "low": [99.5, 99.0, 97.9, 100], "close": [100, 101, 98, 100]},
                      index=pd.date_range("2024-01-02 08:00", periods=4, freq="5min", tz="UTC"))
    b = Bars(df)
    assert simulate_exit(b, 0, 3, 1, 98.0, 103.0) == (1, 103.0, "tp")       # TP on bar 1
    assert simulate_exit(b, 0, 3, 1, 99.2, 103.0)[2] == "sl"                 # bar 1 touches both -> SL
    assert simulate_exit(b, 0, 3, -1, 104.0, 97.0)[2] == "time"              # nothing touched
    assert simulate_exit(b, 0, 3, -1, 101.0, 97.0)[:2] == (1, 101.0)         # short stopped at 101


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--work", required=True)
    ap.add_argument("--results", required=True)
    a = ap.parse_args()
    _self_test()
    work, res = pathlib.Path(a.work), pathlib.Path(a.results)
    b5 = Bars(pd.read_parquet(work / "m5.parquet"))
    b15 = Bars(pd.read_parquet(work / "m15.parquet"))
    atr15 = atr(b15)
    end15 = b15.t + 15
    atr_m5 = atr15[np.clip(np.searchsorted(end15, b5.t, side="right") - 1, 0, None)]
    days = day_index(b5)
    weekdays = [dd for dd in days if (dd + 3) % 7 < 5]
    n_is = sum(1 for dd in weekdays if pd.Timestamp(dd, unit="D") < IS_END)
    n_oos = len(weekdays) - n_is

    variants = {}
    orb, skipped = run_orb(b5, atr_m5, days)
    for v, sess in {"S1-L": ["LONDON"], "S1-LN": ["LONDON", "NEWYORK"], "S1-ALN": ["ASIA", "LONDON", "NEWYORK"]}.items():
        variants[v] = orb[orb.variant.isin(sess)].drop(columns="variant")
    grids = {"S2": {f"n{n}_tp{tp}": {"n": n, "tp": tp} for n in (10, 20, 40) for tp in (1.5, 2.0, 3.0)},
             "S3": {f"t{lo}_tp{tp}": {"lo": lo, "hi": 100 - lo, "tp": tp} for lo in (5, 10, 20) for tp in (0.75, 1.0, 1.5)}}
    base_key = {"S2": "n20_tp2.0", "S3": "t10_tp1.0"}
    grid_runs = {}
    for s, grid in grids.items():
        kind = "donchian" if s == "S2" else "rsi"
        grid_runs[s] = {key: run_m15(kind, p, b5, b15, atr15, days) for key, p in grid.items()}
        for k in (1, 3, 5):
            variants[f"{s}-k{k}"] = first_k(grid_runs[s][base_key[s]], k)

    report = {"protocol": "AURUM-RES-001 v1.0.0", "cost_levels_usd_per_oz": COSTS,
              "weekdays_is": n_is, "weekdays_oos": n_oos, "orb_sessions_skipped_missing_data": skipped,
              "variants": {}, "walk_forward": {}}
    all_trades = []
    for v, tr in variants.items():
        is_tr, oos_tr = split(tr)
        entry = {"is": {c: metrics(is_tr, cv, n_is) for c, cv in COSTS.items()},
                 "oos": {c: metrics(oos_tr, cv, n_oos) for c, cv in COSTS.items()},
                 "oos_yearly_expectancy_base": yearly(oos_tr, COSTS["base"])}
        yrs = [x for y, x in entry["oos_yearly_expectancy_base"].items()]
        entry["oos_share_profitable_years"] = round(sum(1 for x in yrs if x > 0) / len(yrs), 2) if yrs else None
        m = entry["oos"]["base"]
        entry["evidence_of_edge"] = bool(m.get("expectancy_r", 0) > 0 and (m.get("t_stat") or 0) >= 2.0 and
                                         (m.get("profit_factor") or 0) >= 1.10 and
                                         (entry["oos_share_profitable_years"] or 0) >= 0.60)
        report["variants"][v] = entry
        t = tr.copy()
        t["variant"] = v
        all_trades.append(t)
    for s in ("S2", "S3"):
        for k in (1, 3, 5):
            gk = {key: first_k(tr, k) for key, tr in grid_runs[s].items()}
            oos, rows = walk_forward(gk)
            m = metrics(oos, COSTS["base"], None or 1)
            m["trades_per_day"] = None
            mean_train = float(np.mean([r["train_expectancy_r"] for r in rows])) if rows else float("nan")
            report["walk_forward"][f"{s}-k{k}"] = {
                "windows": rows, "wfa_oos_base": m,
                "mean_train_expectancy_r": round(mean_train, 4),
                # efficiency is only meaningful when the selected combinations were profitable in training
                "wfa_efficiency": round(m.get("expectancy_r", float("nan")) / mean_train, 3) if mean_train > 0 else None,
                "passes_wfa_criterion": bool(m.get("expectancy_r", 0) > 0)}
            if len(oos):
                o = oos.drop(columns="wfa_combo")
                o["variant"] = f"WFA-{s}-k{k}"
                all_trades.append(o)
        for v in (f"{s}-k1", f"{s}-k3", f"{s}-k5"):
            report["variants"][v]["evidence_of_edge"] = bool(report["variants"][v]["evidence_of_edge"] and
                                                             report["walk_forward"][v]["passes_wfa_criterion"])
    trades = pd.concat(all_trades, ignore_index=True)
    trades.to_parquet(work / "baseline_trades.parquet")
    res.mkdir(parents=True, exist_ok=True)
    (res / "baseline_backtests.json").write_text(json.dumps(report, indent=1))
    hdr = f"{'variant':10s} {'split':4s} {'trades':>7s} {'t/day':>6s} {'win%':>6s} {'expR':>8s} {'PF':>6s} {'t':>6s} {'maxL':>5s} {'stop$':>6s}"
    print(hdr)
    for v, e in report["variants"].items():
        for sp in ("is", "oos"):
            m = e[sp]["base"]
            print(f"{v:10s} {sp:4s} {m['trades']:7d} {m['trades_per_day']:6.2f} {m['win_rate']*100:6.1f} "
                  f"{m['expectancy_r']:8.4f} {m['profit_factor'] or 0:6.2f} {m['t_stat'] or 0:6.2f} "
                  f"{m['max_consecutive_losses']:5d} {m['median_stop_usd']:6.2f}")
        print(f"{'':10s} OOS years>0: {e['oos_share_profitable_years']}  gross/low/high cost expR: "
              f"{e['oos']['gross']['expectancy_r']} / {e['oos']['low']['expectancy_r']} / {e['oos']['high']['expectancy_r']}"
              f"  IS gross: {e['is']['gross']['expectancy_r']}  edge: {e['evidence_of_edge']}")
    for v, w in report["walk_forward"].items():
        m = w["wfa_oos_base"]
        print(f"WFA {v:6s} trades {m['trades']:6d} expR {m['expectancy_r']:8.4f} PF {m['profit_factor']} "
              f"t {m['t_stat']} mean-train {w['mean_train_expectancy_r']} eff {w['wfa_efficiency']}")


if __name__ == "__main__":
    main()
