# AURUM AI CAPITAL

AI-assisted proprietary trading research system for **XAUUSD (gold)** on **MetaTrader 5**, run under strict,
deterministic risk governance.

> **Status: Phase 1 (Foundation & Architecture) delivered as documentation only, awaiting CEO approval.**
>
> **Mode: DEMO ONLY.** No trading account is connected, no order can be sent, and live trading is disabled by design.
> The long-term goal of growing $300 to $6,000 is an aspiration, **not a guaranteed return**.
> Nothing in this repository is financial advice.

## สรุปสำหรับ CEO

- ระยะที่ 1 ส่งมอบเอกสารกำกับดูแล นโยบายการเทรด สถาปัตยกรรม ฐานข้อมูล ความปลอดภัย และแผนการทดสอบ
- ยังไม่มีโค้ดสำหรับเทรด และยังไม่ได้เชื่อมต่อ MT5 หรือบัญชีใด ๆ
- ตรวจความครบถ้วนอัตโนมัติได้ด้วยคำสั่ง `python scripts/verify_phase1.py`
- รายงานผลระยะที่ 1 (ภาษาไทย): [docs/reports/PHASE_1_COMPLETION_REPORT.md](docs/reports/PHASE_1_COMPLETION_REPORT.md)
- ระยะที่ 2 จะเริ่มหลังจาก CEO อนุมัติแล้วเท่านั้น

## Documents

| ID | Document | Purpose |
|---|---|---|
| AURUM-DOC-001 | [Project Charter](docs/PROJECT_CHARTER.md) | Objectives, feasibility (quant reality check), scope, governance, risks |
| AURUM-DOC-002 | [Company Policy](docs/COMPANY_POLICY.md) | Trading Policy TP-01 … TP-29, NO TRADE codes, AI, financial and data policies |
| AURUM-DOC-003 | [System Architecture](docs/SYSTEM_ARCHITECTURE.md) | Modules, Risk Engine, execution safety, AI layer, dashboard, fail-safe matrix |
| AURUM-DOC-004 | [Agent Roles](docs/AGENT_ROLES.md) | The 17 AI agents, MVP agent specifications, output schemas, authority limits |
| AURUM-DOC-005 | [Database Schema](docs/DATABASE_SCHEMA.md) | SQLite DDL with integrity triggers, hash-chained audit log |
| AURUM-DOC-006 | [Development Roadmap](docs/DEVELOPMENT_ROADMAP.md) | Phases 1–9 with acceptance criteria and CEO gates |
| AURUM-DOC-007 | [Security Policy](docs/SECURITY_POLICY.md) | Threat model, secrets management, host hardening, incident response |
| AURUM-DOC-008 | [Test Plan](docs/TEST_PLAN.md) | Test strategy, policy-to-test traceability, fault-injection matrix |
| AURUM-RPT-P1 | [Phase 1 Completion Report](docs/reports/PHASE_1_COMPLETION_REPORT.md) | Results, gaps, risks and decisions required (Thai) |
| — | [Trading policy file](config/trading_policy.toml) | Machine-readable policy (draft, hash-verified from Phase 2) |

## Non-Negotiable Trading Rules (summary)

| Rule | Limit |
|---|---|
| Trades | At most **1 new trade per trading day**; at most 1 open position |
| Risk | Default **0.5%** per trade; hard maximum **1%** (code constant) |
| Stop loss | **Mandatory** on every order; **never widened** |
| Forbidden | Martingale, revenge trading, averaging down |
| Drawdown | **5%** from the equity high-water mark → halt and flatten; CEO-only resume |
| Data | Incomplete or stale data, or excessive risk → **NO TRADE** |
| Broker data | Contract size, tick value, volume step, minimum lot, spread, commission and margin verified from the broker |
| AI | Advisory only: cannot change the policy, cannot bypass the Risk Engine, never originates a trade |
| Risk Engine | Deterministic code with **veto power** |
| Mode | **DEMO only**; live trading is never enabled automatically |

Full definitions: [COMPANY_POLICY.md](docs/COMPANY_POLICY.md).

## Architecture at a Glance

```mermaid
flowchart LR
    MD["Market data and calendar (MT5 demo)"] --> SE["Deterministic strategy"]
    SE --> AI["AI committee (advisory)"]
    AI --> RE["Risk Engine (deterministic, veto)"]
    RE --> HA["CEO approval (dashboard)"]
    HA --> EX["Execution (MT5 DEMO only)"]
    EX --> AU["Audit log, journal, reports"]
```

Two processes: `aurum-core` (no inbound network; holds MT5 and AI access) and `aurum-api` (dashboard on
`127.0.0.1`). They communicate only through the SQLite database. Details: [SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md).

## Roadmap

| Phase | Name | Status |
|---|---|---|
| 1 | Foundation & Architecture | Delivered, awaiting CEO approval |
| 2 | Market Data & Database | Not started (needs CEO approval) |
| 3 | AI Agent MVP | Not started |
| 4 | Strategy & Risk Engine | Not started |
| 5 | Backtesting | Not started |
| 6 | Demo Execution | Not started |
| 7 | CEO Dashboard & Reporting | Not started |
| 8 | Security, Testing & Audit | Not started |
| 9 | Forward Testing & Evaluation | Not started |

## Verify Phase 1

Requires Python 3.11 or newer (standard library only). The script connects to nothing.

```bash
python scripts/verify_phase1.py
```

Exit code `0` means every check passed. It checks the documents, the policy file against the CEO mandate,
`.env.example` and `.gitignore`, scans for secrets and e-mail addresses, checks links, confirms that no code touches
MetaTrader 5, compiles the database schema and runs the database integrity tests TC-DB-001 … TC-DB-015.

## Configuration and Secrets

- Copy `.env.example` to `.env` **on the host only**, then fill it in there. `.env` is git-ignored.
- Secrets live only in environment variables: never in code, the database, logs, prompts, chat or Git
  ([SECURITY_POLICY.md §5](docs/SECURITY_POLICY.md)).
- Never send an API key or password to an AI model, including development assistants.
- Settings may only make the policy stricter: code constants > `config/trading_policy.toml` > `.env`.

## Repository Layout

```text
AURUM_AI_CAPITAL/
├── README.md
├── .env.example                # configuration template, placeholders only
├── .gitignore
├── config/
│   └── trading_policy.toml     # machine-readable Trading Policy (draft)
├── docs/                       # Phase 1 documents
│   └── reports/                # phase completion reports (Thai)
└── scripts/
    └── verify_phase1.py        # Phase 1 verification
```

The planned structure for later phases is in [SYSTEM_ARCHITECTURE.md §21](docs/SYSTEM_ARCHITECTURE.md).

## Governance

- The Founder & CEO approves every phase gate, every policy change and every strategy version.
- No phase starts before the previous gate is approved ([DEVELOPMENT_ROADMAP.md](docs/DEVELOPMENT_ROADMAP.md)).
- Documentation is in English; reports to the CEO are in Thai.
