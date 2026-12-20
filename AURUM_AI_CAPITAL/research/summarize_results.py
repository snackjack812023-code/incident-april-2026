#!/usr/bin/env python3
"""AURUM AI CAPITAL - research: summarise the Monte Carlo outputs for FEASIBILITY_STUDY.md.

Reads results/mc_*.csv and results/baseline_backtests.json, writes results/feasibility_summary.json and prints
the tables used in the study. Deterministic: no randomness, no network.

Usage: python3 -I summarize_results.py --results DIR
"""
import argparse
import json
import math
import pathlib

import pandas as pd

E0, TARGET, DAYS = 300.0, 6000.0, 126
METRICS = ["p_reach", "p_ruin", "p_profit_lock", "p_loss", "p_half_capital_lost", "median_end", "mean_end",
           "p05_end", "p01_end", "worst_end", "median_maxdd", "p95_maxdd", "expected_net_profit",
           "median_longest_underwater_days", "p95_longest_underwater_days", "median_sharpe",
           "median_return_over_median_dd", "mean_trades"]


def implied_sharpe(edge, payoff, trades_per_day):
    """Annualised Sharpe ratio of a stream of independent trades with net expectancy `edge` (R) and a
    win of `payoff` R versus a loss of 1 R, at `trades_per_day` trades on 252 days."""
    p = (edge + 1.0) / (payoff + 1.0)
    var = p * (payoff - edge) ** 2 + (1 - p) * (1 + edge) ** 2
    return edge / math.sqrt(var) * math.sqrt(252 * trades_per_day)


