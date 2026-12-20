#!/usr/bin/env python3
"""AURUM AI CAPITAL - Phase 1 verification script (V2.0 blueprint).

Standard library only. Requires Python 3.11 or newer (tomllib).
It connects to nothing: no network, no MetaTrader 5, no AI provider, no trading account.

Checks
  V-01  Required files exist and are not empty ......................... AC-P1-01
  V-02  Document control headers (ID, version, status) ................. AC-P1-01
  V-03  Required sections and identifiers in each document ............ AC-P1-01
  V-04  TP-01..TP-36 and RMP-01..RMP-20 traceability ................... AC-P1-03
  V-05  Trading policy values match the CEO mandate V2.0 ............... AC-P1-02
  V-06  .env.example: placeholders only, safe defaults (TC-ENV-001) .... AC-P1-04
  V-07  .gitignore excludes secrets, runtime data and research inputs .. AC-P1-04
  V-08  No secrets or e-mail addresses in project files ................ AC-P1-04
  V-09  Relative Markdown links resolve ................................ AC-P1-01
  V-10  No MetaTrader5 import and no order functions in code ........... AC-P1-06
  V-11  Schema DDL compiles (STRICT tables, integrity, foreign keys) ... AC-P1-05
  V-12  Database integrity tests TC-DB-001..TC-DB-019 .................. AC-P1-05
  V-13  Feasibility-study headline figures match the result files ...... AC-P1-07

Usage:  python scripts/verify_phase1.py [--verbose]
Exit:   0 = all checks passed, 1 = at least one check failed, 2 = unsupported Python.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import sys
from collections.abc import Callable
from pathlib import Path

if sys.version_info < (3, 11):
    print("verify_phase1.py needs Python 3.11 or newer (tomllib).")
    sys.exit(2)

import tomllib  # noqa: E402  (imported after the version check on purpose)

ROOT = Path(__file__).resolve().parent.parent
SELF = Path(__file__).resolve()

CheckResult = tuple[list[str], list[str]]  # (problems, notes)
CHECKS: list[tuple[str, str, str, Callable[[], CheckResult]]] = []


def check(check_id: str, title: str, ac: str) -> Callable[[Callable[[], CheckResult]], Callable[[], CheckResult]]:
    def register(fn: Callable[[], CheckResult]) -> Callable[[], CheckResult]:
        CHECKS.append((check_id, title, ac, fn))
        return fn

    return register


def read(rel: str) -> str:
    path = ROOT / rel
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def ids(prefix: str, first: int, last: int, width: int = 2) -> list[str]:
    return [f"{prefix}{n:0{width}d}" for n in range(first, last + 1)]


SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "data", "logs", "backups", "runtime", "exports",
             ".pytest_cache", ".mypy_cache", ".ruff_cache", ".hypothesis", "node_modules"}


def project_files() -> list[Path]:
    files = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        files.append(path)
    return files


def text_of(path: Path) -> str | None:
    if path.stat().st_size > 2_000_000:
        return None
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


# ---------------------------------------------------------------------------------------------
# V-01 Required files
# ---------------------------------------------------------------------------------------------
REQUIRED_FILES = [
    "README.md",
    ".env.example",
    ".gitignore",
    "config/trading_policy.toml",
    "docs/PROJECT_CHARTER.md",
    "docs/COMPANY_POLICY.md",
    "docs/SYSTEM_ARCHITECTURE.md",
    "docs/AGENT_ROLES.md",
    "docs/DATABASE_SCHEMA.md",
    "docs/DEVELOPMENT_ROADMAP.md",
    "docs/SECURITY_POLICY.md",
    "docs/TEST_PLAN.md",
    "docs/RISK_MANAGEMENT_POLICY.md",
    "docs/TRADING_STRATEGY.md",
    "docs/FINANCIAL_PLAN.md",
    "docs/reports/PHASE_1_COMPLETION_REPORT.md",
    "docs/reports/REVISED_PROJECT_BLUEPRINT_V2.md",
    "docs/reports/REPOSITORY_SECURITY_AUDIT_2026-12-20.md",
    "research/README.md",
    "research/PROTOCOL.md",
    "research/FEASIBILITY_STUDY.md",
    "research/data_prep.py",
    "research/backtest_baselines.py",
    "research/monte_carlo.py",
    "research/summarize_results.py",
    "research/results/data_quality.json",
    "research/results/volatility_spreads.json",
    "research/results/baseline_backtests.json",
    "research/results/mc_meta.json",
    "research/results/mc_parametric_grid.csv",
    "research/results/mc_bootstrap.csv",
    "research/results/mc_required_edge.csv",
    "research/results/mc_sensitivities.csv",
    "research/results/mc_alternatives.csv",
    "research/results/feasibility_summary.json",
    "scripts/verify_phase1.py",
]


@check("V-01", "Required files exist and are not empty", "AC-P1-01")
def v01_required_files() -> CheckResult:
    problems = []
    for rel in REQUIRED_FILES:
        path = ROOT / rel
        if not path.is_file():
            problems.append(f"missing: {rel}")
        elif path.stat().st_size == 0:
            problems.append(f"empty: {rel}")
    return problems, [f"{len(REQUIRED_FILES)} files checked"]


# ---------------------------------------------------------------------------------------------
# V-02 Document control headers
# ---------------------------------------------------------------------------------------------
DOC_IDS = {
    "docs/PROJECT_CHARTER.md": "AURUM-DOC-001",
    "docs/COMPANY_POLICY.md": "AURUM-DOC-002",
    "docs/SYSTEM_ARCHITECTURE.md": "AURUM-DOC-003",
    "docs/AGENT_ROLES.md": "AURUM-DOC-004",
    "docs/DATABASE_SCHEMA.md": "AURUM-DOC-005",
    "docs/DEVELOPMENT_ROADMAP.md": "AURUM-DOC-006",
    "docs/SECURITY_POLICY.md": "AURUM-DOC-007",
    "docs/TEST_PLAN.md": "AURUM-DOC-008",
    "docs/RISK_MANAGEMENT_POLICY.md": "AURUM-DOC-009",
    "docs/TRADING_STRATEGY.md": "AURUM-DOC-010",
    "docs/FINANCIAL_PLAN.md": "AURUM-DOC-011",
    "research/PROTOCOL.md": "AURUM-RES-001",
    "research/FEASIBILITY_STUDY.md": "AURUM-RES-002",
    "docs/reports/PHASE_1_COMPLETION_REPORT.md": "AURUM-RPT-P1",
    "docs/reports/REVISED_PROJECT_BLUEPRINT_V2.md": "AURUM-RPT-V2",
    "docs/reports/REPOSITORY_SECURITY_AUDIT_2026-12-20.md": "AURUM-RPT-SEC",
}


@check("V-02", "Document control headers (ID, version, status)", "AC-P1-01")
def v02_headers() -> CheckResult:
    problems = []
    for rel, doc_id in DOC_IDS.items():
        text = read(rel)
        if not text:
            continue  # reported by V-01
        found = re.search(r"^\| Document ID \| (\S+) \|", text, re.M)
        if not found or found.group(1) != doc_id:
            problems.append(f"{rel}: Document ID must be {doc_id}")
        if not re.search(r"^\| Version \| \d+\.\d+\.\d+ \|", text, re.M):
            problems.append(f"{rel}: missing semantic version")
        if not re.search(r"^\| Status \| [^|]+ \|", text, re.M):
            problems.append(f"{rel}: missing status")
    return problems, [f"{len(DOC_IDS)} documents checked"]


# ---------------------------------------------------------------------------------------------
# V-03 Required sections and identifiers
# ---------------------------------------------------------------------------------------------
AGENTS = ["Chief of Staff", "CIO", "Quant Researcher", "Market Analyst", "Technical Analyst", "News Analyst",
          "Bull Analyst", "Bear Analyst", "Risk Manager", "Compliance Officer", "CTO", "Developer",
          "Data Engineer", "CFO", "Accounting", "Internal Auditor", "Performance Analyst"]

AC_COUNTS = {1: 8, 2: 14, 3: 10, 4: 9, 5: 8, 6: 11, 7: 9, 8: 8, 9: 7}

REQUIRED_CONTENT: dict[str, list[str]] = {
    "docs/PROJECT_CHARTER.md": ["## 4. Feasibility", "### 4.2", "### 5.2 Out of scope", "### 7.2 Phase-gate process",
                                "### 7.3", "## 13. Top Risks", "## 15. Approval", "research target"],
    "docs/COMPANY_POLICY.md": ids("TP-", 1, 36) + ids("NT-", 1, 27) + ids("AP-", 1, 14) + ids("FP-", 1, 9)
    + ids("DP-", 1, 7) + ["## 8. Emergency Stop Policy", "## 12. Policy Change Management"],
    "docs/SYSTEM_ARCHITECTURE.md": ids("ADR-", 1, 18, 3) + ids("RC-", 1, 28) + ids("RM-", 1, 3) + ids("F-", 1, 18)
    + ids("Q", 1, 10, 1) + ["## 7. Risk Management Engine", "### 8.2 Duplicate-order prevention",
                            "### 12.2 Structured outputs and validation", "### 12.5 Budget enforcement",
                            "### 12.7 Event-driven invocation and response cache",
                            "### 16.1 Emergency Stop mechanics", "### 16.2 Fail-safe matrix"],
    "docs/AGENT_ROLES.md": [f"| AG-{n:02d} | {name}" for n, name in enumerate(AGENTS, start=1)]
    + ids("U", 1, 12, 1),
    "docs/DATABASE_SCHEMA.md": ["```sql", "## 5. Integrity Rules Enforced by the Database", "risk_experiments",
                                "ai_response_cache"],
    "docs/DEVELOPMENT_ROADMAP.md": [f"### Phase {n} " for n in range(1, 10)]
    + [ac for phase, count in AC_COUNTS.items() for ac in ids(f"AC-P{phase}-", 1, count)]
    + ["Acceptance criterion", "## 4. Global Definition of Done"],
    "docs/SECURITY_POLICY.md": ["## 5. Secrets Management", "## 9. Host Hardening Checklist",
                                "### 10.4 Repository visibility and security audit",
                                "### 11.5 Live-trading multi-key arming", "## 15. Incident Response"]
    + ids("SM-", 1, 12) + ids("IAM-", 1, 10) + ids("H-", 1, 18) + ids("PB-", 1, 9) + ids("T-", 1, 17)
    + ids("LLM", 1, 10) + ["K1 ", "K2 ", "K3 ", "K4 ", "K5 "],
    "docs/TEST_PLAN.md": ["## 7. Coverage and Quality Gates", "## 8. Policy-to-Test Traceability Matrix",
                          "### 8.4 Risk-management tests", "## 10. Fault-Injection Matrix"]
    + ids("TC-FI-", 1, 18, 3) + ids("TC-DB-", 1, 19, 3) + ids("F-", 1, 18) + ids("P-RISK-", 1, 10)
    + ids("TC-RMP-", 1, 20, 3),
    "docs/RISK_MANAGEMENT_POLICY.md": [f"### {rule} " for rule in ids("RMP-", 1, 19)]
    + ["(RMP-20, TP-36)", "Scope lock", "Conservative", "Extreme Research"],
    "docs/TRADING_STRATEGY.md": ["## 5. Multi-Session Trading Engine", "## 6. Baseline Research Results",
                                 "## 7. Implications for Phase 5 Strategy Research"],
    "docs/FINANCIAL_PLAN.md": ["## 3. The Research Target", "### 5.2 AI budget", "## 6. Re-framed Goals for CEO Decision",
                               "## 7. Capital Policy", "Research target, not a forecast"],
    "research/PROTOCOL.md": ["Pre-registered"],
    "research/FEASIBILITY_STUDY.md": ["## 1. Summary", "## 4. Backtest Results", "## 5. Monte Carlo Results",
                                      "## 7. Limitations", "## 8. Conclusions", "10,000"],
    "docs/reports/PHASE_1_COMPLETION_REPORT.md": ids("AC-P1-", 1, 8) + ["REVISED_PROJECT_BLUEPRINT_V2.md"],
    "docs/reports/REVISED_PROJECT_BLUEPRINT_V2.md": ids("D-", 1, 8) + ["LIVE", "DEMO", "Backtest"],
    "docs/reports/REPOSITORY_SECURITY_AUDIT_2026-12-20.md": ["Private", "PDPA"],
    "README.md": ["DEMO ONLY", "verify_phase1.py", "research target"],
}


@check("V-03", "Required sections and identifiers in each document", "AC-P1-01")
def v03_required_content() -> CheckResult:
    problems = []
    total = 0
    for rel, items in REQUIRED_CONTENT.items():
        text = read(rel)
        if not text:
            continue  # reported by V-01
        for item in items:
            total += 1
            if item not in text:
                problems.append(f"{rel}: missing '{item.strip()}'")
    return problems, [f"{total} required items checked"]


# ---------------------------------------------------------------------------------------------
# V-04 TP-01..TP-36 and RMP-01..RMP-20 traceability
# ---------------------------------------------------------------------------------------------
@check("V-04", "TP-01..TP-36 and RMP-01..RMP-20 traceability", "AC-P1-03")
def v04_traceability() -> CheckResult:
    problems = []
    policy = read("docs/COMPANY_POLICY.md")
    config = read("config/trading_policy.toml")
    plan = read("docs/TEST_PLAN.md")
    rows: dict[str, list[str]] = {}
    for line in plan.splitlines():
        row = re.match(r"^\| (TP-\d\d) \|(.*)\|\s*$", line)
        if row:
            rows[row.group(1)] = [cell.strip() for cell in row.group(2).split("|")]
    for n in range(1, 37):
        rule = f"TP-{n:02d}"
        if not re.search(rf"\b{rule}\b", policy):
            problems.append(f"{rule}: not defined in COMPANY_POLICY.md")
        if not re.search(rf"#.*\b{rule}\b", config):
            problems.append(f"{rule}: no marker in config/trading_policy.toml")
        cells = rows.get(rule)
        if cells is None:
            problems.append(f"{rule}: no row in the TEST_PLAN traceability matrix")
            continue
        if len(cells) < 4 or not cells[1]:
            problems.append(f"{rule}: traceability row lacks an enforcement point")
        elif not re.search(r"\b(TC-[A-Z]+-\d{3}|P-RISK-\d\d)\b", cells[2]):
            problems.append(f"{rule}: traceability row lacks a test case")
    rmp = read("docs/RISK_MANAGEMENT_POLICY.md")
    rmp_tests = dict(re.findall(r"^\| (TC-RMP-\d{3}) \|.*\| (RMP-\d\d) \|\s*$", plan, re.M))
    for n in range(1, 21):
        control = f"RMP-{n:02d}"
        if not re.search(rf"\b{control}\b", rmp):
            problems.append(f"{control}: not defined in RISK_MANAGEMENT_POLICY.md")
        if rmp_tests.get(f"TC-RMP-{n:03d}") != control:
            problems.append(f"{control}: no test row TC-RMP-{n:03d} in TEST_PLAN §8.4")
    return problems, ["36 rules traced (21 CEO-mandated, 15 proposed); 20 risk controls traced to tests"]


# ---------------------------------------------------------------------------------------------
# V-05 Trading policy values
# ---------------------------------------------------------------------------------------------
EXPECTED_POLICY: dict[tuple[str, str], object] = {
    ("scope", "asset"): "XAUUSD",
    ("scope", "account_currency"): "USD",
    ("scope", "initial_capital_usd"): 300.0,
    ("scope", "research_target_usd"): 6000.0,
    ("scope", "research_target_months"): 6,
    ("scope", "research_target_guaranteed"): False,
    ("scope", "default_operating_mode"): "DEMO_MANUAL",
    ("scope", "allowed_account_trade_modes"): ["DEMO"],
    ("scope", "live_trading_enabled"): False,
    ("scope", "real_money_risk_increase_allowed"): False,
    ("ceo_mandated", "max_new_trades_per_trading_day_ceiling"): 5,
    ("ceo_mandated", "default_risk_profile"): "CONSERVATIVE",
    ("ceo_mandated", "hard_max_risk_pct"): 5.0,
    ("ceo_mandated", "stop_loss_required"): True,
    ("ceo_mandated", "stop_tightening_to_fit_size_allowed"): False,
    ("ceo_mandated", "martingale_allowed"): False,
    ("ceo_mandated", "revenge_trading_allowed"): False,
    ("ceo_mandated", "averaging_down_allowed"): False,
    ("ceo_mandated", "stop_loss_widening_allowed"): False,
    ("ceo_mandated", "drawdown_limit_test_levels_pct"): [5.0, 10.0, 15.0, 20.0, 30.0],
    ("ceo_mandated", "default_drawdown_limit_pct"): 5.0,
    ("ceo_mandated", "hard_max_drawdown_limit_pct"): 30.0,
    ("ceo_mandated", "no_trade_on_incomplete_data"): True,
    ("ceo_mandated", "broker_spec_verification_required"): True,
    ("ceo_mandated", "ai_may_modify_policy"): False,
    ("ceo_mandated", "ai_may_bypass_risk_engine"): False,
    ("ceo_mandated", "ai_may_increase_risk"): False,
    ("ceo_mandated", "ai_may_change_risk_profile"): False,
    ("ceo_mandated", "risk_engine_is_deterministic"): True,
    ("ceo_mandated", "risk_engine_has_veto"): True,
    ("ceo_mandated", "demo_only_default"): True,
    ("ceo_mandated", "auto_enable_live_trading"): False,
    ("ceo_mandated", "new_risk_profiles_research_only"): True,
    ("risk_profiles.CONSERVATIVE", "risk_pct"): 0.5,
    ("risk_profiles.CONSERVATIVE", "max_open_positions"): 1,
    ("risk_profiles.BALANCED", "risk_pct"): 1.0,
    ("risk_profiles.BALANCED", "max_open_positions"): 2,
    ("risk_profiles.AGGRESSIVE", "risk_pct"): 2.0,
    ("risk_profiles.AGGRESSIVE", "max_open_positions"): 3,
    ("risk_profiles.EXTREME_RESEARCH", "risk_pct_min"): 3.0,
    ("risk_profiles.EXTREME_RESEARCH", "risk_pct_max"): 5.0,
    ("risk_profiles.EXTREME_RESEARCH", "max_open_positions"): 3,
    ("experiments", "demo_requires_approved_experiment"): True,
    ("experiments", "min_trades_per_day_cap"): 1,
    ("experiments", "max_trades_per_day_cap"): 5,
    ("experiments", "escalation_cooling_off_hours"): 72,
    ("experiments", "escalation_after_loss_allowed"): False,
    ("experiments", "escalation_during_halt_allowed"): False,
    ("protection", "aggregate_open_risk_multiple_of_trade_risk"): 2.0,
    ("protection", "aggregate_open_risk_hard_cap_pct"): 6.0,
    ("protection", "daily_loss_limit_multiple_of_trade_risk"): 2.0,
    ("protection", "daily_loss_limit_hard_cap_pct"): 10.0,
    ("protection", "consecutive_losses_for_cooldown"): 3,
    ("protection", "cooldown"): "REST_OF_DAY_AND_NEXT_TRADING_DAY",
    ("protection", "equity_protection_trigger_multiple_of_start"): 1.5,
    ("protection", "equity_protection_locked_share_of_gains"): 0.5,
    ("protection", "min_drawdown_limit_multiple_of_trade_risk"): 3.0,
    ("protection", "drawdown_breach_action"): "HALT_AND_FLATTEN",
    ("protection", "resume_after_halt_requires"): "CEO",
    ("protection", "min_trading_days_before_restart"): 5,
    ("protection", "volatility_reduce_atr_ratio"): 2.0,
    ("protection", "volatility_no_trade_atr_ratio"): 3.0,
    ("sizing", "fixed_lot_allowed"): False,
    ("sizing", "risk_base"): "MIN_OF_BALANCE_AND_EQUITY",
    ("sizing", "slippage_buffer_pct_of_risk"): 10.0,
    ("sizing", "lot_rounding"): "DOWN",
    ("sizing", "below_min_lot_action"): "NO_TRADE",
    ("sizing", "max_margin_pct_of_free_margin"): 30.0,
    ("sizing", "max_total_margin_pct_of_equity"): 50.0,
    ("entry_modes", "allowed"): ["SINGLE", "MULTIPLE", "CONTROLLED_PYRAMIDING"],
    ("entry_modes", "max_open_positions_hard_ceiling"): 3,
    ("entry_modes", "pyramiding_requires_stop_at_breakeven_or_better"): True,
    ("entry_modes", "adding_to_losing_position_allowed"): False,
    ("operational", "max_order_send_attempts_per_intent"): 3,
    ("operational", "strategy_origin_required"): True,
    ("operational", "dedicated_account_required"): True,
    ("research", "select_by_max_profit_only"): False,
    ("research", "pre_registration_required"): True,
    ("research", "min_monte_carlo_paths"): 10000,
    ("research", "out_of_sample_required"): True,
    ("research", "walk_forward_required"): True,
    ("ai_governance", "ai_role"): "ADVISORY_ONLY",
    ("ai_governance", "invocation"): "EVENT_DRIVEN",
    ("ai_governance", "response_cache_enabled"): True,
    ("ai_governance", "max_committee_sessions_per_day"): 2,
    ("ai_governance", "max_daily_budget_usd"): 0.50,
    ("ai_governance", "max_monthly_budget_usd"): 5.00,
    ("ai_governance", "on_budget_exhausted"): "NO_TRADE",
    ("ai_governance", "on_invalid_output"): "NO_TRADE",
}

# Keys of the never-approved v1.0.0 draft that V2.0 replaced; leaving one behind would be ambiguous.
OBSOLETE_POLICY_KEYS = [
    ("scope", "long_term_goal_usd"),
    ("ceo_mandated", "max_new_trades_per_trading_day"),
    ("ceo_mandated", "default_risk_pct"),
    ("ceo_mandated", "max_drawdown_pct_from_equity_hwm"),
    ("operational", "max_open_positions"),
    ("operational", "drawdown_warning_pct"),
    ("operational", "max_order_send_attempts_per_day"),
    ("operational", "elevated_risk_requires_ceo_approval"),
    ("operational", "elevated_risk_allowed_after_loss"),
]
RESEARCH_AND_DEMO_MODES = {"BACKTEST", "SIMULATION", "DEMO_MANUAL", "DEMO_AUTO"}
PROFILES = {"CONSERVATIVE", "BALANCED", "AGGRESSIVE", "EXTREME_RESEARCH"}


def same_value(actual: object, expected: object) -> bool:
    if isinstance(expected, bool):
        return actual is expected
    if isinstance(expected, (int, float)):
        return isinstance(actual, (int, float)) and not isinstance(actual, bool) and float(actual) == float(expected)
    return actual == expected


def number(value: object) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


@check("V-05", "Trading policy values match the CEO mandate V2.0", "AC-P1-02")
def v05_policy_values() -> CheckResult:
    path = ROOT / "config/trading_policy.toml"
    try:
        policy = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        return [f"cannot parse config/trading_policy.toml: {exc}"], []

    def table(section: str) -> dict:
        node: object = policy
        for part in section.split("."):
            node = node.get(part, {}) if isinstance(node, dict) else {}
        return node if isinstance(node, dict) else {}

    def get(section: str, key: str) -> object:
        return table(section).get(key)

    problems = []
    for (section, key), expected in EXPECTED_POLICY.items():
        actual = get(section, key)
        if not same_value(actual, expected):
            problems.append(f"[{section}] {key} = {actual!r}, expected {expected!r}")
    for section, key in OBSOLETE_POLICY_KEYS:
        if key in table(section):
            problems.append(f"[{section}] {key} is a v1.0.0 key replaced in V2.0 and must be removed")

    def require(condition: bool, message: str) -> None:
        if not condition:
            problems.append(message)

    modes = get("scope", "allowed_operating_modes") or []
    require("LIVE" not in modes, "[scope] allowed_operating_modes must not contain LIVE")
    require(set(modes) <= RESEARCH_AND_DEMO_MODES, "[scope] allowed_operating_modes contains an unknown mode")
    require(get("scope", "default_operating_mode") in modes, "[scope] default_operating_mode is not an allowed mode")

    hard_max = number(get("ceo_mandated", "hard_max_risk_pct")) or 0.0
    position_ceiling = number(get("entry_modes", "max_open_positions_hard_ceiling")) or 0.0
    levels = [number(level) for level in get("ceo_mandated", "drawdown_limit_test_levels_pct") or []]
    max_dd = number(get("ceo_mandated", "hard_max_drawdown_limit_pct"))
    coherence = number(get("protection", "min_drawdown_limit_multiple_of_trade_risk"))
    require(max_dd is not None and max_dd <= 30.0 and bool(levels)
            and all(level is not None and 0 < level <= max_dd for level in levels),
            "drawdown limits: every test level must lie in (0, hard_max_drawdown_limit_pct] and the ceiling <= 30%")
    profiles = table("risk_profiles")
    require(set(profiles) == PROFILES, f"[risk_profiles] must define exactly {sorted(PROFILES)}")
    for name, spec in profiles.items():
        risks = [number(spec.get(key)) for key in ("risk_pct", "risk_pct_min", "risk_pct_max") if key in spec]
        require(bool(risks) and all(r is not None and 0 < r <= hard_max <= 5.0 for r in risks),
                f"[risk_profiles.{name}] risk must lie in (0, hard_max_risk_pct] with hard_max_risk_pct <= 5")
        positions = number(spec.get("max_open_positions"))
        require(positions is not None and 1 <= positions <= position_ceiling <= 3,
                f"[risk_profiles.{name}] max_open_positions must lie in 1..max_open_positions_hard_ceiling (<= 3)")
        allowed = set(spec.get("allowed_modes", []))
        require(bool(allowed) and allowed <= RESEARCH_AND_DEMO_MODES,
                f"[risk_profiles.{name}] allowed_modes must be BACKTEST, SIMULATION or DEMO modes only")
        top = max((r for r in risks if r is not None), default=None)
        require(top is not None and coherence is not None
                and any(level is not None and level >= coherence * top for level in levels),
                f"[risk_profiles.{name}] no drawdown test level is at least {coherence} x its risk")
    steps = get("protection", "dynamic_risk_reduction") or []
    shares = [number(step.get("dd_share_of_limit")) for step in steps if isinstance(step, dict)]
    multipliers = [number(step.get("risk_multiplier")) for step in steps if isinstance(step, dict)]
    require(bool(steps) and len(shares) == len(steps) and None not in shares + multipliers
            and shares == sorted(shares) and all(0 < share < 1 for share in shares)
            and all(0 < m <= 1 for m in multipliers) and multipliers == sorted(multipliers, reverse=True),
            "[protection] dynamic_risk_reduction must only lower risk (multipliers <= 1) as drawdown grows")
    warning = number(get("protection", "drawdown_warning_share_of_limit"))
    require(warning is not None and 0 < warning < 1, "[protection] drawdown_warning_share_of_limit must lie in (0, 1)")
    ratio = number(get("operational", "max_cost_to_risk_ratio"))
    require(ratio is not None and 0 < ratio <= 1, "max_cost_to_risk_ratio must be in (0, 1]")
    spread = number(get("operational", "max_spread_points"))
    require(spread is not None and spread >= 0, "max_spread_points must be >= 0 (0 = unset = NO TRADE)")
    validity = number(get("operational", "approval_validity_minutes"))
    require(validity is not None and validity > 0, "approval_validity_minutes must be > 0")
    daily = number(get("ai_governance", "max_daily_budget_usd"))
    monthly = number(get("ai_governance", "max_monthly_budget_usd"))
    require(daily is not None and monthly is not None and 0 < daily <= monthly <= 5.0,
            "AI budget: need 0 < max_daily_budget_usd <= max_monthly_budget_usd <= 5.00 (CEO Directive V2.0)")
    for key, value in table("data_quality").items():
        value_number = number(value)
        require(value_number is not None and value_number > 0, f"[data_quality] {key} must be a positive number")

    status = get("policy", "status")
    notes = [f"policy {get('policy', 'id')} v{get('policy', 'version')}, status {status}"]
    if status == "APPROVED":
        require(bool(get("policy", "approved_by")) and bool(get("policy", "approved_at_utc")),
                "APPROVED policy needs approved_by and approved_at_utc")
    elif status == "DRAFT_PENDING_CEO_APPROVAL":
        notes.append("awaiting CEO approval of the V2.0 blueprint")
    else:
        problems.append(f"[policy] status {status!r} is not recognised")
    return problems, notes


# ---------------------------------------------------------------------------------------------
# V-06 .env.example
# ---------------------------------------------------------------------------------------------
SECRET_NAME = re.compile(r"(KEY|SECRET|TOKEN|PASSWORD|HASH)")
ENV_PREFIXES = "AURUM|MT5|AI|ANTHROPIC|DASHBOARD|LINE|GAS|GSHEETS|CALENDAR|NEWS|BACKUP"
SAFE_DEFAULTS = {
    "AURUM_TRADING_MODE": "DEMO_MANUAL",
    "AURUM_LIVE_TRADING_ARMED": "false",
    "AURUM_RISK_PROFILE_CEILING": "CONSERVATIVE",
    "DASHBOARD_HOST": "127.0.0.1",
    "LINE_NOTIFICATIONS_ENABLED": "false",
    "GSHEETS_REPORTING_ENABLED": "false",
}


@check("V-06", ".env.example: placeholders only, safe defaults (TC-ENV-001)", "AC-P1-04")
def v06_env_example() -> CheckResult:
    text = read(".env.example")
    problems = []
    env: dict[str, str] = {}
    for number_, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        assignment = re.match(r"^([A-Z][A-Z0-9_]*)=(.*)$", stripped)
        if not assignment:
            problems.append(f"line {number_}: not a KEY=VALUE line")
            continue
        key, value = assignment.groups()
        if key in env:
            problems.append(f"line {number_}: duplicate key {key}")
        if "#" in value:
            problems.append(f"line {number_}: inline comment or '#' in the value of {key}")
        env[key] = value
    secret_keys = [key for key in env if SECRET_NAME.search(key)]
    for key in secret_keys:
        if env[key] != "":
            problems.append(f"{key} is secret-named and must be empty in the template")
    for key, expected in SAFE_DEFAULTS.items():
        if env.get(key) != expected:
            problems.append(f"{key} must be {expected!r} (found {env.get(key)!r})")
    if env.get("AURUM_POLICY_SHA256", "") != "":
        problems.append("AURUM_POLICY_SHA256 must stay empty until the CEO approves the policy")

    try:
        ceilings = tomllib.loads(read("config/trading_policy.toml")).get("ai_governance", {})
        for key, ceiling_key in (("AI_DAILY_BUDGET_USD", "max_daily_budget_usd"),
                                 ("AI_MONTHLY_BUDGET_USD", "max_monthly_budget_usd")):
            budget = float(env.get(key, "inf"))
            if not 0 < budget <= float(ceilings.get(ceiling_key, 0)):
                problems.append(f"{key} must be positive and within the policy ceiling {ceiling_key}")
    except (ValueError, tomllib.TOMLDecodeError) as exc:
        problems.append(f"cannot compare AI budgets with the policy: {exc}")

    referenced: set[str] = set()
    for rel in [f"docs/{p.name}" for p in sorted((ROOT / "docs").glob("*.md"))] + ["README.md"]:
        referenced.update(re.findall(rf"`((?:{ENV_PREFIXES})_[A-Z0-9_]+)(?:=[^`]*)?`", read(rel)))
    referenced.update(re.findall(r"\b((?:AURUM|MT5)_[A-Z0-9_]+)\b", read("config/trading_policy.toml")))
    for name in sorted(referenced - set(env)):
        problems.append(f"{name} is referenced in the documents but missing from .env.example")
    return problems, [f"{len(env)} variables, {len(secret_keys)} secret-named (all empty)",
                      f"{len(referenced)} documented variables present"]


# ---------------------------------------------------------------------------------------------
# V-07 .gitignore
# ---------------------------------------------------------------------------------------------
REQUIRED_IGNORES = [".env", ".env.*", "!.env.example", "*.pem", "*.key", "secrets/", "data/", "*.db", "*.db-wal",
                    "*.db-shm", "*.sqlite", "*.sqlite3", "backups/", "logs/", "runtime/", "exports/",
                    "research/raw/", "research/work/", "*.parquet"]


@check("V-07", ".gitignore excludes secrets, runtime data and research inputs", "AC-P1-04")
def v07_gitignore() -> CheckResult:
    lines = {line.strip() for line in read(".gitignore").splitlines()}
    problems = [f"missing pattern: {pattern}" for pattern in REQUIRED_IGNORES if pattern not in lines]
    notes = [f"{len(REQUIRED_IGNORES)} required patterns checked"]
    if (ROOT / ".env").exists():
        notes.append("note: a local .env file exists (it is git-ignored; never commit it)")
    return problems, notes


# ---------------------------------------------------------------------------------------------
# V-08 Secrets and e-mail addresses
# ---------------------------------------------------------------------------------------------
SECRET_PATTERNS = [
    ("Anthropic API key", re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}")),
    ("OpenAI-style API key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ALLOWED_EMAIL_DOMAINS = {"example.com", "example.org", "example.net"}


@check("V-08", "No secrets or e-mail addresses in project files", "AC-P1-04")
def v08_secret_scan() -> CheckResult:
    problems = []
    scanned = 0
    for path in project_files():
        text = text_of(path)
        if text is None:
            continue
        scanned += 1
        rel = path.relative_to(ROOT).as_posix()
        for number_, line in enumerate(text.splitlines(), start=1):
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    problems.append(f"{rel}:{number_}: possible {label}")
            for match in EMAIL.finditer(line):
                domain = match.group(0).rsplit("@", 1)[1].lower()
                if domain not in ALLOWED_EMAIL_DOMAINS:
                    problems.append(f"{rel}:{number_}: e-mail address (personal data must not be committed)")
    return problems, [f"{scanned} text files scanned"]


# ---------------------------------------------------------------------------------------------
# V-09 Markdown links
# ---------------------------------------------------------------------------------------------
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"```.*?```", re.S)


@check("V-09", "Relative Markdown links resolve", "AC-P1-01")
def v09_links() -> CheckResult:
    problems = []
    count = 0
    for path in project_files():
        if path.suffix.lower() != ".md":
            continue
        text = FENCE.sub("", path.read_text(encoding="utf-8"))
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            count += 1
            resolved = (path.parent / target.split("#", 1)[0]).resolve()
            if not resolved.exists():
                problems.append(f"{path.relative_to(ROOT).as_posix()}: broken link -> {target}")
    return problems, [f"{count} relative links checked"]


# ---------------------------------------------------------------------------------------------
# V-10 No MetaTrader 5 access in code
# ---------------------------------------------------------------------------------------------
@check("V-10", "No MetaTrader5 import and no order functions in code", "AC-P1-06")
def v10_no_mt5() -> CheckResult:
    problems = []
    python_files = [p for p in project_files() if p.suffix == ".py" and p.resolve() != SELF]
    import_pattern = re.compile(r"^\s*(import\s+MetaTrader5|from\s+MetaTrader5\s+import)", re.M)
    order_pattern = re.compile(r"\border_(send|check)\s*\(")
    for path in python_files:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        if import_pattern.search(text):
            problems.append(f"{rel}: imports MetaTrader5 (not allowed in Phase 1)")
        if order_pattern.search(text):
            problems.append(f"{rel}: calls an order function (not allowed in Phase 1)")
    mql_files = [p for p in project_files() if p.suffix.lower() in {".mq5", ".mq4", ".ex5", ".ex4"}]
    problems += [f"{p.relative_to(ROOT).as_posix()}: MQL file not expected in Phase 1" for p in mql_files]
    return problems, [f"{len(python_files)} other Python files, {len(mql_files)} MQL files"]


# ---------------------------------------------------------------------------------------------
# V-11 Schema compilation
# ---------------------------------------------------------------------------------------------
CRITICAL_OBJECTS = {
    "table": ["audit_log", "policy_versions", "system_state", "risk_evaluations", "approvals", "order_intents",
              "order_attempts", "positions", "position_modifications", "deals", "ledger_entries", "agent_runs",
              "risk_experiments", "risk_state", "strategy_registry", "ai_response_cache", "ai_budget_ledger"],
    "index": ["ix_agent_runs_day", "ix_ai_budget_ledger_period"],
    "trigger": ["trg_audit_log_chain", "trg_audit_log_no_update", "trg_audit_log_no_delete",
                "trg_order_intents_entry_cap", "trg_positions_max_open", "trg_positions_no_hedge",
                "trg_positions_no_reopen", "trg_risk_evaluations_within_experiment",
                "trg_risk_experiments_terms_immutable", "trg_risk_experiments_no_delete",
                "trg_order_intents_no_cancel_after_send", "trg_order_intents_terminal_final",
                "trg_order_intents_entry_requires_approve", "trg_order_intents_terms_immutable",
                "trg_positions_no_sl_widening", "trg_position_mods_old_sl_matches",
                "trg_position_mods_no_sl_widening", "trg_approvals_decision_final", "trg_ledger_no_update",
                "trg_ledger_no_delete", "trg_risk_evaluations_no_update", "trg_risk_evaluations_no_delete"],
    "view": ["v_open_positions_without_sl", "v_daily_entry_count", "v_active_experiment", "v_ai_cost_by_event"],
}
# v1.0.0 objects that would block the V2.0 caps (several entries per day, several positions) if they returned.
OBSOLETE_OBJECTS = ["ux_order_intents_one_entry_per_day", "ux_positions_one_open"]


def build_schema() -> sqlite3.Connection:
    text = read("docs/DATABASE_SCHEMA.md")
    blocks = re.findall(r"```sql\n(.*?)```", text, re.S)
    if not blocks:
        raise RuntimeError("no ```sql blocks found in docs/DATABASE_SCHEMA.md")
    con = sqlite3.connect(":memory:", isolation_level=None)
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA trusted_schema = OFF")
    con.execute("PRAGMA busy_timeout = 5000")
    for block in blocks:
        con.executescript(block)
    return con


@check("V-11", "Schema DDL compiles (STRICT tables, integrity, foreign keys)", "AC-P1-05")
def v11_schema() -> CheckResult:
    try:
        con = build_schema()
    except (sqlite3.DatabaseError, RuntimeError) as exc:
        return [f"schema does not compile: {exc}"], []
    problems = []
    counts = {}
    for kind, names in CRITICAL_OBJECTS.items():
        present = {row[0] for row in con.execute(
            "SELECT name FROM sqlite_master WHERE type = ? AND name NOT LIKE 'sqlite_%'", (kind,))}
        counts[kind] = len(present)
        problems += [f"missing {kind}: {name}" for name in names if name not in present]
    leftovers = {row[0] for row in con.execute("SELECT name FROM sqlite_master")} & set(OBSOLETE_OBJECTS)
    problems += [f"obsolete v1.0.0 object still present: {name}" for name in sorted(leftovers)]
    try:
        non_strict = [row[1] for row in con.execute("PRAGMA table_list")
                      if row[2] == "table" and row[0] == "main" and not row[1].startswith("sqlite_") and not row[5]]
        problems += [f"table is not STRICT: {name}" for name in non_strict]
    except sqlite3.DatabaseError:
        pass  # PRAGMA table_list needs SQLite 3.37+
    if con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
        problems.append("PRAGMA integrity_check failed")
    if con.execute("PRAGMA foreign_key_check").fetchall():
        problems.append("PRAGMA foreign_key_check reported violations")
    notes = [f"SQLite {sqlite3.sqlite_version}: {counts['table']} tables, {counts['trigger']} triggers, "
             f"{counts['index']} explicit indexes, {counts['view']} views"]
    con.close()
    return problems, notes


# ---------------------------------------------------------------------------------------------
# V-12 Database integrity tests (TEST_PLAN §9.1)
# ---------------------------------------------------------------------------------------------
T0 = "2026-12-21T09:00:00Z"
HASH = "a" * 64
GENESIS = "0" * 64
LOGIN = 1000001  # fictitious login, used only inside this in-memory test database
MAGIC = 26122001


def raises_integrity_error(action: Callable[[], object]) -> bool:
    try:
        action()
    except sqlite3.IntegrityError:
        return True
    return False


def runs_cleanly(action: Callable[[], object]) -> bool:
    try:
        action()
    except sqlite3.DatabaseError:
        return False
    return True


def run_db_tests() -> list[tuple[str, str, bool]]:
    con = build_schema()
    results: list[tuple[str, str, bool]] = []

    def record(test_id: str, description: str, *outcomes: bool) -> None:
        results.append((test_id, description, all(outcomes)))

    def sql(statement: str, params: tuple = ()) -> Callable[[], object]:
        return lambda: con.execute(statement, params)

    def add_evaluation(eid: str, etype: str = "ENTRY", decision: str = "APPROVE", lot: float | None = 0.01,
                       risk: float | None = 0.5, allowed: int | None = 1_350_000,
                       planned: int | None = 1_270_000, experiment: str | None = None) -> None:
        con.execute(
            "INSERT INTO risk_evaluations (evaluation_id, evaluation_type, proposal_id, snapshot_id, decision,"
            " reason_codes_json, checks_json, lot, risk_pct, experiment_id, allowed_risk_micros,"
            " planned_risk_micros, inputs_sha256, policy_version, policy_sha256, engine_version, evaluated_at_utc)"
            " VALUES (?, ?, NULL, NULL, ?, '[]', '[]', ?, ?, ?, ?, ?, ?, '2.0.0', ?, 'verify', ?)",
            (eid, etype, decision, lot, risk, experiment, allowed, planned, HASH, HASH, T0))

    def add_intent(iid: str, day: str, eid: str, sl: float | None = 3998.80, volume: float = 0.01) -> None:
        con.execute(
            "INSERT INTO order_intents (intent_id, account_login, trading_day, intent_type, evaluation_id,"
            " approval_id, symbol, direction, volume, sl_price, tp_price, magic, comment, state,"
            " created_at_utc, state_changed_at_utc)"
            " VALUES (?, ?, ?, 'ENTRY', ?, NULL, 'XAUUSD', 'BUY', ?, ?, 4003.00, ?, ?, 'CREATED', ?, ?)",
            (iid, LOGIN, day, eid, volume, sl, MAGIC, "AUR-" + iid.rjust(12, "0"), T0, T0))

    def add_position(ticket: int, direction: str, sl: float, intent: str | None = None) -> None:
        con.execute(
            "INSERT INTO positions (position_ticket, account_login, intent_id, symbol, direction, volume,"
            " open_price, sl_price, magic, status, opened_at_utc)"
            " VALUES (?, ?, ?, 'XAUUSD', ?, 0.01, 4000.00, ?, ?, 'OPEN', ?)",
            (ticket, LOGIN, intent, direction, sl, MAGIC, T0))

    def add_modification(ticket: int, old_sl: float | None, new_sl: float | None) -> None:
        con.execute(
            "INSERT INTO position_modifications (position_ticket, evaluation_id, requested_by,"
            " requested_at_utc, old_sl, new_sl, status) VALUES (?, 'EV-M1', 'SYSTEM', ?, ?, ?, 'REQUESTED')",
            (ticket, T0, old_sl, new_sl))

    def add_audit(prev_hash: str, payload: str) -> str:
        canonical = json.dumps({"ts_utc": T0, "actor_type": "SYSTEM", "actor_id": "verify_phase1",
                                "action": "TEST", "entity_type": "test", "entity_id": None,
                                "payload_json": payload}, sort_keys=True, separators=(",", ":"))
        row_hash = hashlib.sha256((prev_hash + canonical).encode("utf-8")).hexdigest()
        con.execute(
            "INSERT INTO audit_log (ts_utc, actor_type, actor_id, action, entity_type, entity_id, payload_json,"
            " prev_hash, row_hash) VALUES (?, 'SYSTEM', 'verify_phase1', 'TEST', 'test', NULL, ?, ?, ?)",
            (T0, payload, prev_hash, row_hash))
        return row_hash

    def add_attempt(attempt_no: int) -> None:
        con.execute("INSERT INTO order_attempts (intent_id, attempt_no, sent_at_utc, request_json)"
                    " VALUES ('I2', ?, ?, '{}')", (attempt_no, T0))

    def add_ledger(category: str, amount: int, reverses: int | None = None) -> None:
        con.execute(
            "INSERT INTO ledger_entries (entry_date, category, amount_micros, currency, is_demo,"
            " reverses_entry_id, description, recorded_by, created_at_utc)"
            " VALUES ('2026-12-21', ?, ?, 'USD', 0, ?, 'verify_phase1', 'SYSTEM', ?)",
            (category, amount, reverses, T0))

    # Fixture -----------------------------------------------------------------------------------
    con.execute(
        "INSERT INTO broker_accounts (account_login, server, currency, leverage, trade_mode, margin_mode,"
        " is_expected, first_seen_utc, last_verified_utc) VALUES (?, 'Demo-Server', 'USD', 100, 'DEMO',"
        " 'HEDGING', 1, ?, ?)", (LOGIN, T0, T0))
    for eid in ("EV-A1", "EV-A2", "EV-A3", "EV-A4"):
        add_evaluation(eid)
    add_evaluation("EV-R1", decision="REJECT", lot=None, risk=None, allowed=None, planned=None)
    add_evaluation("EV-M1", etype="MODIFICATION", lot=None, risk=None, allowed=None, planned=None)
    day1, day2, day3 = "2026-12-21", "2026-12-22", "2026-12-23"

    # TC-DB-001 ---------------------------------------------------------------------------------
    add_intent("I1", day1, "EV-A1")
    second_rejected = raises_integrity_error(lambda: add_intent("I2", day1, "EV-A2"))
    cancel_ok = runs_cleanly(sql("UPDATE order_intents SET state = 'CANCELLED' WHERE intent_id = 'I1'"))
    reuse_ok = runs_cleanly(lambda: add_intent("I2", day1, "EV-A2"))
    record("TC-DB-001", "without an active experiment, a second ENTRY intent on the same trading day is rejected; "
                        "an unsent cancelled intent frees the slot", second_rejected, cancel_ok, reuse_ok)

    # TC-DB-002 ---------------------------------------------------------------------------------
    con.execute("UPDATE order_intents SET state = 'READY' WHERE intent_id = 'I2'")
    con.execute("UPDATE order_intents SET state = 'SENDING' WHERE intent_id = 'I2'")
    record("TC-DB-002", "an intent that reached SENDING cannot be cancelled and keeps the day's slot",
           raises_integrity_error(sql("UPDATE order_intents SET state = 'CANCELLED' WHERE intent_id = 'I2'")),
           raises_integrity_error(lambda: add_intent("I3", day1, "EV-A3")))

    # TC-DB-003 ---------------------------------------------------------------------------------
    record("TC-DB-003", "an ENTRY intent without a stop loss is rejected",
           raises_integrity_error(lambda: add_intent("I4", day2, "EV-A3", sl=None)),
           raises_integrity_error(lambda: add_intent("I5", day2, "EV-A3", sl=0.0)))

    # TC-DB-008 ---------------------------------------------------------------------------------
    record("TC-DB-008", "an ENTRY intent requires an APPROVE risk evaluation of type ENTRY",
           raises_integrity_error(lambda: add_intent("I6", day3, "EV-R1")),
           raises_integrity_error(lambda: add_intent("I7", day3, "EV-M1")),
           raises_integrity_error(lambda: add_intent("I8", day3, "EV-MISSING")),
           runs_cleanly(lambda: add_intent("I9", day3, "EV-A4")))

    # TC-DB-009 ---------------------------------------------------------------------------------
    record("TC-DB-009", "approved order terms (volume, SL, evaluation) are immutable; state may change",
           raises_integrity_error(sql("UPDATE order_intents SET volume = 0.02 WHERE intent_id = 'I9'")),
           raises_integrity_error(sql("UPDATE order_intents SET sl_price = 3990.00 WHERE intent_id = 'I9'")),
           raises_integrity_error(sql("UPDATE order_intents SET evaluation_id = 'EV-A3' WHERE intent_id = 'I9'")),
           runs_cleanly(sql("UPDATE order_intents SET state = 'READY', state_changed_at_utc = ?"
                            " WHERE intent_id = 'I9'", (T0,))))

    # TC-DB-015 ---------------------------------------------------------------------------------
    record("TC-DB-015", "a terminal intent state (CANCELLED) cannot change",
           raises_integrity_error(sql("UPDATE order_intents SET state = 'READY' WHERE intent_id = 'I1'")))

    # TC-DB-004 ---------------------------------------------------------------------------------
    add_position(5001, "BUY", 3998.80, "I2")
    record("TC-DB-004", "without an active experiment, a second open position on the account is rejected",
           raises_integrity_error(lambda: add_position(5002, "BUY", 3998.80)))

    # TC-DB-005 ---------------------------------------------------------------------------------
    buy_widen = raises_integrity_error(sql("UPDATE positions SET sl_price = 3998.00 WHERE position_ticket = 5001"))
    buy_remove = raises_integrity_error(sql("UPDATE positions SET sl_price = NULL WHERE position_ticket = 5001"))
    buy_tighten = runs_cleanly(sql("UPDATE positions SET sl_price = 3999.50 WHERE position_ticket = 5001"))
    con.execute("UPDATE positions SET status = 'CLOSED', closed_at_utc = ?, close_price = 3999.50,"
                " close_reason = 'SL' WHERE position_ticket = 5001", (T0,))
    reopen_ok = runs_cleanly(lambda: add_position(5003, "SELL", 4010.00))
    sell_widen = raises_integrity_error(sql("UPDATE positions SET sl_price = 4012.00 WHERE position_ticket = 5003"))
    sell_tighten = runs_cleanly(sql("UPDATE positions SET sl_price = 4008.00 WHERE position_ticket = 5003"))
    record("TC-DB-005", "SL widening or removal on positions rejected; tightening accepted (BUY and SELL)",
           buy_widen, buy_remove, buy_tighten, reopen_ok, sell_widen, sell_tighten)

    # TC-DB-006 ---------------------------------------------------------------------------------
    record("TC-DB-006", "SL modification records: widening, removal and a stale old_sl are rejected",
           raises_integrity_error(lambda: add_modification(5003, 4008.00, 4009.00)),
           raises_integrity_error(lambda: add_modification(5003, 4000.00, 4007.00)),
           raises_integrity_error(lambda: add_modification(5001, 3999.50, 3999.00)),
           raises_integrity_error(lambda: add_modification(5003, 4008.00, None)),
           runs_cleanly(lambda: add_modification(5003, 4008.00, 4007.00)))

    # TC-DB-007 ---------------------------------------------------------------------------------
    # EV-X1 is a REJECT row, so the experiment trigger does not apply and the TP-03 column CHECK is tested alone.
    record("TC-DB-007", "risk above 5% on any evaluation, an approved 1% entry without an active experiment, planned > "
                        "allowed, or an approved entry without lot or risk is rejected; 0.5% is accepted",
           raises_integrity_error(lambda: add_evaluation("EV-X1", decision="REJECT", lot=None, risk=5.01,
                                                         allowed=None, planned=None)),
           raises_integrity_error(lambda: add_evaluation("EV-X6", risk=1.0)),
           raises_integrity_error(lambda: add_evaluation("EV-X2", planned=1_400_000)),
           raises_integrity_error(lambda: add_evaluation("EV-X3", lot=None)),
           raises_integrity_error(lambda: add_evaluation("EV-X4", risk=None)),
           runs_cleanly(lambda: add_evaluation("EV-X5", risk=0.5)))

    # TC-DB-010 ---------------------------------------------------------------------------------
    con.execute("INSERT INTO system_state (id, updated_at_utc) VALUES (1, ?)", (T0,))
    default_mode = con.execute("SELECT operating_mode FROM system_state WHERE id = 1").fetchone()[0]
    record("TC-DB-010", "LIVE operating mode is impossible; the default mode is DEMO_MANUAL",
           default_mode == "DEMO_MANUAL",
           raises_integrity_error(sql("UPDATE system_state SET operating_mode = 'LIVE' WHERE id = 1")),
           raises_integrity_error(sql("INSERT INTO system_state (id, operating_mode, updated_at_utc)"
                                      " VALUES (2, 'DEMO_MANUAL', ?)", (T0,))))

    # TC-DB-011 ---------------------------------------------------------------------------------
    first_three = [runs_cleanly(lambda n=n: add_attempt(n)) for n in (1, 2, 3)]
    record("TC-DB-011", "a fourth or duplicate send attempt for one intent is rejected",
           *first_three,
           raises_integrity_error(lambda: add_attempt(4)),
           raises_integrity_error(lambda: add_attempt(3)))

    # TC-DB-012 ---------------------------------------------------------------------------------
    head = add_audit(GENESIS, '{"n":1}')
    record("TC-DB-012", "audit chain rejects a wrong prev_hash; audit rows cannot be updated or deleted",
           raises_integrity_error(lambda: add_audit("f" * 64, '{"n":2}')),
           raises_integrity_error(lambda: add_audit(GENESIS, '{"n":2}')),
           runs_cleanly(lambda: add_audit(head, '{"n":2}')),
           raises_integrity_error(sql("UPDATE audit_log SET action = 'EDITED' WHERE id = 1")),
           raises_integrity_error(sql("DELETE FROM audit_log WHERE id = 1")))

    # TC-DB-013 ---------------------------------------------------------------------------------
    con.execute("INSERT INTO approvals (approval_id, evaluation_id, requested_at_utc, expires_at_utc, channel)"
                " VALUES ('AP1', 'EV-A2', ?, ?, 'DASHBOARD')", (T0, T0))
    record("TC-DB-013", "an approval decision needs an approver and, once recorded, is final",
           raises_integrity_error(sql("UPDATE approvals SET decision = 'APPROVED' WHERE approval_id = 'AP1'")),
           runs_cleanly(sql("UPDATE approvals SET decision = 'APPROVED', decided_by = 'ceo', decided_at_utc = ?"
                            " WHERE approval_id = 'AP1'", (T0,))),
           raises_integrity_error(sql("UPDATE approvals SET decision = 'REJECTED' WHERE approval_id = 'AP1'")),
           raises_integrity_error(sql("DELETE FROM approvals WHERE approval_id = 'AP1'")))

    # TC-DB-014 ---------------------------------------------------------------------------------
    add_ledger("AI_API_COST", -490_000)
    record("TC-DB-014", "ledger entries are append-only; a REVERSAL must reference the entry it reverses",
           raises_integrity_error(sql("UPDATE ledger_entries SET amount_micros = 0 WHERE id = 1")),
           raises_integrity_error(sql("DELETE FROM ledger_entries WHERE id = 1")),
           raises_integrity_error(lambda: add_ledger("REVERSAL", 490_000)),
           runs_cleanly(lambda: add_ledger("REVERSAL", 490_000, reverses=1)))

    # TC-DB-016 ---------------------------------------------------------------------------------
    con.execute("INSERT INTO strategy_registry (strategy_id, version, name, spec_path, spec_sha256, status,"
                " approved_by, approved_at_utc, created_at_utc) VALUES ('S-TEST', '1.0.0', 'verify fixture',"
                " 'strategies/s_test.md', ?, 'APPROVED', 'ceo', ?, ?)", (HASH, T0, T0))
    effective_72h = "2026-12-24T09:00:00Z"  # exactly 72 hours after the approval time T0

    def add_experiment(xid: str, profile: str = "AGGRESSIVE", risk: float = 2.0, entries: int = 3,
                       positions: int = 2, dd: float = 10.0, mode: str = "SIMULATION", approver: str | None = "ceo",
                       effective: str | None = effective_72h, evaluation: str | None = None) -> None:
        con.execute(
            "INSERT INTO risk_experiments (experiment_id, profile, risk_pct, max_entries_per_day,"
            " max_open_positions, dd_limit_pct, entry_mode, strategy_id, strategy_version, operating_mode,"
            " account_type, starts_on, ends_on, preregistration_ref, evaluation_ref, status, approved_by,"
            " approved_at_utc, effective_at_utc, created_at_utc)"
            " VALUES (?, ?, ?, ?, ?, ?, 'SINGLE', 'S-TEST', '1.0.0', ?, 'CENT', '2026-12-24', '2027-06-24',"
            " 'research/PROTOCOL.md', ?, 'APPROVED', ?, ?, ?, ?)",
            (xid, profile, risk, entries, positions, dd, mode, evaluation, approver, T0 if approver else None,
             effective, T0))

    record("TC-DB-016", "risk-experiment CHECKs reject risk outside the profile, invalid or incoherent drawdown "
                        "limits, caps above the ceilings, approval without approver, DEMO above Conservative "
                        "without an evaluation, escalation within 72 h; approved terms immutable; no deletion",
           raises_integrity_error(lambda: add_experiment("X-01", risk=2.5)),
           raises_integrity_error(lambda: add_experiment("X-02", profile="CONSERVATIVE", risk=1.0, positions=1)),
           raises_integrity_error(lambda: add_experiment("X-03", dd=12.0)),
           raises_integrity_error(lambda: add_experiment("X-04", profile="EXTREME_RESEARCH", risk=5.0, dd=10.0)),
           raises_integrity_error(lambda: add_experiment("X-05", entries=6)),
           raises_integrity_error(lambda: add_experiment("X-06", positions=4)),
           raises_integrity_error(lambda: add_experiment("X-07", profile="EXTREME_RESEARCH", risk=5.5, dd=30.0)),
           raises_integrity_error(lambda: add_experiment("X-08", approver=None)),
           raises_integrity_error(lambda: add_experiment("X-09", mode="DEMO_MANUAL")),
           raises_integrity_error(lambda: add_experiment("X-10", effective="2026-12-23T09:00:00Z")),
           runs_cleanly(lambda: add_experiment("X-11", mode="DEMO_MANUAL", evaluation="reports/eval_s_test.md")),
           runs_cleanly(lambda: add_experiment("EXP-OK")),
           raises_integrity_error(sql("UPDATE risk_experiments SET max_entries_per_day = 4"
                                      " WHERE experiment_id = 'EXP-OK'")),
           runs_cleanly(sql("UPDATE risk_experiments SET status = 'ACTIVE' WHERE experiment_id = 'EXP-OK'")),
           raises_integrity_error(sql("DELETE FROM risk_experiments WHERE experiment_id = 'X-11'")))

    # TC-DB-017 ---------------------------------------------------------------------------------
    con.execute("UPDATE system_state SET active_experiment_id = 'EXP-OK' WHERE id = 1")
    day4 = "2026-12-28"
    for n in range(1, 5):
        add_evaluation(f"EV-C{n}", risk=2.0, experiment="EXP-OK")
    three_entries = [runs_cleanly(lambda n=n: add_intent(f"J{n}", day4, f"EV-C{n}")) for n in (1, 2, 3)]
    fourth_entry = raises_integrity_error(lambda: add_intent("J4", day4, "EV-C4"))
    # Position 5003 (SELL) is still open from TC-DB-005, and the experiment allows 2 open positions.
    second_position = runs_cleanly(lambda: add_position(5004, "SELL", 4010.00))
    third_position = raises_integrity_error(lambda: add_position(5005, "SELL", 4010.00))
    con.execute("UPDATE positions SET status = 'CLOSED', closed_at_utc = ?, close_price = 4005.00,"
                " close_reason = 'TP' WHERE position_ticket = 5004", (T0,))
    hedge_rejected = raises_integrity_error(lambda: add_position(5006, "BUY", 3990.00))
    record("TC-DB-017", "with an active experiment (3 entries, 2 positions): 3 entries accepted and the 4th "
                        "rejected; 2 open positions accepted and the 3rd rejected; an opposite position (hedge) "
                        "rejected", *three_entries, fourth_entry, second_position, third_position, hedge_rejected)

    # TC-DB-018 ---------------------------------------------------------------------------------
    record("TC-DB-018", "within the active Aggressive (2%) experiment an approved 2.0% entry is accepted and 2.5% "
                        "rejected; without an active experiment the cap stays 0.5%",
           runs_cleanly(lambda: add_evaluation("EV-E1", risk=2.0, experiment="EXP-OK")),
           raises_integrity_error(lambda: add_evaluation("EV-E2", risk=2.5, experiment="EXP-OK")),
           raises_integrity_error(lambda: add_evaluation("EV-E3", risk=2.0)),
           raises_integrity_error(lambda: add_evaluation("EV-E4", risk=2.0, experiment="X-11")))

    # TC-DB-019 ---------------------------------------------------------------------------------
    record("TC-DB-019", "a closed position cannot be reopened",
           raises_integrity_error(sql("UPDATE positions SET status = 'OPEN', closed_at_utc = NULL, close_price = NULL,"
                                      " close_reason = NULL WHERE position_ticket = 5001")))

    # Final consistency of the test database ------------------------------------------------
    record("TC-DB-END", "test database passes integrity_check and foreign_key_check afterwards",
           con.execute("PRAGMA integrity_check").fetchone()[0] == "ok",
           not con.execute("PRAGMA foreign_key_check").fetchall())
    con.close()
    return sorted(results)


@check("V-12", "Database integrity tests TC-DB-001..TC-DB-019", "AC-P1-05")
def v12_db_tests() -> CheckResult:
    try:
        results = run_db_tests()
    except (sqlite3.DatabaseError, RuntimeError) as exc:
        return [f"test fixture failed: {exc}"], []
    problems = [f"{test_id} FAILED: {description}" for test_id, description, ok in results if not ok]
    passed = sum(ok for _, _, ok in results)
    notes = [f"{passed}/{len(results)} database tests passed"]
    notes += [f"{'PASS' if ok else 'FAIL'}  {test_id}  {description}" for test_id, description, ok in results]
    return problems, notes


# ---------------------------------------------------------------------------------------------
# V-13 Research results behind the feasibility study
# ---------------------------------------------------------------------------------------------
def csv_rows(rel: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(read(rel))))


@check("V-13", "Feasibility-study headline figures match the result files", "AC-P1-07")
def v13_research_results() -> CheckResult:
    problems: list[str] = []

    def require(condition: bool, message: str) -> None:
        if not condition:
            problems.append(message)

    try:
        meta = json.loads(read("research/results/mc_meta.json"))
        baseline = json.loads(read("research/results/baseline_backtests.json"))
        boot = csv_rows("research/results/mc_bootstrap.csv")
        grid = csv_rows("research/results/mc_parametric_grid.csv")
        policy = tomllib.loads(read("config/trading_policy.toml"))
    except (ValueError, csv.Error, tomllib.TOMLDecodeError) as exc:
        return [f"cannot read the research results: {exc}"], []
    min_paths = policy.get("research", {}).get("min_monte_carlo_paths", 10_000)
    paths = meta.get("paths_per_configuration", 0)
    require(paths >= min_paths, f"Monte Carlo used {paths} paths per configuration; the policy needs >= {min_paths}")

    variants = baseline.get("variants", {})
    require(len(variants) == 9, f"expected 9 pre-registered baseline variants, found {len(variants)}")
    with_edge = sorted(name for name, data in variants.items() if data.get("evidence_of_edge") is not False)
    require(not with_edge, f"the study reports no evidence of edge, but the results show it for {with_edge}")
    passing = sorted(name for name, data in baseline.get("walk_forward", {}).items()
                     if data.get("passes_wfa_criterion") is not False)
    require(not passing, f"the study reports no passing walk-forward run, but the results show {passing}")

    def p_reach(row: dict[str, str]) -> float:
        return float(row["p_reach"])

    permitted = [row for row in boot if row.get("permitted_by_policy") == "True"]
    require(len(boot) == meta.get("configurations", {}).get("bootstrap"), "bootstrap rows differ from mc_meta.json")
    require(len(permitted) == 360, f"expected 360 permitted bootstrap configurations, found {len(permitted)}")
    if permitted:
        require(max(map(p_reach, permitted)) == 0.0,
                "a permitted bootstrap configuration reaches $6,000 (the study reports 0.00%)")
        require(max(map(p_reach, boot)) <= 0.0001, "a reference bootstrap configuration exceeds 0.01%")
        losses = [float(row["p_loss"]) for row in permitted]
        require(round(min(losses) * 100) == 62 and round(max(losses) * 100) == 99,
                "P(end below $300) for permitted configurations differs from the reported 62% to 99%")
    grid_permitted = [row for row in grid if row.get("permitted_by_policy") == "True"]
    for edge, reported in {"0.1": 0.0027, "0.2": 0.0920, "0.3": 0.5465}.items():
        found = max((p_reach(row) for row in grid_permitted if row.get("net_edge_r") == edge), default=None)
        require(found is not None and abs(found - reported) < 1e-9,
                f"best permitted P(reach) at +{edge}R is {found}; the study reports {reported}")
    best = max(map(p_reach, permitted), default=float("nan"))
    return problems, [f"{paths:,} paths per configuration; {len(permitted)} permitted bootstrap configurations, "
                      f"highest P(reach $6,000) {best:.2%}"]


# ---------------------------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="AURUM AI CAPITAL - Phase 1 verification (V2.0 blueprint)")
    parser.add_argument("-v", "--verbose", action="store_true", help="show notes for every check")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    print("AURUM AI CAPITAL - Phase 1 verification (V2.0 blueprint)")
    print(f"Root: {ROOT}")
    print(f"Python {sys.version.split()[0]}, SQLite {sqlite3.sqlite_version}")
    print("This script connects to nothing (no network, no MetaTrader 5, no AI provider).")
    print()
    failed = 0
    for check_id, title, ac, fn in CHECKS:
        try:
            problems, notes = fn()
        except Exception as exc:  # a crashing check is a failed check
            problems, notes = [f"check crashed: {type(exc).__name__}: {exc}"], []
        status = "PASS" if not problems else "FAIL"
        failed += bool(problems)
        summary = f" - {notes[0]}" if notes else ""
        print(f"[{status}] {check_id} {title} ({ac}){summary}")
        detail = notes[1:] if (args.verbose or check_id == "V-12") else []
        for note in detail:
            print(f"         {note}")
        for problem in problems:
            print(f"         ! {problem}")
    print()
    passed = len(CHECKS) - failed
    print(f"Summary: {passed}/{len(CHECKS)} checks passed. RESULT: {'PASS' if failed == 0 else 'FAIL'}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
