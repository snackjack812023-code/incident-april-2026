#!/usr/bin/env python3
"""AURUM AI CAPITAL - Phase 1 verification script.

Standard library only. Requires Python 3.11 or newer (tomllib).
It connects to nothing: no network, no MetaTrader 5, no AI provider, no trading account.

Checks
  V-01  Required files exist and are not empty ......................... AC-P1-01
  V-02  Document control headers (ID, version, status) ................. AC-P1-01
  V-03  Required sections and identifiers in each document ............ AC-P1-01
  V-04  TP-01..TP-29 traceability: policy, config file, test matrix .... AC-P1-03
  V-05  Trading policy values match the CEO mandate .................... AC-P1-02
  V-06  .env.example: placeholders only, safe defaults (TC-ENV-001) .... AC-P1-04
  V-07  .gitignore excludes secrets and runtime data ................... AC-P1-04
  V-08  No secrets or e-mail addresses in project files ................ AC-P1-04
  V-09  Relative Markdown links resolve ................................ AC-P1-01
  V-10  No MetaTrader5 import and no order functions in code ........... AC-P1-06
  V-11  Schema DDL compiles (STRICT tables, integrity, foreign keys) ... AC-P1-05
  V-12  Database integrity tests TC-DB-001..TC-DB-015 .................. AC-P1-05

Usage:  python scripts/verify_phase1.py [--verbose]
Exit:   0 = all checks passed, 1 = at least one check failed, 2 = unsupported Python.
"""

from __future__ import annotations

import argparse
import hashlib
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
    "docs/reports/PHASE_1_COMPLETION_REPORT.md",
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
    "docs/reports/PHASE_1_COMPLETION_REPORT.md": "AURUM-RPT-P1",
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
                                "## 13. Top Risks", "## 15. Approval"],
    "docs/COMPANY_POLICY.md": ids("TP-", 1, 29) + ids("NT-", 1, 20) + ids("AP-", 1, 12) + ids("FP-", 1, 6)
    + ids("DP-", 1, 7) + ["## 8. Emergency Stop Policy", "## 12. Policy Change Management"],
    "docs/SYSTEM_ARCHITECTURE.md": ids("ADR-", 1, 14, 3) + ids("RC-", 1, 22) + ids("RM-", 1, 3) + ids("F-", 1, 18)
    + ids("Q", 1, 8, 1) + ["## 7. Risk Management Engine", "### 8.2 Duplicate-order prevention",
                           "### 12.2 Structured outputs and validation", "### 12.5 Budget enforcement",
                           "### 16.1 Emergency Stop mechanics", "### 16.2 Fail-safe matrix"],
    "docs/AGENT_ROLES.md": [f"| AG-{n:02d} | {name}" for n, name in enumerate(AGENTS, start=1)],
    "docs/DATABASE_SCHEMA.md": ["```sql", "## 5. Integrity Rules Enforced by the Database"],
    "docs/DEVELOPMENT_ROADMAP.md": [f"### Phase {n} " for n in range(1, 10)]
    + [ac for phase, count in AC_COUNTS.items() for ac in ids(f"AC-P{phase}-", 1, count)]
    + ["Acceptance criterion", "## 4. Global Definition of Done"],
    "docs/SECURITY_POLICY.md": ["## 5. Secrets Management", "## 9. Host Hardening Checklist",
                                "### 11.5 Live-trading multi-key arming", "## 15. Incident Response"]
    + ids("SM-", 1, 12) + ids("IAM-", 1, 10) + ids("H-", 1, 18) + ids("PB-", 1, 9) + ids("T-", 1, 17)
    + ids("LLM", 1, 10) + ["K1 ", "K2 ", "K3 ", "K4 ", "K5 "],
    "docs/TEST_PLAN.md": ["## 7. Coverage and Quality Gates", "## 8. Policy-to-Test Traceability Matrix",
                          "## 10. Fault-Injection Matrix"]
    + ids("TC-FI-", 1, 18, 3) + ids("TC-DB-", 1, 15, 3) + ids("F-", 1, 18) + ids("P-RISK-", 1, 6),
    "docs/reports/PHASE_1_COMPLETION_REPORT.md": ids("AC-P1-", 1, 8),
    "README.md": ["DEMO ONLY", "verify_phase1.py"],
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
# V-04 TP-01..TP-29 traceability
# ---------------------------------------------------------------------------------------------
@check("V-04", "TP-01..TP-29 traceability: policy, config file, test matrix", "AC-P1-03")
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
    for n in range(1, 30):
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
    return problems, ["29 rules traced (14 CEO-mandated, 15 proposed)"]