def records(df, cols):
    out = []
    for row in df[cols].to_dict("records"):
        out.append({k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in row.items()})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", required=True)
    res = pathlib.Path(ap.parse_args().results)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    pd.set_option("display.max_rows", 500)

    grid = pd.read_csv(res / "mc_parametric_grid.csv")
    boot = pd.read_csv(res / "mc_bootstrap.csv")
    req = pd.read_csv(res / "mc_required_edge.csv")
    sens = pd.read_csv(res / "mc_sensitivities.csv")
    alt = pd.read_csv(res / "mc_alternatives.csv")
    meta = json.loads((res / "mc_meta.json").read_text())
    summary = {"meta": meta, "required_daily_growth_pct": round(((TARGET / E0) ** (1 / DAYS) - 1) * 100, 3)}

    # 1. Bootstrap from the observed out-of-sample trades: the evidence-based view
    permitted_boot = boot[boot.permitted_by_policy]
    summary["bootstrap_max_p_reach_all"] = float(boot.p_reach.max())
    summary["bootstrap_max_p_reach_permitted"] = float(permitted_boot.p_reach.max())
    by_variant = (permitted_boot.groupby("variant")
                  .agg(oos_net_edge_r=("oos_net_edge_r", "first"), trades_per_day=("trades_per_day", "first"),
                       max_p_reach=("p_reach", "max"), min_p_loss=("p_loss", "min"), max_p_loss=("p_loss", "max"),
                       best_median_end=("median_end", "max")).reset_index())
    summary["bootstrap_by_variant"] = records(by_variant, list(by_variant.columns))
    print("Bootstrap, permitted configurations, by variant\n", by_variant.to_string(index=False), "\n")
    focus = permitted_boot[permitted_boot.variant.isin(["S1-L", "S2-k1", "S2-k5", "S3-k5"])]
    focus = focus[((focus.risk_pct == 0.5) & (focus.dd_limit_pct == 5)) | ((focus.risk_pct == 1) & (focus.dd_limit_pct == 10))
                  | ((focus.risk_pct == 2) & (focus.dd_limit_pct == 20)) | ((focus.risk_pct == 5) & (focus.dd_limit_pct == 30))]
    cols = ["variant", "risk_pct", "dd_limit_pct"] + METRICS
    summary["bootstrap_focus"] = records(focus, cols)
    print("Bootstrap focus table\n", focus[cols].round(4).to_string(index=False), "\n")

    # 2. Parametric grid: permitted configurations, representative rows
    pg = grid[grid.permitted_by_policy]
    best = pg.loc[pg.groupby("net_edge_r").p_reach.idxmax()]
    summary["grid_best_p_reach_by_edge"] = records(best, ["net_edge_r", "trades_per_day", "risk_pct", "dd_limit_pct"]
                                                   + METRICS)
    print("Grid: highest P(reach) per edge among permitted configurations\n",
          best[["net_edge_r", "trades_per_day", "risk_pct", "dd_limit_pct", "p_reach", "p_ruin", "p_profit_lock",
                "p_loss", "median_end", "p01_end", "median_maxdd", "median_sharpe"]].round(4).to_string(index=False), "\n")
    reps = []
    for (risk, dd) in [(0.5, 5), (1.0, 10), (2.0, 20), (3.0, 30), (5.0, 30)]:
        for k in (1, 3, 5):
            for e in (0.0, 0.10, 0.20, 0.30):
                row = pg[(pg.risk_pct == risk) & (pg.dd_limit_pct == dd) & (pg.trades_per_day == k) & (pg.net_edge_r == e)]
                reps.append(row)
    reps = pd.concat(reps)
    summary["grid_representative"] = records(reps, ["net_edge_r", "trades_per_day", "risk_pct", "dd_limit_pct"] + METRICS)
    print("Grid representative rows\n", reps[["net_edge_r", "trades_per_day", "risk_pct", "dd_limit_pct", "p_reach", "p_ruin",
                                             "p_loss", "median_end", "p01_end", "worst_end", "median_maxdd",
                                             "expected_net_profit", "median_longest_underwater_days",
                                             "median_sharpe"]].round(4).to_string(index=False), "\n")
    # protection effect: halt-only versus protected at the same settings
    pair = grid[(grid.dd_limit_pct == 20) & (grid.risk_pct == 2) & (grid.net_edge_r.isin([0.0, 0.2]))]
    summary["protection_effect"] = records(pair, ["net_edge_r", "trades_per_day", "rules", "p_reach", "p_ruin", "p_loss",
                                                  "median_end", "median_maxdd"])
    print("Protection effect (2% risk, DD 20%)\n", pair[["net_edge_r", "trades_per_day", "rules", "p_reach", "p_ruin", "p_loss",
                                                         "median_end", "median_maxdd"]].round(4).to_string(index=False), "\n")
    # ruin by profile and limit at zero and negative edge
    neg = pg[pg.net_edge_r.isin([-0.05, 0.0])].pivot_table(index=["net_edge_r", "risk_pct"], columns="dd_limit_pct",
                                                           values="p_ruin", aggfunc="max")
    print("Max P(ruin) across 1-5 trades/day, permitted configurations\n", neg.round(4).to_string(), "\n")
    summary["ruin_zero_negative_edge"] = {f"{e}|{r}": {str(c): (None if math.isnan(v) else float(v)) for c, v in row.items()}
                                          for (e, r), row in neg.iterrows()}

    # 3. Required edge, with the implied Sharpe ratio of the trade stream
    req = req.copy()
    req["implied_sharpe_p10"] = [round(implied_sharpe(e, 1.5, k), 1) if not math.isnan(e) else None
                                 for e, k in zip(req.net_edge_needed_for_p10, req.trades_per_day)]
    req["implied_sharpe_p50"] = [round(implied_sharpe(e, 1.5, k), 1) if not math.isnan(e) else None
                                 for e, k in zip(req.net_edge_needed_for_p50, req.trades_per_day)]
    summary["required_edge"] = records(req, list(req.columns))
    print("Required net edge\n", req.to_string(index=False), "\n")
    summary["implied_sharpe_reference"] = {f"edge {e} at {k}/day": round(implied_sharpe(e, 1.5, k), 2)
                                           for e in (0.05, 0.10, 0.20, 0.30) for k in (1, 3, 5)}
    print("Implied Sharpe reference\n", json.dumps(summary["implied_sharpe_reference"], indent=1), "\n")

    # 4. Sensitivities and alternatives
    summary["sensitivities"] = records(sens, list(sens.columns))
    summary["alternatives"] = records(alt, list(alt.columns))

    # 5. Baseline backtest headline
    bt = json.loads((res / "baseline_backtests.json").read_text())
    summary["baseline_oos_base"] = {v: {"trades": d["oos"]["base"]["trades"], "expectancy_r": d["oos"]["base"]["expectancy_r"],
                                        "gross_expectancy_r": d["oos"]["gross"]["expectancy_r"],
                                        "t_stat": d["oos"]["base"]["t_stat"], "evidence_of_edge": d["evidence_of_edge"]}
                                    for v, d in bt["variants"].items()}
    (res / "feasibility_summary.json").write_text(json.dumps(summary, indent=1, default=str))
    print("written:", res / "feasibility_summary.json")


if __name__ == "__main__":
    main()
