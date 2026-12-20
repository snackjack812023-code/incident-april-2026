# AURUM AI CAPITAL

AI-assisted proprietary trading research system for **XAUUSD (gold)** on **MetaTrader 5**, run under strict,
deterministic risk governance.

> **Status: V2.0 blueprint (Multi-Risk Growth Research System): documents and offline research only, awaiting CEO
> approval.** Phase 2 has not started.
>
> **Mode: DEMO ONLY.** No trading account is connected, no order can be sent, and live trading is disabled by design.
> Every risk profile above Conservative is limited to BACKTEST, SIMULATION and DEMO.
>
> **$300 → $6,000 in 6 months is a research target, not a guaranteed return.** The feasibility study found no
> evidence-backed way to reach it ([research/FEASIBILITY_STUDY.md](research/FEASIBILITY_STUDY.md)).
> Nothing in this repository is financial advice.

## สรุปสำหรับ CEO

- V2.0 ปรับระบบเป็น Multi-Risk Growth Research System: Risk Profile 4 ระดับ, Dynamic Position Sizing,
  Multi-Session Trading Engine และชุดการป้องกันความเสี่ยง ทั้งหมดใช้ได้เฉพาะ Backtest, Simulation และ Demo
- ผลการศึกษาความเป็นไปได้ (Monte Carlo 10,000 เส้นทางต่อ Configuration) จากผลการเทรดจริงของกลยุทธ์พื้นฐาน:
  โอกาสถึง $6,000 ใน 6 เดือนเท่ากับ 0.00% ในทุก Configuration ที่นโยบายอนุญาต (360 แบบ)
- กลยุทธ์พื้นฐานที่ลงทะเบียนล่วงหน้าทั้ง 9 แบบยังไม่มี Edge หลังหักต้นทุน เป้าหมายจะมีโอกาสราว 10%
  ก็ต่อเมื่อมี Edge สุทธิประมาณ +0.25R ต่อเทรดที่ 3–5 เทรดต่อวัน ซึ่งเทียบเท่า Sharpe Ratio ราว 5.5–7
- ยังไม่มีโค้ดสำหรับเทรด และยังไม่ได้เชื่อมต่อ MT5 หรือบัญชีใด ๆ
- ตรวจความครบถ้วนอัตโนมัติด้วยคำสั่ง `python scripts/verify_phase1.py`
- เอกสารเสนออนุมัติ (ภาษาไทย): [docs/reports/REVISED_PROJECT_BLUEPRINT_V2.md](docs/reports/REVISED_PROJECT_BLUEPRINT_V2.md)
- รายงานตรวจความปลอดภัยของ Repository (ภาษาไทย):
  [docs/reports/REPOSITORY_SECURITY_AUDIT_2026-12-20.md](docs/reports/REPOSITORY_SECURITY_AUDIT_2026-12-20.md)
- ระยะที่ 2 จะเริ่มหลังจาก CEO อนุมัติ และเปลี่ยน Repository เป็น Private แล้วเท่านั้น

## Documents

| ID | Document | Purpose |
|---|---|---|
| AURUM-DOC-001 | [Project Charter](docs/PROJECT_CHARTER.md) | Objectives, feasibility (quant reality check), scope, governance, risks |
| AURUM-DOC-002 | [Company Policy](docs/COMPANY_POLICY.md) | Trading Policy TP-01 … TP-36, NO TRADE codes, AI, financial and data policies |
| AURUM-DOC-003 | [System Architecture](docs/SYSTEM_ARCHITECTURE.md) | Modules, Risk Engine, sizing, execution safety, AI layer, dashboard, fail-safe matrix |
| AURUM-DOC-004 | [Agent Roles](docs/AGENT_ROLES.md) | The 17 AI agents, MVP agent specifications, output schemas, authority limits |
| AURUM-DOC-005 | [Database Schema](docs/DATABASE_SCHEMA.md) | SQLite DDL with integrity triggers, risk experiments, hash-chained audit log |
| AURUM-DOC-006 | [Development Roadmap](docs/DEVELOPMENT_ROADMAP.md) | Phases 1–9 with acceptance criteria and CEO gates |
| AURUM-DOC-007 | [Security Policy](docs/SECURITY_POLICY.md) | Threat model, secrets management, repository audit, incident response |
| AURUM-DOC-008 | [Test Plan](docs/TEST_PLAN.md) | Test strategy, policy-to-test traceability, fault-injection matrix |
| AURUM-DOC-009 | [Risk Management Policy](docs/RISK_MANAGEMENT_POLICY.md) | Risk profiles, experiments, dynamic sizing, protection stack RMP-01 … RMP-20 |
| AURUM-DOC-010 | [Trading Strategy](docs/TRADING_STRATEGY.md) | Strategy lifecycle, Multi-Session Trading Engine, baseline results |
| AURUM-DOC-011 | [Financial Plan](docs/FINANCIAL_PLAN.md) | Research target, scenarios, costs, AI budget, alternatives, capital policy |
| AURUM-RES-001 | [Research Protocol](research/PROTOCOL.md) | Pre-registered rules for the baseline study |
| AURUM-RES-002 | [Feasibility Study](research/FEASIBILITY_STUDY.md) | Backtests, walk-forward and Monte Carlo results for the V2.0 target |
| AURUM-RPT-V2 | [Revised Project Blueprint V2.0](docs/reports/REVISED_PROJECT_BLUEPRINT_V2.md) | Results, limitations, risks, recommendations and CEO decisions (Thai) |
| AURUM-RPT-SEC | [Repository Security Audit](docs/reports/REPOSITORY_SECURITY_AUDIT_2026-12-20.md) | Audit of the hosting repository and its history (Thai) |
| AURUM-RPT-P1 | [Phase 1 Completion Report](docs/reports/PHASE_1_COMPLETION_REPORT.md) | Phase 1 results (Thai; superseded by the V2.0 blueprint) |
| — | [Trading policy file](config/trading_policy.toml) | Machine-readable policy v2.0.0 (draft, hash-verified from Phase 2) |