# ---------------------------------------------------------------------------------------------
# V-05 Trading policy values
# ---------------------------------------------------------------------------------------------
EXPECTED_POLICY: dict[tuple[str, str], object] = {
    ("scope", "asset"): "XAUUSD",
    ("scope", "account_currency"): "USD",
    ("scope", "initial_capital_usd"): 300.0,
    ("scope", "long_term_goal_usd"): 6000.0,
    ("scope", "default_operating_mode"): "DEMO_MANUAL",
    ("scope", "allowed_account_trade_modes"): ["DEMO"],
    ("scope", "live_trading_enabled"): False,
    ("ceo_mandated", "max_new_trades_per_trading_day"): 1,
    ("ceo_mandated", "default_risk_pct"): 0.5,
    ("ceo_mandated", "hard_max_risk_pct"): 1.0,
    ("ceo_mandated", "stop_loss_required"): True,
    ("ceo_mandated", "martingale_allowed"): False,
    ("ceo_mandated", "revenge_trading_allowed"): False,
    ("ceo_mandated", "averaging_down_allowed"): False,
    ("ceo_mandated", "stop_loss_widening_allowed"): False,
    ("ceo_mandated", "max_drawdown_pct_from_equity_hwm"): 5.0,
    ("ceo_mandated", "no_trade_on_incomplete_data"): True,
    ("ceo_mandated", "broker_spec_verification_required"): True,
    ("ceo_mandated", "ai_may_modify_policy"): False,
    ("ceo_mandated", "ai_may_bypass_risk_engine"): False,
    ("ceo_mandated", "risk_engine_is_deterministic"): True,
    ("ceo_mandated", "risk_engine_has_veto"): True,
    ("ceo_mandated", "demo_only_default"): True,
    ("ceo_mandated", "auto_enable_live_trading"): False,
    ("operational", "max_open_positions"): 1,
    ("operational", "risk_base"): "MIN_OF_BALANCE_AND_EQUITY",
    ("operational", "lot_rounding"): "DOWN",
    ("operational", "below_min_lot_action"): "NO_TRADE",
    ("operational", "strategy_origin_required"): True,
    ("operational", "drawdown_breach_action"): "HALT_AND_FLATTEN",
    ("operational", "resume_after_halt_requires"): "CEO",
    ("operational", "dedicated_account_required"): True,
    ("operational", "elevated_risk_requires_ceo_approval"): True,
    ("operational", "elevated_risk_allowed_after_loss"): False,
    ("ai_governance", "ai_role"): "ADVISORY_ONLY",
    ("ai_governance", "on_budget_exhausted"): "NO_TRADE",
    ("ai_governance", "on_invalid_output"): "NO_TRADE",
}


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


@check("V-05", "Trading policy values match the CEO mandate", "AC-P1-02")
def v05_policy_values() -> CheckResult:
    path = ROOT / "config/trading_policy.toml"
    try:
        policy = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        return [f"cannot parse config/trading_policy.toml: {exc}"], []

    def get(section: str, key: str) -> object:
        return policy.get(section, {}).get(key)

    problems = []
    for (section, key), expected in EXPECTED_POLICY.items():
        actual = get(section, key)
        if not same_value(actual, expected):
            problems.append(f"[{section}] {key} = {actual!r}, expected {expected!r}")

    modes = get("scope", "allowed_operating_modes") or []
    if "LIVE" in modes:
        problems.append("[scope] allowed_operating_modes must not contain LIVE")
    if get("scope", "default_operating_mode") not in modes:
        problems.append("[scope] default_operating_mode is not an allowed mode")

    def require(condition: bool, message: str) -> None:
        if not condition:
            problems.append(message)

    default_risk = number(get("ceo_mandated", "default_risk_pct"))
    hard_max = number(get("ceo_mandated", "hard_max_risk_pct"))
    max_dd = number(get("ceo_mandated", "max_drawdown_pct_from_equity_hwm"))
    warn_dd = number(get("operational", "drawdown_warning_pct"))
    require(default_risk is not None and hard_max is not None and 0 < default_risk <= hard_max <= 1.0,
            "risk: need 0 < default_risk_pct <= hard_max_risk_pct <= 1.0")
    require(warn_dd is not None and max_dd is not None and 0 < warn_dd < max_dd,
            "drawdown: need 0 < drawdown_warning_pct < max_drawdown_pct_from_equity_hwm")
    ratio = number(get("operational", "max_cost_to_risk_ratio"))
    require(ratio is not None and 0 < ratio <= 1, "max_cost_to_risk_ratio must be in (0, 1]")
    spread = number(get("operational", "max_spread_points"))
    require(spread is not None and spread >= 0, "max_spread_points must be >= 0 (0 = unset = NO TRADE)")
    slippage = number(get("operational", "slippage_buffer_pct_of_risk"))
    require(slippage is not None and 0 <= slippage < 100, "slippage_buffer_pct_of_risk must be in [0, 100)")
    attempts = number(get("operational", "max_order_send_attempts_per_day"))
    require(attempts is not None and 1 <= attempts <= 3, "max_order_send_attempts_per_day must be 1..3")
    validity = number(get("operational", "approval_validity_minutes"))
    require(validity is not None and validity > 0, "approval_validity_minutes must be > 0")
    daily = number(get("ai_governance", "max_daily_budget_usd"))
    monthly = number(get("ai_governance", "max_monthly_budget_usd"))
    require(daily is not None and monthly is not None and 0 < daily <= monthly,
            "AI budget: need 0 < max_daily_budget_usd <= max_monthly_budget_usd")
    sessions = number(get("ai_governance", "max_committee_sessions_per_day"))
    require(sessions is not None and sessions >= 1, "max_committee_sessions_per_day must be >= 1")
    for key, value in policy.get("data_quality", {}).items():
        value_number = number(value)
        require(value_number is not None and value_number > 0, f"[data_quality] {key} must be a positive number")

    status = get("policy", "status")
    notes = [f"policy {get('policy', 'id')} v{get('policy', 'version')}, status {status}"]
    if status == "APPROVED":
        require(bool(get("policy", "approved_by")) and bool(get("policy", "approved_at_utc")),
                "APPROVED policy needs approved_by and approved_at_utc")
    elif status == "DRAFT_PENDING_CEO_APPROVAL":
        notes.append("awaiting CEO approval (expected in Phase 1)")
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
            if float(env.get(key, "inf")) > float(ceilings.get(ceiling_key, 0)):
                problems.append(f"{key} exceeds the policy ceiling {ceiling_key}")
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
                    "*.db-shm", "*.sqlite", "*.sqlite3", "backups/", "logs/", "runtime/", "exports/"]


