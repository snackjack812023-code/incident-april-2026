#!/usr/bin/env python3
"""AURUM AI CAPITAL - research: prepare and validate public XAUUSD data.

Third-party data, NOT broker-verified. Used only for the V2.0 feasibility study; every result
derived from it must be re-run on the selected broker's own MT5 data in Phase 2 / Phase 5.

Inputs (downloaded by the operator; never committed):
  --histdata DIR   HistData-format M1 files  DAT_MT_XAUUSD_M1_<YYYY>.csv (EST, UTC-5, no DST)
  --kaggle DIR     independent cross-check set: XAU_1h_data.jsonl (time zone unknown)
  --ticks DIR      sample of broker tick files *.parquet with bid/ask columns (broker server time)
Outputs:
  --work DIR       resampled bars m5/m15/h1/d1 .parquet (UTC; trading day ends 22:00 UTC)
  --results DIR    data_quality.json, volatility_spreads.json (aggregated statistics only)

Connects to nothing. Requires pandas, numpy, pyarrow.
"""
import argparse
import json
import pathlib

import numpy as np
import pandas as pd

DAY_BOUNDARY_SHIFT = pd.Timedelta(hours=2)  # 22:00 UTC (17:00 EST) + 2 h = next calendar day 00:00


def load_histdata(path):
    files = sorted(pathlib.Path(path).glob("DAT_MT_XAUUSD_M1_*.csv"))
    if not files:
        raise SystemExit(f"no HistData files in {path}")
    parts = [pd.read_csv(f, header=None, names=["d", "t", "open", "high", "low", "close", "vol"],
                         dtype={"d": str, "t": str}) for f in files]
    raw = pd.concat(parts, ignore_index=True)
    ts = pd.to_datetime(raw["d"] + " " + raw["t"], format="%Y.%m.%d %H:%M") + pd.Timedelta(hours=5)
    df = raw[["open", "high", "low", "close"]].astype(float)
    df.index = pd.DatetimeIndex(ts, tz="UTC", name="ts")
    return df, [f.name for f in files]


def validate(df):
    q = {"rows": int(len(df)), "first_utc": str(df.index[0]), "last_utc": str(df.index[-1])}
    q["duplicate_timestamps"] = int(df.index.duplicated().sum())
    # resolution-independent time differences (pandas may store s, ms, us or ns)
    q["unsorted_steps"] = int((df.index.to_series().diff().dt.total_seconds() < 0).sum())
    df = df[~df.index.duplicated(keep="first")].sort_index()
    q["ohlc_violations"] = int(((df.high < df[["open", "close"]].max(axis=1)) |
                                (df.low > df[["open", "close"]].min(axis=1)) | (df.low <= 0)).sum())
    gap_min = df.index.to_series().diff().dt.total_seconds().values[1:] / 60.0
    r = np.abs(np.diff(np.log(df.close.values)))
    q["spikes_gt_2pct_within_5min"] = int(((r > 0.02) & (gap_min <= 5)).sum())
    # classify gaps longer than 30 minutes
    starts = df.index[:-1]
    long_gap = gap_min > 30
    weekend = long_gap & (gap_min >= 24 * 60)  # Friday close to Sunday open, holidays
    daily_break = long_gap & ~weekend & (starts.hour.isin([20, 21, 22]))
    q["gaps_gt_30min_total"] = int(long_gap.sum())
    q["gaps_weekend_or_holiday"] = int(weekend.sum())
    q["gaps_daily_break"] = int(daily_break.sum())
    q["gaps_unexpected"] = int((long_gap & ~weekend & ~daily_break).sum())
    q["bars_per_year"] = {str(k): int(v) for k, v in df.groupby(df.index.year).size().items()}
    return df, q