## Non-Negotiable Trading Rules (summary)

| Rule | Limit |
|---|---|
| Mode | **DEMO only**; live trading is never enabled automatically; no risk increase on any real-money account |
| Risk profiles | Conservative 0.5%, Balanced 1%, Aggressive 2%, Extreme Research 3–5% per trade; above Conservative only through a CEO-approved experiment in BACKTEST, SIMULATION or DEMO |
| Default | Without an approved experiment: 0.5% risk, 1 entry per day, 1 open position, 5% drawdown limit |
| Hard ceilings (code) | 5% risk per trade, 5 entries per day, 3 open positions, 6% aggregate open risk, 10% daily loss limit, 30% drawdown limit |
| Sizing | Dynamic from equity, stop distance, volatility, margin and the broker's contract data; no fixed lots; lot rounded down; below the minimum lot → NO TRADE; the stop is never tightened to make an order fit |
| Protection | Daily loss limit, aggregate open-risk cap, risk reduction as drawdown grows, profit lock, cooldown after 3 losses, Emergency Stop, halt and flatten at the drawdown limit |
| Stop loss | **Mandatory** on every order; **never widened** |
| Forbidden | Martingale, revenge trading, averaging down, hedging, raising risk to recover losses |
| Data | Incomplete or stale data, or excessive risk → **NO TRADE** |
| AI | Advisory only: cannot change the policy, cannot bypass the Risk Engine, cannot select or change a risk profile, never originates a trade; event-driven; budget ≤ $0.50 per day and ≤ $5.00 per month |
| Risk Engine | Deterministic code with **veto power** |

Full definitions: [COMPANY_POLICY.md](docs/COMPANY_POLICY.md) and [RISK_MANAGEMENT_POLICY.md](docs/RISK_MANAGEMENT_POLICY.md).

## Architecture at a Glance

```mermaid
flowchart LR
    MD["Market data and calendar (MT5 demo)"] --> SE["Deterministic strategy"]
    SE --> AI["AI committee (advisory, event-driven)"]
    AI --> RE["Risk Engine and sizing (deterministic, veto)"]
    EXP["CEO-approved risk experiment"] --> RE
    RE --> HA["CEO approval (dashboard)"]
    HA --> EX["Execution (MT5 DEMO only)"]
    EX --> AU["Audit log, journal, reports"]
```

Two processes: `aurum-core` (no inbound network; holds MT5 and AI access) and `aurum-api` (dashboard on
`127.0.0.1`). They communicate only through the SQLite database. Details: [SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md).

## Roadmap

| Phase | Name | Status |
|---|---|---|
| 1 | Foundation & Architecture (V2.0 revision and feasibility research) | Delivered, awaiting CEO approval |
| 2 | Market Data & Database | Not started (needs CEO approval and a private repository) |
| 3 | AI Agent MVP | Not started |
| 4 | Strategy & Risk Engine | Not started |
| 5 | Backtesting & Research Lab | Not started |
| 6 | Demo Execution | Not started |
| 7 | CEO Dashboard & Reporting | Not started |
| 8 | Security, Testing & Audit | Not started |
| 9 | Forward Testing & Evaluation | Not started |

## Verify the Blueprint

Requires Python 3.11 or newer (standard library only). The script connects to nothing.

```bash
python scripts/verify_phase1.py
```

Exit code `0` means every check passed. It checks the documents and research files, the policy file against the CEO
mandate, `.env.example` and `.gitignore`, scans for secrets and e-mail addresses, checks links, confirms that no code
touches MetaTrader 5, compiles the database schema, runs the database integrity tests TC-DB-001 … TC-DB-019 and checks
the headline figures of the feasibility study against the result files.

The research results can be reproduced with the commands in [research/README.md](research/README.md). That needs
Python with pandas, numpy and pyarrow, and downloads public third-party data.

## Configuration and Secrets

- Copy `.env.example` to `.env` **on the host only**, then fill it in there. `.env` is git-ignored.
- Secrets live only in environment variables: never in code, the database, logs, prompts, chat or Git
  ([SECURITY_POLICY.md §5](docs/SECURITY_POLICY.md)).
- Never send an API key or password to an AI model, including development assistants.
- Settings may only make the policy stricter: code constants > `config/trading_policy.toml` > experiment record > `.env`.

## Repository Layout

```text
AURUM_AI_CAPITAL/
├── README.md
├── .env.example                # configuration template, placeholders only
├── .gitignore
├── config/
│   └── trading_policy.toml     # machine-readable Trading Policy v2.0.0 (draft)
├── docs/                       # governance, architecture and policy documents
│   └── reports/                # reports to the CEO (Thai)
├── research/                   # pre-registered protocol, study, scripts and results (offline)
│   └── results/
└── scripts/
    └── verify_phase1.py        # blueprint verification
```

The planned structure for later phases is in [SYSTEM_ARCHITECTURE.md §21](docs/SYSTEM_ARCHITECTURE.md).

## Governance

- The Founder & CEO approves every phase gate, every policy change, every strategy version and every risk experiment.
- No phase starts before the previous gate is approved ([DEVELOPMENT_ROADMAP.md](docs/DEVELOPMENT_ROADMAP.md)).
- Documentation is in English; reports to the CEO are in Thai.