@check("V-07", ".gitignore excludes secrets and runtime data", "AC-P1-04")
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
              "order_attempts", "positions", "position_modifications", "deals", "ledger_entries", "agent_runs"],
    "index": ["ux_order_intents_one_entry_per_day", "ux_positions_one_open"],
    "trigger": ["trg_audit_log_chain", "trg_audit_log_no_update", "trg_audit_log_no_delete",
                "trg_order_intents_no_cancel_after_send", "trg_order_intents_terminal_final",
                "trg_order_intents_entry_requires_approve", "trg_order_intents_terms_immutable",
                "trg_positions_no_sl_widening", "trg_position_mods_old_sl_matches",
                "trg_position_mods_no_sl_widening", "trg_approvals_decision_final", "trg_ledger_no_update",
                "trg_ledger_no_delete", "trg_risk_evaluations_no_update", "trg_risk_evaluations_no_delete"],
    "view": ["v_open_positions_without_sl", "v_daily_entry_count"],
}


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
                       planned: int | None = 1_270_000) -> None:
        con.execute(
            "INSERT INTO risk_evaluations (evaluation_id, evaluation_type, proposal_id, snapshot_id, decision,"
            " reason_codes_json, checks_json, lot, risk_pct, allowed_risk_micros, planned_risk_micros,"
            " inputs_sha256, policy_version, policy_sha256, engine_version, evaluated_at_utc)"
            " VALUES (?, ?, NULL, NULL, ?, '[]', '[]', ?, ?, ?, ?, ?, '1.0.0', ?, 'verify', ?)",
            (eid, etype, decision, lot, risk, allowed, planned, HASH, HASH, T0))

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
    record("TC-DB-001", "second ENTRY intent on the same trading day rejected; an unsent cancelled intent frees "
                        "the slot", second_rejected, cancel_ok, reuse_ok)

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
    record("TC-DB-004", "a second open position on the account is rejected",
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
    record("TC-DB-007", "risk above 1%, planned > allowed, or an approved entry without lot or risk is rejected",
           raises_integrity_error(lambda: add_evaluation("EV-X1", risk=1.01)),
           raises_integrity_error(lambda: add_evaluation("EV-X2", planned=1_400_000)),
           raises_integrity_error(lambda: add_evaluation("EV-X3", lot=None)),
           raises_integrity_error(lambda: add_evaluation("EV-X4", risk=None)),
           runs_cleanly(lambda: add_evaluation("EV-X5", risk=1.0)))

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

    # Final consistency of the test database ------------------------------------------------
    record("TC-DB-END", "test database passes integrity_check and foreign_key_check afterwards",
           con.execute("PRAGMA integrity_check").fetchone()[0] == "ok",
           not con.execute("PRAGMA foreign_key_check").fetchall())
    con.close()
    return sorted(results)


@check("V-12", "Database integrity tests TC-DB-001..TC-DB-015", "AC-P1-05")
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
# Runner
# ---------------------------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description="AURUM AI CAPITAL - Phase 1 verification")
    parser.add_argument("-v", "--verbose", action="store_true", help="show notes for every check")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    print("AURUM AI CAPITAL - Phase 1 verification")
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
