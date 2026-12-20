# Research — V2.0 Feasibility Study

Offline research for CEO Directive V2.0, item 5. Nothing here connects to a broker, places an order or
calls an AI API. The scripts read third-party market data, which is never committed, and write
aggregated statistics to [results/](results/).

| File | Purpose |
|---|---|
| [PROTOCOL.md](PROTOCOL.md) | AURUM-RES-001: pre-registered hypotheses, variants, costs and pass criteria. Committed before any result was computed |
| [FEASIBILITY_STUDY.md](FEASIBILITY_STUDY.md) | AURUM-RES-002: results, limitations and conclusions |
| [data_prep.py](data_prep.py) | Loads and validates M1 data, resamples to M5/M15/H1/D1 (UTC), cross-checks against an independent H1 set, measures volatility and spreads |
| [backtest_baselines.py](backtest_baselines.py) | Pre-registered baseline backtests: in-sample, out-of-sample, walk-forward, at four cost levels |
| [monte_carlo.py](monte_carlo.py) | 10,000 paths per configuration: parametric grid, bootstrap of observed trades, sensitivities, required edge, alternatives |
| [summarize_results.py](summarize_results.py) | Builds `results/feasibility_summary.json` and prints the headline tables |
| [results/](results/) | Outputs (aggregated statistics only; no market data) |

## Inputs (third-party, not broker-verified)

Download into a new, empty directory **outside the repository**, for example `~/aurum-research/raw`:

| Folder | Source (Hugging Face dataset) | Files |
|---|---|---|
| `raw/histdata` | `fokan/xauusd-2009-2026` | `DAT_MT_XAUUSD_M1_2015.csv` … `DAT_MT_XAUUSD_M1_2025.csv`, `DAT_MT_XAUUSD_M1_202601.csv` |
| `raw/kaggle` | `ZombitX64/xauusd-gold-price-historical-data-2004-2025` | `XAU_1h_data.jsonl` |
| `raw/ticks` | `Snail000/Tickmill-XAUUSD-Ticks` | 26 daily files `ticks/XAUUSD_<date>.parquet`, dates 20250602, 20250609, 20250616, 20250623, 20250630, 20250707, 20250714, 20250721, 20250728, 20250804, 20250811, 20250818, 20250825, 20250901, 20250908, 20250915, 20250922, 20250929, 20251006, 20251013, 20251020, 20251027, 20251103, 20251110, 20251117, 20251127 |

These datasets are published by third parties. Check each dataset's licence and terms before use. The
company does not redistribute them, and no conclusion from them is valid for trading until it has been
re-run on the selected broker's own MT5 history, spreads and commissions (Phase 5).

## Reproduction

Python 3.11 or newer with pandas, numpy and pyarrow. The study ran on Python 3.13.18, pandas 3.0.5,
numpy 2.5.3 and pyarrow 26.0.1. Run from this folder, with `-I` so that no code is loaded from the data
folders. Keep `WORK` outside the repository:

```bash
RAW=~/aurum-research/raw
WORK=~/aurum-research/work
python3 -I data_prep.py --histdata "$RAW/histdata" --kaggle "$RAW/kaggle" --ticks "$RAW/ticks" \
    --work "$WORK" --results results
python3 -I backtest_baselines.py --work "$WORK" --results results
python3 -I monte_carlo.py --work "$WORK" --results results --paths 10000   # about 15 minutes
python3 -I summarize_results.py --results results
```

All random draws use fixed seeds (Monte Carlo seed 20261220). A re-run on the same inputs and library
versions should therefore reproduce the published files, except the run time recorded in
`mc_meta.json`.

## Outputs

| File | Content |
|---|---|
| `data_quality.json` | Row counts, duplicates, gaps, spikes, cross-check against the independent H1 set |
| `volatility_spreads.json` | ATR by timeframe and year, annualised volatility, spread distribution |
| `baseline_backtests.json` | Per variant and cost level: trades, win rate, expectancy, profit factor, t-statistic, yearly results; walk-forward windows |
| `mc_parametric_grid.csv` | 1,800 configurations: edge × trades per day × risk × drawdown limit × rule set |
| `mc_bootstrap.csv` | 1,080 configurations: 15 observed trade sets × risk × drawdown limit × rule set |
| `mc_sensitivities.csv` | 204 configurations: payoff and win rate, account type, within-day clustering |
| `mc_required_edge.csv` | Smallest edge for a 10% and a 50% chance of reaching the target |
| `mc_alternatives.csv` | 104 configurations: longer horizon, more capital, lower target |
| `mc_meta.json` | Every constant of the Monte Carlo run, configuration counts and run time |
| `feasibility_summary.json` | Headline figures used in FEASIBILITY_STUDY.md |

Only rows with `permitted_by_policy = True` describe what the V2.0 policy allows. Read the other rows
as references.