def resample(df, rule):
    o = df.resample(rule, label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    return o


def daily(df):
    s = df.copy()
    s.index = s.index + DAY_BOUNDARY_SHIFT
    d = resample(s, "1D")
    d.index = d.index.tz_convert(None).normalize()
    d = d[d.index.dayofweek < 5]  # Sunday-evening ticks belong to Monday's trading day
    return d


def atr(bars, n=14):
    prev = bars.close.shift(1)
    tr = pd.concat([bars.high - bars.low, (bars.high - prev).abs(), (bars.low - prev).abs()], axis=1).max(axis=1)
    return tr.rolling(n).mean()


def cross_check(h1, kaggle_dir):
    f = pathlib.Path(kaggle_dir) / "XAU_1h_data.jsonl"
    k = pd.read_json(f, lines=True)
    k.index = pd.to_datetime(k["Date"], format="%Y.%m.%d %H:%M")
    k = k[~k.index.duplicated()].sort_index()
    ref = h1.close.copy()
    ref.index = ref.index.tz_convert(None)
    out = {"kaggle_rows": int(len(k)), "kaggle_first": str(k.index[0]), "kaggle_last": str(k.index[-1])}
    months, offsets, mad, mad_bps = [], [], [], []
    k15 = k[k.index >= "2015-01-01"]
    for (y, m), grp in k15.groupby([k15.index.year, k15.index.month]):
        best = None
        for off in range(-6, 7):  # kaggle_time - off hours = UTC
            shifted = grp.Close.copy()
            shifted.index = shifted.index - pd.Timedelta(hours=off)
            j = pd.concat([shifted, ref], axis=1, join="inner").dropna()
            if len(j) < 50:
                continue
            d = (j.iloc[:, 0] - j.iloc[:, 1]).abs()
            cand = (float(d.median()), off, float((d / j.iloc[:, 1]).median() * 1e4), len(j))
            if best is None or cand[0] < best[0]:
                best = cand
        if best:
            months.append(f"{y}-{m:02d}")
            offsets.append(best[1])
            mad.append(best[0])
            mad_bps.append(best[2])
    out["months_compared"] = len(months)
    out["offset_hours_distribution"] = {str(o): offsets.count(o) for o in sorted(set(offsets))}
    out["median_abs_close_diff_usd"] = round(float(np.median(mad)), 3)
    out["p95_monthly_median_abs_diff_usd"] = round(float(np.percentile(mad, 95)), 3)
    out["median_abs_close_diff_bps"] = round(float(np.median(mad_bps)), 2)
    out["worst_month"] = months[int(np.argmax(mad_bps))] if months else None
    out["worst_month_diff_bps"] = round(float(np.max(mad_bps)), 2) if months else None
    # return correlation at the most common offset
    off = max(set(offsets), key=offsets.count)
    kk = k.Close.copy()
    kk.index = kk.index - pd.Timedelta(hours=off)
    j = pd.concat([np.log(kk).diff(), np.log(ref).diff()], axis=1, join="inner").dropna()
    j = j[(j.abs() < 0.05).all(axis=1)]
    out["hourly_log_return_correlation"] = round(float(j.corr().iloc[0, 1]), 4)
    out["note"] = ("Per-month best offset absorbs broker-time DST shifts; small differences are expected "
                   "between feeds (bid vs mid, broker liquidity).")
    return out


def spread_stats(tick_dir):
    files = sorted(pathlib.Path(tick_dir).glob("*.parquet"))
    rows = []
    for f in files:
        t = pd.read_parquet(f, columns=["bid", "ask"])
        t = t[(t.bid > 0) & (t.ask >= t.bid)]
        s = (t.ask - t.bid)
        hours = t.index.hour
        rows.append(pd.DataFrame({"spread": s.values, "hour": hours, "file": f.name,
                                  "mid": ((t.ask + t.bid) / 2).values}))
    a = pd.concat(rows, ignore_index=True)
    by_hour = a.groupby("hour").spread.median()
    liquid = a[a.hour.isin(range(9, 22))]  # broker server time; roughly 07:00-19:00 UTC
    return {
        "files": len(files), "first_file": files[0].name, "last_file": files[-1].name, "ticks": int(len(a)),
        "median_spread_usd_all_ticks": round(float(a.spread.median()), 3),
        "p90_spread_usd_all_ticks": round(float(a.spread.quantile(0.9)), 3),
        "median_spread_usd_liquid_hours": round(float(liquid.spread.median()), 3),
        "p90_spread_usd_liquid_hours": round(float(liquid.spread.quantile(0.9)), 3),
        "median_spread_bps_liquid_hours": round(float((liquid.spread / liquid.mid).median() * 1e4), 3),
        "median_spread_by_server_hour_usd": {int(h): round(float(v), 3) for h, v in by_hour.items()},
        "note": "Tick-weighted. Server time of the source broker (not UTC). Raw-spread account; commission not included.",
    }


def volatility_stats(bars):
    out = {}
    for name, b in bars.items():
        a = atr(b)
        dfa = pd.DataFrame({"atr": a, "close": b.close}).dropna()
        per_year = {}
        for y, g in dfa.groupby(dfa.index.year):
            if y < 2019:
                continue
            per_year[str(y)] = {"median_atr_usd": round(float(g.atr.median()), 2),
                                "p25_atr_usd": round(float(g.atr.quantile(0.25)), 2),
                                "p75_atr_usd": round(float(g.atr.quantile(0.75)), 2),
                                "median_atr_pct": round(float((g.atr / g.close).median() * 100), 4),
                                "median_close": round(float(g.close.median()), 1)}
        out[name] = per_year
    d1 = bars["D1"]
    lr = np.log(d1.close).diff().dropna()
    out["annualised_vol_pct_by_year"] = {str(y): round(float(g.std() * np.sqrt(252) * 100), 1)
                                         for y, g in lr.groupby(lr.index.year)}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--histdata", required=True)
    ap.add_argument("--kaggle", required=True)
    ap.add_argument("--ticks", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--results", required=True)
    a = ap.parse_args()
    work, res = pathlib.Path(a.work), pathlib.Path(a.results)
    work.mkdir(parents=True, exist_ok=True)
    res.mkdir(parents=True, exist_ok=True)

    m1, files = load_histdata(a.histdata)
    m1, quality = validate(m1)
    quality["source_files"] = files
    bars = {"M5": resample(m1, "5min"), "M15": resample(m1, "15min"), "H1": resample(m1, "1h"), "D1": daily(m1)}
    for name, b in bars.items():
        b.to_parquet(work / f"{name.lower()}.parquet")
        quality[f"{name}_bars"] = int(len(b))
    quality["cross_check_kaggle_h1"] = cross_check(bars["H1"], a.kaggle)
    (res / "data_quality.json").write_text(json.dumps(quality, indent=1))

    vs = {"volatility": volatility_stats(bars), "spreads": spread_stats(a.ticks)}
    (res / "volatility_spreads.json").write_text(json.dumps(vs, indent=1))
    print(json.dumps({"quality": {k: v for k, v in quality.items() if k != "source_files"},
                      "volatility_2025": {k: v.get("2025") for k, v in vs["volatility"].items() if isinstance(v, dict)},
                      "spreads": {k: v for k, v in vs["spreads"].items() if k != "median_spread_by_server_hour_usd"}},
                     indent=1))


if __name__ == "__main__":
    main()
