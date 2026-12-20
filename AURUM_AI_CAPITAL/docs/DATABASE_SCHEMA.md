# AURUM AI CAPITAL — Database Schema

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-005 |
| Version | 2.0.0 |
| Status | DRAFT — Pending CEO Approval (V2.0) |
| Owner | CTO |
| Approver | Founder & CEO |
| Engine | SQLite ≥ 3.38 (STRICT tables, built-in JSON functions) |
| Verified | DDL in §4 and §6 compiles and its integrity triggers are exercised by `scripts/verify_phase1.py` |
| V2.0 changes | Risk experiments (TP-35); entry and position caps read from the active experiment (TP-01, TP-15); 5% risk ceiling (TP-03); no hedging; AI response cache and event types (AP-13) |
| Last updated | 2026-12-20 |

---

## 1. Purpose and Scope

This document specifies the SQLite schema for every module in SYSTEM_ARCHITECTURE §4. The DDL below is the
reference for the Phase 2 migrations. Tables are introduced in the phase that needs them (§9), but they are
designed together so later phases do not require breaking changes.

The database is the source of truth for **decisions, approvals and audit**. The broker (MT5) is the source of
truth for **positions and fills** (ADR-010); broker facts are imported and reconciled.

## 2. Conventions

### 2.1 General

| Topic | Convention |
|---|---|
| Naming | `snake_case`; tables plural; time columns end in `_utc`; money columns end in `_micros` |
| Strictness | Every table is `STRICT` (column types enforced) |
| Keys | `INTEGER PRIMARY KEY` for internal rows; `TEXT` public IDs (UUID or prefixed IDs) for entities referenced across modules |
| Timestamps | `TEXT`, ISO-8601 UTC with milliseconds and `Z`, for example `2026-12-20T05:04:00.000Z`. Lexicographic order equals time order |
| Trading day | `TEXT` `YYYY-MM-DD`: the date on which the trading day ends at 17:00 America/New_York (TP-16) |
| Money | `INTEGER` micro-units of the account currency (1 USD = 1,000,000 micros), so sums are exact |
| Prices and volumes | `REAL`, as delivered by MT5. Risk calculations convert to `Decimal` in code |
| Booleans | `INTEGER` with `CHECK (x IN (0,1))` |
| JSON | `TEXT` with `CHECK (json_valid(x))` |
| Enumerations | `TEXT` with `CHECK (x IN (...))` |
| Immutability | Decision and fact tables reject `UPDATE`/`DELETE` through triggers; corrections are new rows |

### 2.2 Connection settings (applied on every connection)

```text
PRAGMA foreign_keys = ON;        -- enforce references
PRAGMA journal_mode = WAL;       -- concurrent readers (aurum-api) with one writer (aurum-core)
PRAGMA synchronous = FULL;       -- durability for financial records
PRAGMA busy_timeout = 5000;      -- wait up to 5 s for locks
PRAGMA trusted_schema = OFF;     -- hardening: schema may only use innocuous functions
```

### 2.3 Migrations

- Forward-only numbered SQL files in `migrations/` (`0001_init.sql`, `0002_...`), recorded in `schema_migrations` with a SHA-256 checksum.
- A backup is taken before every migration. A checksum mismatch on an applied migration stops start-up.
- Each migration ships with tests: `PRAGMA integrity_check`, `PRAGMA foreign_key_check`, and the trigger tests in §5.

## 3. Entity Overview

```mermaid
erDiagram
    MARKET_SNAPSHOTS ||--o{ STRATEGY_SIGNALS : feeds
    STRATEGY_REGISTRY ||--o{ STRATEGY_SIGNALS : generates
    STRATEGY_SIGNALS ||--o{ COMMITTEE_SESSIONS : triggers
    COMMITTEE_SESSIONS ||--o{ AGENT_RUNS : contains
    COMMITTEE_SESSIONS ||--o| TRADE_PROPOSALS : produces
    TRADE_PROPOSALS ||--o{ RISK_EVALUATIONS : "evaluated by"
    RISK_EVALUATIONS ||--o| APPROVALS : requires
    RISK_EVALUATIONS ||--o{ ORDER_INTENTS : authorises
    ORDER_INTENTS ||--o{ ORDER_ATTEMPTS : has
    ORDER_INTENTS ||--o| POSITIONS : opens
    POSITIONS ||--o{ POSITION_MODIFICATIONS : has
    POSITIONS ||--o| JOURNAL_ENTRIES : "documented in"
    BROKER_ACCOUNTS ||--o{ ORDER_INTENTS : owns
    BROKER_ACCOUNTS ||--|| RISK_STATE : has
    BROKER_ACCOUNTS ||--o{ DEALS : records
    STRATEGY_REGISTRY ||--o{ RISK_EXPERIMENTS : "tested in"
    RISK_EXPERIMENTS ||--o{ RISK_EVALUATIONS : governs
```

## 4. Table Definitions

### 4.1 Governance and system

```sql
CREATE TABLE schema_migrations (
    version          INTEGER PRIMARY KEY,
    name             TEXT NOT NULL,
    checksum_sha256  TEXT NOT NULL CHECK (length(checksum_sha256) = 64),
    applied_at_utc   TEXT NOT NULL
) STRICT;

CREATE TABLE policy_versions (
    id               INTEGER PRIMARY KEY,
    policy_id        TEXT NOT NULL,
    version          TEXT NOT NULL,
    file_sha256      TEXT NOT NULL CHECK (length(file_sha256) = 64),
    status           TEXT NOT NULL CHECK (status IN ('DRAFT','APPROVED','SUPERSEDED','REJECTED')),
    rationale        TEXT NOT NULL,
    approved_by      TEXT,
    approved_at_utc  TEXT,
    effective_at_utc TEXT,
    created_at_utc   TEXT NOT NULL,
    UNIQUE (policy_id, version),
    CHECK (status <> 'APPROVED' OR (approved_by IS NOT NULL AND approved_at_utc IS NOT NULL))
) STRICT;

CREATE TRIGGER trg_policy_versions_no_delete BEFORE DELETE ON policy_versions
BEGIN SELECT RAISE(ABORT, 'policy_versions cannot be deleted'); END;

-- Singleton row (id = 1). LIVE is deliberately not an allowed operating mode (TP-14).
-- BACKTEST runs offline in the research lab (backtest_runs) and never sets the runtime mode.
CREATE TABLE system_state (
    id                     INTEGER PRIMARY KEY CHECK (id = 1),
    operating_mode         TEXT NOT NULL DEFAULT 'DEMO_MANUAL'
                           CHECK (operating_mode IN ('SIMULATION','DEMO_MANUAL','DEMO_AUTO')),
    active_experiment_id   TEXT REFERENCES risk_experiments(experiment_id),   -- NULL = Conservative defaults (TP-35)
    kill_switch            INTEGER NOT NULL DEFAULT 0 CHECK (kill_switch IN (0,1)),
    halt_scope             TEXT CHECK (halt_scope IN ('HALT','HALT_AND_FLATTEN')),
    halt_reason            TEXT,
    halted_at_utc          TEXT,
    active_policy_version  TEXT,
    updated_at_utc         TEXT NOT NULL
) STRICT;

CREATE TABLE kill_switch_events (
    id              INTEGER PRIMARY KEY,
    action          TEXT NOT NULL CHECK (action IN ('ACTIVATE','DEACTIVATE')),
    scope           TEXT CHECK (scope IN ('HALT','HALT_AND_FLATTEN')),
    trigger_source  TEXT NOT NULL CHECK (trigger_source IN ('CEO','AUTO','FILE','SYSTEM')),
    reason          TEXT NOT NULL,
    actor           TEXT NOT NULL,
    created_at_utc  TEXT NOT NULL
) STRICT;

CREATE TRIGGER trg_kill_switch_events_no_update BEFORE UPDATE ON kill_switch_events
BEGIN SELECT RAISE(ABORT, 'kill_switch_events are immutable'); END;
CREATE TRIGGER trg_kill_switch_events_no_delete BEFORE DELETE ON kill_switch_events
BEGIN SELECT RAISE(ABORT, 'kill_switch_events are immutable'); END;

-- aurum-api writes only: commands, approvals, users.last_login_at_utc and its own audit records (ADR-003).
CREATE TABLE commands (
    id                INTEGER PRIMARY KEY,
    command_id        TEXT NOT NULL UNIQUE,
    command_type      TEXT NOT NULL CHECK (command_type IN
                      ('APPROVE','REJECT','KILL','RESUME','SET_MODE','ACK_SPEC_CHANGE')),
    payload_json      TEXT NOT NULL CHECK (json_valid(payload_json)),
    issued_by         TEXT NOT NULL,
    issued_at_utc     TEXT NOT NULL,
    status            TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING','PROCESSED','REJECTED')),
    processed_at_utc  TEXT,
    result_json       TEXT CHECK (result_json IS NULL OR json_valid(result_json))
) STRICT;

CREATE TABLE users (
    id                     INTEGER PRIMARY KEY,
    username               TEXT NOT NULL UNIQUE,
    role                   TEXT NOT NULL CHECK (role IN ('CEO','OPERATOR','VIEWER')),
    password_hash          TEXT NOT NULL,   -- argon2id hash, never plaintext
    totp_secret_encrypted  BLOB,            -- Phase 7; encryption key from environment
    is_active              INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1)),
    created_at_utc         TEXT NOT NULL,
    last_login_at_utc      TEXT
) STRICT;

-- Company Management: register of CEO directives.
CREATE TABLE ceo_directives (
    id              INTEGER PRIMARY KEY,
    directive_id    TEXT NOT NULL UNIQUE,
    title           TEXT NOT NULL,
    body            TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN','DONE','CANCELLED')),
    issued_at_utc   TEXT NOT NULL,
    due_at_utc      TEXT,
    closed_at_utc   TEXT
) STRICT;

CREATE TABLE component_heartbeats (
    component       TEXT PRIMARY KEY,
    status          TEXT NOT NULL CHECK (status IN ('OK','DEGRADED','DOWN')),
    last_beat_utc   TEXT NOT NULL,
    details_json    TEXT CHECK (details_json IS NULL OR json_valid(details_json))
) STRICT;

CREATE TABLE system_events (
    id                   INTEGER PRIMARY KEY,
    ts_utc               TEXT NOT NULL,
    severity             TEXT NOT NULL CHECK (severity IN ('SEV1','SEV2','SEV3','SEV4','INFO')),
    component            TEXT NOT NULL,
    event_type           TEXT NOT NULL,
    message              TEXT NOT NULL,
    details_json         TEXT CHECK (details_json IS NULL OR json_valid(details_json)),
    incident_id          TEXT,
    acknowledged_by      TEXT,
    acknowledged_at_utc  TEXT
) STRICT;

CREATE INDEX ix_system_events_ts ON system_events (ts_utc);
```

### 4.2 Audit log (append-only, hash-chained)

`row_hash = SHA-256(prev_hash || canonical_json(ts_utc, actor_type, actor_id, action, entity_type, entity_id, payload_json))`,
computed by `aurum.audit`. The first row uses 64 zeros as `prev_hash`. The trigger enforces chain linkage; the
audit verifier recomputes every hash. The latest `row_hash` is exported daily to Google Sheets
(`Audit_Anchors`) as an external witness.

```sql
CREATE TABLE audit_log (
    id            INTEGER PRIMARY KEY,
    ts_utc        TEXT NOT NULL,
    actor_type    TEXT NOT NULL CHECK (actor_type IN ('SYSTEM','AGENT','HUMAN')),
    actor_id      TEXT NOT NULL,
    action        TEXT NOT NULL,
    entity_type   TEXT NOT NULL,
    entity_id     TEXT,
    payload_json  TEXT NOT NULL CHECK (json_valid(payload_json)),
    prev_hash     TEXT NOT NULL CHECK (length(prev_hash) = 64),
    row_hash      TEXT NOT NULL UNIQUE CHECK (length(row_hash) = 64)
) STRICT;

CREATE INDEX ix_audit_log_entity ON audit_log (entity_type, entity_id);

CREATE TRIGGER trg_audit_log_chain BEFORE INSERT ON audit_log
WHEN NEW.prev_hash IS NOT COALESCE(
    (SELECT row_hash FROM audit_log ORDER BY id DESC LIMIT 1),
    '0000000000000000000000000000000000000000000000000000000000000000')
BEGIN SELECT RAISE(ABORT, 'audit_log: prev_hash does not match the chain head'); END;

CREATE TRIGGER trg_audit_log_no_update BEFORE UPDATE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;

CREATE TRIGGER trg_audit_log_no_delete BEFORE DELETE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log is append-only'); END;
```

### 4.3 Broker and market data

```sql
CREATE TABLE broker_accounts (
    account_login      INTEGER PRIMARY KEY,
    server             TEXT NOT NULL,
    company            TEXT,
    currency           TEXT NOT NULL,
    leverage           INTEGER,
    trade_mode         TEXT NOT NULL CHECK (trade_mode IN ('DEMO','CONTEST','REAL')),
    margin_mode        TEXT CHECK (margin_mode IN ('NETTING','HEDGING','EXCHANGE')),
    is_expected        INTEGER NOT NULL CHECK (is_expected IN (0,1)),
    first_seen_utc     TEXT NOT NULL,
    last_verified_utc  TEXT NOT NULL
) STRICT;

CREATE TABLE account_snapshots (
    id                  INTEGER PRIMARY KEY,
    account_login       INTEGER NOT NULL REFERENCES broker_accounts(account_login),
    captured_at_utc     TEXT NOT NULL,
    balance_micros      INTEGER NOT NULL,
    equity_micros       INTEGER NOT NULL,
    margin_micros       INTEGER NOT NULL,
    free_margin_micros  INTEGER NOT NULL,
    margin_level_pct    REAL,
    currency            TEXT NOT NULL
) STRICT;

CREATE INDEX ix_account_snapshots_time ON account_snapshots (account_login, captured_at_utc);

CREATE TABLE symbol_specs (
    id                    INTEGER PRIMARY KEY,
    symbol                TEXT NOT NULL,
    captured_at_utc       TEXT NOT NULL,
    contract_size         REAL NOT NULL CHECK (contract_size > 0),
    tick_size             REAL NOT NULL CHECK (tick_size > 0),
    tick_value            REAL NOT NULL CHECK (tick_value > 0),
    tick_value_profit     REAL,
    tick_value_loss       REAL,
    digits                INTEGER NOT NULL,
    point                 REAL NOT NULL CHECK (point > 0),
    volume_min            REAL NOT NULL CHECK (volume_min > 0),
    volume_step           REAL NOT NULL CHECK (volume_step > 0),
    volume_max            REAL NOT NULL,
    stops_level_points    INTEGER NOT NULL CHECK (stops_level_points >= 0),
    freeze_level_points   INTEGER NOT NULL CHECK (freeze_level_points >= 0),
    filling_modes         INTEGER NOT NULL,
    trade_mode            INTEGER NOT NULL,
    currency_profit       TEXT NOT NULL,
    currency_margin       TEXT NOT NULL,
    static_fields_sha256  TEXT NOT NULL CHECK (length(static_fields_sha256) = 64),
    raw_json              TEXT NOT NULL CHECK (json_valid(raw_json)),
    acknowledged_by       TEXT,
    acknowledged_at_utc   TEXT,
    CHECK (volume_max >= volume_min)
) STRICT;

CREATE INDEX ix_symbol_specs_time ON symbol_specs (symbol, captured_at_utc);

CREATE TABLE market_bars (
    symbol           TEXT NOT NULL,
    timeframe        TEXT NOT NULL CHECK (timeframe IN ('M1','M5','M15','M30','H1','H4','D1')),
    open_time_utc    TEXT NOT NULL,
    open             REAL NOT NULL,
    high             REAL NOT NULL,
    low              REAL NOT NULL,
    close            REAL NOT NULL,
    tick_volume      INTEGER NOT NULL CHECK (tick_volume >= 0),
    spread_points    INTEGER,
    real_volume      INTEGER,
    source           TEXT NOT NULL DEFAULT 'MT5',
    ingested_at_utc  TEXT NOT NULL,
    PRIMARY KEY (symbol, timeframe, open_time_utc),
    CHECK (low <= high AND low <= open AND low <= close AND high >= open AND high >= close)
) STRICT, WITHOUT ROWID;

CREATE TABLE tick_samples (
    id             INTEGER PRIMARY KEY,
    symbol         TEXT NOT NULL,
    time_utc       TEXT NOT NULL,
    bid            REAL NOT NULL CHECK (bid > 0),
    ask            REAL NOT NULL,
    spread_points  INTEGER NOT NULL CHECK (spread_points >= 0),
    CHECK (ask >= bid)
) STRICT;

CREATE INDEX ix_tick_samples_time ON tick_samples (symbol, time_utc);

CREATE TABLE data_quality_checks (
    id              INTEGER PRIMARY KEY,
    checked_at_utc  TEXT NOT NULL,
    check_type      TEXT NOT NULL,
    scope           TEXT NOT NULL,
    passed          INTEGER NOT NULL CHECK (passed IN (0,1)),
    details_json    TEXT CHECK (details_json IS NULL OR json_valid(details_json))
) STRICT;

-- Frozen, hashed bundle of every input used for one decision (SYSTEM_ARCHITECTURE §10).
CREATE TABLE market_snapshots (
    snapshot_id     TEXT PRIMARY KEY,
    symbol          TEXT NOT NULL,
    as_of_utc       TEXT NOT NULL,
    created_at_utc  TEXT NOT NULL,
    payload_json    TEXT NOT NULL CHECK (json_valid(payload_json)),
    payload_sha256  TEXT NOT NULL CHECK (length(payload_sha256) = 64),
    quality_passed  INTEGER NOT NULL CHECK (quality_passed IN (0,1))
) STRICT;
```

### 4.4 Economic calendar and news

```sql
CREATE TABLE economic_events (
    id                INTEGER PRIMARY KEY,
    source            TEXT NOT NULL,
    source_event_id   TEXT NOT NULL,
    title             TEXT NOT NULL,
    country           TEXT,
    currency          TEXT NOT NULL,
    impact            TEXT NOT NULL CHECK (impact IN ('LOW','MEDIUM','HIGH')),
    scheduled_at_utc  TEXT NOT NULL,
    actual            TEXT,
    forecast          TEXT,
    previous          TEXT,
    fetched_at_utc    TEXT NOT NULL,
    UNIQUE (source, source_event_id)
) STRICT;

CREATE INDEX ix_economic_events_time ON economic_events (scheduled_at_utc);

CREATE TABLE news_items (
    id                INTEGER PRIMARY KEY,
    source            TEXT NOT NULL,
    url               TEXT NOT NULL,
    url_sha256        TEXT NOT NULL UNIQUE CHECK (length(url_sha256) = 64),
    title             TEXT NOT NULL,
    summary           TEXT,
    published_at_utc  TEXT NOT NULL,
    fetched_at_utc    TEXT NOT NULL,
    injection_flag    INTEGER NOT NULL DEFAULT 0 CHECK (injection_flag IN (0,1))
) STRICT;
```

### 4.5 AI agents, committee and strategy

```sql
CREATE TABLE agent_registry (
    agent_id         TEXT NOT NULL CHECK (agent_id GLOB 'AG-[0-9][0-9]'),
    agent_version    TEXT NOT NULL,
    name             TEXT NOT NULL,
    tier             TEXT NOT NULL CHECK (tier IN ('MVP','POST_MVP')),
    model            TEXT NOT NULL,
    effort           TEXT NOT NULL CHECK (effort IN ('low','medium','high','xhigh','max')),
    prompt_sha256    TEXT NOT NULL CHECK (length(prompt_sha256) = 64),
    schema_version   TEXT NOT NULL,
    status           TEXT NOT NULL CHECK (status IN ('SHADOW','ACTIVE','DISABLED','RETIRED')),
    approved_by      TEXT,
    approved_at_utc  TEXT,
    created_at_utc   TEXT NOT NULL,
    PRIMARY KEY (agent_id, agent_version)
) STRICT;

CREATE TABLE strategy_registry (
    strategy_id      TEXT NOT NULL,
    version          TEXT NOT NULL,
    name             TEXT NOT NULL,
    spec_path        TEXT NOT NULL,
    spec_sha256      TEXT NOT NULL CHECK (length(spec_sha256) = 64),
    status           TEXT NOT NULL CHECK (status IN ('DRAFT','BACKTESTED','APPROVED','SUSPENDED','RETIRED')),
    approved_by      TEXT,
    approved_at_utc  TEXT,
    created_at_utc   TEXT NOT NULL,
    PRIMARY KEY (strategy_id, version),
    CHECK (status <> 'APPROVED' OR (approved_by IS NOT NULL AND approved_at_utc IS NOT NULL))
) STRICT;

CREATE TABLE strategy_signals (
    signal_id         TEXT PRIMARY KEY,
    strategy_id       TEXT NOT NULL,
    strategy_version  TEXT NOT NULL,
    snapshot_id       TEXT NOT NULL REFERENCES market_snapshots(snapshot_id),
    generated_at_utc  TEXT NOT NULL,
    expires_at_utc    TEXT NOT NULL,
    direction         TEXT NOT NULL CHECK (direction IN ('BUY','SELL')),
    entry_ref_price   REAL NOT NULL CHECK (entry_ref_price > 0),
    sl_price          REAL NOT NULL CHECK (sl_price > 0),
    tp_price          REAL,
    features_json     TEXT NOT NULL CHECK (json_valid(features_json)),
    FOREIGN KEY (strategy_id, strategy_version) REFERENCES strategy_registry(strategy_id, version),
    CHECK ((direction = 'BUY'  AND sl_price < entry_ref_price) OR
           (direction = 'SELL' AND sl_price > entry_ref_price))
) STRICT;

CREATE TABLE committee_sessions (
    session_id      TEXT PRIMARY KEY,
    trading_day     TEXT NOT NULL,
    snapshot_id     TEXT NOT NULL REFERENCES market_snapshots(snapshot_id),
    signal_id       TEXT REFERENCES strategy_signals(signal_id),
    state           TEXT NOT NULL CHECK (state IN
                    ('OPEN','ANALYSTS','CIO','REVIEW','RISK','APPROVAL','EXECUTION','CLOSED')),
    outcome         TEXT CHECK (outcome IN ('PROCEED','NO_TRADE')),
    outcome_reason  TEXT,
    opened_at_utc   TEXT NOT NULL,
    closed_at_utc   TEXT
) STRICT;

CREATE INDEX ix_committee_sessions_day ON committee_sessions (trading_day);

-- One row per completed agent call (written once, then immutable).
CREATE TABLE agent_runs (
    id                      INTEGER PRIMARY KEY,
    run_id                  TEXT NOT NULL UNIQUE,
    session_id              TEXT REFERENCES committee_sessions(session_id),
    trading_day             TEXT NOT NULL,
    agent_id                TEXT NOT NULL,
    agent_version           TEXT NOT NULL,
    provider                TEXT NOT NULL,
    model_requested         TEXT NOT NULL,
    model_served            TEXT,
    effort                  TEXT,
    prompt_sha256           TEXT NOT NULL CHECK (length(prompt_sha256) = 64),
    input_json              TEXT NOT NULL CHECK (json_valid(input_json)),
    output_json             TEXT CHECK (output_json IS NULL OR json_valid(output_json)),
    validation_status       TEXT NOT NULL CHECK (validation_status IN
                            ('VALID','INVALID','MISSING','SKIPPED_BUDGET','BLOCKED_SECRET')),
    validation_errors_json  TEXT CHECK (validation_errors_json IS NULL OR json_valid(validation_errors_json)),
    stop_reason             TEXT,
    input_tokens            INTEGER NOT NULL DEFAULT 0 CHECK (input_tokens >= 0),
    output_tokens           INTEGER NOT NULL DEFAULT 0 CHECK (output_tokens >= 0),
    cache_read_tokens       INTEGER NOT NULL DEFAULT 0 CHECK (cache_read_tokens >= 0),
    cost_micros             INTEGER NOT NULL DEFAULT 0 CHECK (cost_micros >= 0),
    latency_ms              INTEGER,
    trigger_event           TEXT NOT NULL DEFAULT 'SIGNAL_REVIEW' CHECK (trigger_event IN
                            ('SIGNAL_REVIEW','HIGH_IMPACT_NEWS','DAILY_REPORT','WEEKLY_REVIEW',
                             'INCIDENT_SUMMARY','CEO_REQUEST')),       -- AP-13: AI runs only on events
    cache_hit               INTEGER NOT NULL DEFAULT 0 CHECK (cache_hit IN (0,1)),
    started_at_utc          TEXT NOT NULL,
    finished_at_utc         TEXT NOT NULL,
    FOREIGN KEY (agent_id, agent_version) REFERENCES agent_registry(agent_id, agent_version)
) STRICT;

CREATE INDEX ix_agent_runs_day ON agent_runs (trading_day);

CREATE TRIGGER trg_agent_runs_no_update BEFORE UPDATE ON agent_runs
BEGIN SELECT RAISE(ABORT, 'agent_runs are immutable'); END;
CREATE TRIGGER trg_agent_runs_no_delete BEFORE DELETE ON agent_runs
BEGIN SELECT RAISE(ABORT, 'agent_runs are immutable'); END;

-- Budget reservations and actuals (SYSTEM_ARCHITECTURE §12.5).
CREATE TABLE ai_budget_ledger (
    id             INTEGER PRIMARY KEY,
    ts_utc         TEXT NOT NULL,
    trading_day    TEXT NOT NULL,
    month          TEXT NOT NULL CHECK (month GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]'),
    run_id         TEXT NOT NULL,
    entry_type     TEXT NOT NULL CHECK (entry_type IN ('RESERVE','RELEASE','ACTUAL')),
    amount_micros  INTEGER NOT NULL
) STRICT;

CREATE INDEX ix_ai_budget_ledger_period ON ai_budget_ledger (trading_day, month);

-- AP-13: identical agent inputs inside the time-to-live reuse an earlier validated output (no new API cost).
CREATE TABLE ai_response_cache (
    cache_key        TEXT PRIMARY KEY CHECK (length(cache_key) = 64),  -- SHA-256 of agent, version, prompt and input
    agent_id         TEXT NOT NULL,
    agent_version    TEXT NOT NULL,
    output_json      TEXT NOT NULL CHECK (json_valid(output_json)),
    source_run_id    TEXT NOT NULL REFERENCES agent_runs(run_id),
    created_at_utc   TEXT NOT NULL,
    expires_at_utc   TEXT NOT NULL,
    hits             INTEGER NOT NULL DEFAULT 0 CHECK (hits >= 0),
    CHECK (created_at_utc < expires_at_utc)
) STRICT;

CREATE TABLE trade_proposals (
    proposal_id         TEXT PRIMARY KEY,
    session_id          TEXT NOT NULL UNIQUE REFERENCES committee_sessions(session_id),
    signal_id           TEXT NOT NULL REFERENCES strategy_signals(signal_id),
    direction           TEXT NOT NULL CHECK (direction IN ('BUY','SELL')),
    requested_risk_pct  REAL NOT NULL CHECK (requested_risk_pct > 0 AND requested_risk_pct <= 5.0),
    entry_ref_price     REAL NOT NULL,
    sl_price            REAL NOT NULL,
    tp_price            REAL,
    created_at_utc      TEXT NOT NULL
) STRICT;
```

### 4.6 Risk, approval and execution

```sql
-- TP-35 / RMP-02: an experiment activates one risk profile with one entries cap, one drawdown limit and one
-- strategy version. Without an ACTIVE experiment the Conservative defaults apply (0.5%, 1 entry, 1 position, 5%).
CREATE TABLE risk_experiments (
    experiment_id        TEXT PRIMARY KEY,
    profile              TEXT NOT NULL CHECK (profile IN ('CONSERVATIVE','BALANCED','AGGRESSIVE','EXTREME_RESEARCH')),
    risk_pct             REAL NOT NULL CHECK (risk_pct > 0 AND risk_pct <= 5.0),            -- TP-03
    max_entries_per_day  INTEGER NOT NULL CHECK (max_entries_per_day BETWEEN 1 AND 5),      -- TP-01
    max_open_positions   INTEGER NOT NULL CHECK (max_open_positions BETWEEN 1 AND 3),       -- TP-15
    dd_limit_pct         REAL NOT NULL CHECK (dd_limit_pct IN (5.0, 10.0, 15.0, 20.0, 30.0)),  -- TP-09
    entry_mode           TEXT NOT NULL CHECK (entry_mode IN ('SINGLE','MULTIPLE','CONTROLLED_PYRAMIDING')),
    strategy_id          TEXT NOT NULL,
    strategy_version     TEXT NOT NULL,
    operating_mode       TEXT NOT NULL CHECK (operating_mode IN ('SIMULATION','DEMO_MANUAL','DEMO_AUTO')),
    account_type         TEXT NOT NULL CHECK (account_type IN ('STANDARD','CENT','MICRO')),
    starts_on            TEXT NOT NULL,
    ends_on              TEXT NOT NULL,
    preregistration_ref  TEXT NOT NULL,
    evaluation_ref       TEXT,                    -- Phase 5 evaluation report (RMP-03, RMP-20)
    status               TEXT NOT NULL CHECK (status IN ('DRAFT','APPROVED','ACTIVE','HALTED','COMPLETED','REVOKED')),
    approved_by          TEXT,
    approved_at_utc      TEXT,
    effective_at_utc     TEXT,
    created_at_utc       TEXT NOT NULL,
    FOREIGN KEY (strategy_id, strategy_version) REFERENCES strategy_registry(strategy_id, version),
    CHECK ((profile = 'CONSERVATIVE'     AND risk_pct = 0.5 AND max_open_positions = 1) OR
           (profile = 'BALANCED'         AND risk_pct = 1.0 AND max_open_positions <= 2) OR
           (profile = 'AGGRESSIVE'       AND risk_pct = 2.0 AND max_open_positions <= 3) OR
           (profile = 'EXTREME_RESEARCH' AND risk_pct >= 3.0 AND risk_pct <= 5.0)),       -- TP-35
    CHECK (dd_limit_pct >= 3 * risk_pct),                                                  -- coherence (TP-09)
    CHECK (starts_on <= ends_on),
    CHECK (status IN ('DRAFT','REVOKED') OR (approved_by IS NOT NULL AND approved_at_utc IS NOT NULL)),
    CHECK (operating_mode = 'SIMULATION' OR profile = 'CONSERVATIVE' OR evaluation_ref IS NOT NULL),  -- RMP-03
    CHECK (profile = 'CONSERVATIVE' OR effective_at_utc IS NULL OR
           julianday(effective_at_utc) - julianday(approved_at_utc) >= 3.0)                -- 72 h (RMP-04)
) STRICT;

-- Approved parameters are immutable (RMP-02); only the lifecycle status and effective time may change.
CREATE TRIGGER trg_risk_experiments_terms_immutable BEFORE UPDATE OF
    profile, risk_pct, max_entries_per_day, max_open_positions, dd_limit_pct, entry_mode, strategy_id,
    strategy_version, operating_mode, account_type, starts_on, ends_on, preregistration_ref
    ON risk_experiments
WHEN OLD.status <> 'DRAFT'
BEGIN SELECT RAISE(ABORT, 'risk_experiments: approved parameters are immutable; create a new experiment'); END;
CREATE TRIGGER trg_risk_experiments_no_delete BEFORE DELETE ON risk_experiments
BEGIN SELECT RAISE(ABORT, 'risk_experiments cannot be deleted'); END;

CREATE TABLE risk_state (
    account_login               INTEGER PRIMARY KEY REFERENCES broker_accounts(account_login),
    equity_hwm_micros           INTEGER NOT NULL CHECK (equity_hwm_micros > 0),
    hwm_updated_at_utc          TEXT NOT NULL,
    current_drawdown_pct        REAL NOT NULL DEFAULT 0 CHECK (current_drawdown_pct >= 0),
    loss_streak                 INTEGER NOT NULL DEFAULT 0 CHECK (loss_streak >= 0),
    last_trade_result           TEXT NOT NULL DEFAULT 'NONE' CHECK (last_trade_result IN ('WIN','LOSS','NONE')),
    cooldown_until_trading_day  TEXT,
    start_of_day_equity_micros  INTEGER CHECK (start_of_day_equity_micros IS NULL OR start_of_day_equity_micros > 0),
    daily_block_trading_day     TEXT,                                            -- TP-33 daily-loss block
    profit_lock_floor_micros    INTEGER CHECK (profit_lock_floor_micros IS NULL OR profit_lock_floor_micros > 0),
    risk_multiplier             REAL NOT NULL DEFAULT 1.0 CHECK (risk_multiplier > 0 AND risk_multiplier <= 1.0),
    updated_at_utc              TEXT NOT NULL
) STRICT;

CREATE TABLE equity_hwm_events (
    id              INTEGER PRIMARY KEY,
    account_login   INTEGER NOT NULL REFERENCES broker_accounts(account_login),
    ts_utc          TEXT NOT NULL,
    event_type      TEXT NOT NULL CHECK (event_type IN
                    ('INIT','NEW_HIGH','CAPITAL_DEPOSIT','CAPITAL_WITHDRAWAL','REBASELINE')),
    old_hwm_micros  INTEGER,
    new_hwm_micros  INTEGER NOT NULL CHECK (new_hwm_micros > 0),
    reason          TEXT NOT NULL,
    approved_by     TEXT,
    CHECK (event_type NOT IN ('CAPITAL_DEPOSIT','CAPITAL_WITHDRAWAL','REBASELINE') OR approved_by IS NOT NULL)
) STRICT;

CREATE TRIGGER trg_equity_hwm_events_no_update BEFORE UPDATE ON equity_hwm_events
BEGIN SELECT RAISE(ABORT, 'equity_hwm_events are immutable'); END;
CREATE TRIGGER trg_equity_hwm_events_no_delete BEFORE DELETE ON equity_hwm_events
BEGIN SELECT RAISE(ABORT, 'equity_hwm_events are immutable'); END;

-- Every Risk Engine decision (ENTRY, execution REVALIDATION, SL/TP MODIFICATION). Immutable.
CREATE TABLE risk_evaluations (
    evaluation_id        TEXT PRIMARY KEY,
    evaluation_type      TEXT NOT NULL CHECK (evaluation_type IN ('ENTRY','REVALIDATION','MODIFICATION')),
    proposal_id          TEXT REFERENCES trade_proposals(proposal_id),
    snapshot_id          TEXT REFERENCES market_snapshots(snapshot_id),
    decision             TEXT NOT NULL CHECK (decision IN ('APPROVE','REJECT')),
    reason_codes_json    TEXT NOT NULL CHECK (json_valid(reason_codes_json)),
    checks_json          TEXT NOT NULL CHECK (json_valid(checks_json)),
    lot                  REAL,
    risk_pct             REAL CHECK (risk_pct IS NULL OR (risk_pct > 0 AND risk_pct <= 5.0)),   -- TP-03
    experiment_id        TEXT REFERENCES risk_experiments(experiment_id),
    risk_multiplier      REAL CHECK (risk_multiplier IS NULL OR (risk_multiplier > 0 AND risk_multiplier <= 1.0)),
    allowed_risk_micros  INTEGER,
    planned_risk_micros  INTEGER,
    inputs_sha256        TEXT NOT NULL CHECK (length(inputs_sha256) = 64),
    policy_version       TEXT NOT NULL,
    policy_sha256        TEXT NOT NULL CHECK (length(policy_sha256) = 64),
    engine_version       TEXT NOT NULL,
    evaluated_at_utc     TEXT NOT NULL,
    -- IS NOT NULL tests are explicit: a CHECK that evaluates to NULL would pass.
    CHECK (evaluation_type <> 'ENTRY' OR decision <> 'APPROVE' OR
           (lot IS NOT NULL AND lot > 0 AND risk_pct IS NOT NULL
            AND allowed_risk_micros IS NOT NULL AND planned_risk_micros IS NOT NULL
            AND planned_risk_micros <= allowed_risk_micros))
) STRICT;

-- TP-02 / TP-35: an approved entry never risks more than the active experiment allows (0.5% without one).
CREATE TRIGGER trg_risk_evaluations_within_experiment BEFORE INSERT ON risk_evaluations
WHEN NEW.evaluation_type = 'ENTRY' AND NEW.decision = 'APPROVE' AND NEW.risk_pct > COALESCE(
    (SELECT risk_pct FROM risk_experiments WHERE experiment_id = NEW.experiment_id AND status = 'ACTIVE'), 0.5)
BEGIN SELECT RAISE(ABORT, 'TP-02/TP-35: risk above the active experiment'); END;

CREATE TRIGGER trg_risk_evaluations_no_update BEFORE UPDATE ON risk_evaluations
BEGIN SELECT RAISE(ABORT, 'risk_evaluations are immutable'); END;
CREATE TRIGGER trg_risk_evaluations_no_delete BEFORE DELETE ON risk_evaluations
BEGIN SELECT RAISE(ABORT, 'risk_evaluations are immutable'); END;

CREATE TABLE approvals (
    approval_id       TEXT PRIMARY KEY,
    evaluation_id     TEXT NOT NULL UNIQUE REFERENCES risk_evaluations(evaluation_id),
    requested_at_utc  TEXT NOT NULL,
    expires_at_utc    TEXT NOT NULL,
    channel           TEXT NOT NULL CHECK (channel IN ('DASHBOARD','AUTO_DEMO')),
    decision          TEXT CHECK (decision IN ('APPROVED','REJECTED','EXPIRED')),
    decided_by        TEXT,
    decided_at_utc    TEXT,
    comment           TEXT,
    CHECK (decision IS NULL OR (decided_by IS NOT NULL AND decided_at_utc IS NOT NULL))
) STRICT;

CREATE TRIGGER trg_approvals_decision_final BEFORE UPDATE ON approvals
WHEN OLD.decision IS NOT NULL
BEGIN SELECT RAISE(ABORT, 'approvals: a recorded decision is final'); END;
CREATE TRIGGER trg_approvals_no_delete BEFORE DELETE ON approvals
BEGIN SELECT RAISE(ABORT, 'approvals cannot be deleted'); END;

CREATE TABLE order_intents (
    intent_id             TEXT PRIMARY KEY,
    account_login         INTEGER NOT NULL REFERENCES broker_accounts(account_login),
    trading_day           TEXT NOT NULL,
    intent_type           TEXT NOT NULL CHECK (intent_type IN ('ENTRY','CLOSE','FLATTEN')),
    evaluation_id         TEXT NOT NULL REFERENCES risk_evaluations(evaluation_id),
    approval_id           TEXT REFERENCES approvals(approval_id),
    symbol                TEXT NOT NULL,
    direction             TEXT NOT NULL CHECK (direction IN ('BUY','SELL')),
    volume                REAL NOT NULL CHECK (volume > 0),
    sl_price              REAL,
    tp_price              REAL,
    magic                 INTEGER NOT NULL,
    comment               TEXT NOT NULL CHECK (length(comment) <= 31),
    state                 TEXT NOT NULL CHECK (state IN ('CREATED','AWAITING_APPROVAL','READY','SENDING',
                          'RETRY_WAIT','UNKNOWN','FILLED','PROTECTED','CLOSED','EMERGENCY_CLOSED',
                          'FAILED','CANCELLED')),
    created_at_utc        TEXT NOT NULL,
    state_changed_at_utc  TEXT NOT NULL,
    CHECK (intent_type <> 'ENTRY' OR (sl_price IS NOT NULL AND sl_price > 0))
) STRICT;

-- TP-01: at most N live ENTRY intents per account per trading day. N comes from the ACTIVE experiment
-- (1 without one) and never exceeds the code ceiling of 5. A cancelled, never-sent intent frees its slot.
CREATE TRIGGER trg_order_intents_entry_cap BEFORE INSERT ON order_intents
WHEN NEW.intent_type = 'ENTRY' AND (
    SELECT COUNT(*) FROM order_intents
    WHERE account_login = NEW.account_login AND trading_day = NEW.trading_day
      AND intent_type = 'ENTRY' AND state <> 'CANCELLED'
) >= MIN(5, COALESCE((
    SELECT e.max_entries_per_day FROM system_state s
    JOIN risk_experiments e ON e.experiment_id = s.active_experiment_id
    WHERE s.id = 1 AND e.status = 'ACTIVE'), 1))
BEGIN SELECT RAISE(ABORT, 'TP-01: daily entry cap reached'); END;

CREATE TRIGGER trg_order_intents_no_cancel_after_send BEFORE UPDATE OF state ON order_intents
WHEN NEW.state = 'CANCELLED' AND OLD.state NOT IN ('CREATED','AWAITING_APPROVAL','READY')
BEGIN SELECT RAISE(ABORT, 'order_intents: an intent that reached SENDING cannot be cancelled'); END;

CREATE TRIGGER trg_order_intents_terminal_final BEFORE UPDATE OF state ON order_intents
WHEN OLD.state IN ('CLOSED','EMERGENCY_CLOSED','FAILED','CANCELLED') AND NEW.state <> OLD.state
BEGIN SELECT RAISE(ABORT, 'order_intents: terminal states are final'); END;

CREATE TRIGGER trg_order_intents_no_delete BEFORE DELETE ON order_intents
BEGIN SELECT RAISE(ABORT, 'order_intents cannot be deleted'); END;

-- TP-12 / TP-13: no ENTRY intent can exist without an APPROVE decision of type ENTRY from the Risk Engine (veto).
CREATE TRIGGER trg_order_intents_entry_requires_approve BEFORE INSERT ON order_intents
WHEN NEW.intent_type = 'ENTRY' AND NOT EXISTS (
    SELECT 1 FROM risk_evaluations
    WHERE evaluation_id = NEW.evaluation_id AND decision = 'APPROVE' AND evaluation_type = 'ENTRY')
BEGIN SELECT RAISE(ABORT, 'TP-12/TP-13: an ENTRY intent requires an APPROVE risk evaluation'); END;

-- The approved order terms cannot be changed after creation; a different order needs a new intent.
CREATE TRIGGER trg_order_intents_terms_immutable BEFORE UPDATE OF
    evaluation_id, intent_type, account_login, trading_day, symbol, direction, volume, sl_price, magic, comment
    ON order_intents
BEGIN SELECT RAISE(ABORT, 'order_intents: approved order terms are immutable'); END;

CREATE TABLE order_attempts (
    id                   INTEGER PRIMARY KEY,
    intent_id            TEXT NOT NULL REFERENCES order_intents(intent_id),
    attempt_no           INTEGER NOT NULL CHECK (attempt_no BETWEEN 1 AND 3),
    sent_at_utc          TEXT NOT NULL,
    request_json         TEXT NOT NULL CHECK (json_valid(request_json)),
    result_json          TEXT CHECK (result_json IS NULL OR json_valid(result_json)),
    retcode              INTEGER,
    retcode_class        TEXT CHECK (retcode_class IN ('SUCCESS','RETRIABLE','UNKNOWN','FATAL')),
    broker_order_ticket  INTEGER,
    UNIQUE (intent_id, attempt_no)
) STRICT;

-- Mirrors broker reality. sl_price may be NULL only transiently; v_open_positions_without_sl raises SEV1.
CREATE TABLE positions (
    position_ticket      INTEGER PRIMARY KEY,
    account_login        INTEGER NOT NULL REFERENCES broker_accounts(account_login),
    intent_id            TEXT UNIQUE REFERENCES order_intents(intent_id),
    symbol               TEXT NOT NULL,
    direction            TEXT NOT NULL CHECK (direction IN ('BUY','SELL')),
    volume               REAL NOT NULL CHECK (volume > 0),
    open_price           REAL NOT NULL,
    sl_price             REAL,
    tp_price             REAL,
    magic                INTEGER,
    status               TEXT NOT NULL CHECK (status IN ('OPEN','CLOSED')),
    opened_at_utc        TEXT NOT NULL,
    closed_at_utc        TEXT,
    close_price          REAL,
    close_reason         TEXT CHECK (close_reason IN ('SL','TP','FLATTEN','EMERGENCY','CEO_MANUAL','OTHER')),
    gross_pnl_micros     INTEGER,
    commission_micros    INTEGER,
    swap_micros          INTEGER,
    net_pnl_micros       INTEGER,
    planned_risk_micros  INTEGER,
    r_multiple           REAL,
    CHECK (status <> 'CLOSED' OR (closed_at_utc IS NOT NULL AND close_reason IS NOT NULL))
) STRICT;

-- TP-15 / TP-07: open positions per account <= the ACTIVE experiment's maximum (1 without one), never above 3.
CREATE TRIGGER trg_positions_max_open BEFORE INSERT ON positions
WHEN NEW.status = 'OPEN' AND (
    SELECT COUNT(*) FROM positions WHERE account_login = NEW.account_login AND status = 'OPEN'
) >= MIN(3, COALESCE((
    SELECT e.max_open_positions FROM system_state s
    JOIN risk_experiments e ON e.experiment_id = s.active_experiment_id
    WHERE s.id = 1 AND e.status = 'ACTIVE'), 1))
BEGIN SELECT RAISE(ABORT, 'TP-15: maximum open positions reached'); END;

-- RMP-08: no hedging. A position opposite to an open position in the same symbol is rejected.
CREATE TRIGGER trg_positions_no_hedge BEFORE INSERT ON positions
WHEN NEW.status = 'OPEN' AND EXISTS (
    SELECT 1 FROM positions WHERE account_login = NEW.account_login AND symbol = NEW.symbol
      AND status = 'OPEN' AND direction <> NEW.direction)
BEGIN SELECT RAISE(ABORT, 'RMP-08: opposite position in the same symbol (hedging) is prohibited'); END;

-- A closed position never reopens (the broker never reopens one).
CREATE TRIGGER trg_positions_no_reopen BEFORE UPDATE OF status ON positions
WHEN OLD.status = 'CLOSED' AND NEW.status <> 'CLOSED'
BEGIN SELECT RAISE(ABORT, 'positions: a closed position cannot be reopened'); END;

-- TP-08: stop loss may only move in the risk-reducing direction and may never be removed.
CREATE TRIGGER trg_positions_no_sl_widening BEFORE UPDATE OF sl_price ON positions
WHEN OLD.sl_price IS NOT NULL AND (
       NEW.sl_price IS NULL
    OR (OLD.direction = 'BUY'  AND NEW.sl_price < OLD.sl_price)
    OR (OLD.direction = 'SELL' AND NEW.sl_price > OLD.sl_price))
BEGIN SELECT RAISE(ABORT, 'TP-08: stop-loss widening or removal is prohibited'); END;

CREATE TABLE position_modifications (
    id                INTEGER PRIMARY KEY,
    position_ticket   INTEGER NOT NULL REFERENCES positions(position_ticket),
    evaluation_id     TEXT NOT NULL REFERENCES risk_evaluations(evaluation_id),
    requested_by      TEXT NOT NULL,
    requested_at_utc  TEXT NOT NULL,
    old_sl            REAL,              -- NULL only when protecting a position that has no SL
    new_sl            REAL NOT NULL,     -- removal is impossible
    old_tp            REAL,
    new_tp            REAL,
    status            TEXT NOT NULL CHECK (status IN ('REQUESTED','APPLIED','REJECTED','FAILED')),
    result_json       TEXT CHECK (result_json IS NULL OR json_valid(result_json))
) STRICT;

CREATE TRIGGER trg_position_mods_old_sl_matches BEFORE INSERT ON position_modifications
WHEN NEW.old_sl IS NOT (SELECT sl_price FROM positions WHERE position_ticket = NEW.position_ticket)
BEGIN SELECT RAISE(ABORT, 'position_modifications: old_sl must equal the current position SL'); END;

CREATE TRIGGER trg_position_mods_no_sl_widening BEFORE INSERT ON position_modifications
WHEN ((SELECT direction FROM positions WHERE position_ticket = NEW.position_ticket) = 'BUY'
         AND NEW.new_sl < NEW.old_sl)
  OR ((SELECT direction FROM positions WHERE position_ticket = NEW.position_ticket) = 'SELL'
         AND NEW.new_sl > NEW.old_sl)
BEGIN SELECT RAISE(ABORT, 'TP-08: stop-loss widening is prohibited'); END;

-- Imported broker deal history (facts). Balance operations have no symbol.
CREATE TABLE deals (
    deal_ticket        INTEGER PRIMARY KEY,
    account_login      INTEGER NOT NULL REFERENCES broker_accounts(account_login),
    order_ticket       INTEGER,
    position_ticket    INTEGER,
    time_utc           TEXT NOT NULL,
    deal_type          TEXT NOT NULL,
    entry              TEXT NOT NULL CHECK (entry IN ('IN','OUT','INOUT','OUT_BY')),
    symbol             TEXT,
    volume             REAL NOT NULL,
    price              REAL NOT NULL,
    profit_micros      INTEGER NOT NULL,
    commission_micros  INTEGER NOT NULL,
    swap_micros        INTEGER NOT NULL,
    fee_micros         INTEGER NOT NULL DEFAULT 0,
    magic              INTEGER,
    comment            TEXT,
    imported_at_utc    TEXT NOT NULL
) STRICT;

CREATE INDEX ix_deals_position ON deals (position_ticket);

CREATE TRIGGER trg_deals_no_update BEFORE UPDATE ON deals
BEGIN SELECT RAISE(ABORT, 'deals are imported broker facts and immutable'); END;
CREATE TRIGGER trg_deals_no_delete BEFORE DELETE ON deals
BEGIN SELECT RAISE(ABORT, 'deals are imported broker facts and immutable'); END;
```

### 4.7 Journal, finance and performance

```sql
CREATE TABLE journal_entries (
    id                INTEGER PRIMARY KEY,
    position_ticket   INTEGER NOT NULL UNIQUE REFERENCES positions(position_ticket),
    session_id        TEXT REFERENCES committee_sessions(session_id),
    strategy_id       TEXT,
    strategy_version  TEXT,
    thesis            TEXT NOT NULL,
    agent_views_json  TEXT NOT NULL CHECK (json_valid(agent_views_json)),
    outcome_summary   TEXT,
    r_multiple        REAL,
    lessons           TEXT,
    created_at_utc    TEXT NOT NULL,
    updated_at_utc    TEXT NOT NULL
) STRICT;

-- Append-only ledger. Corrections are REVERSAL entries (FP-02, FP-03).
CREATE TABLE ledger_entries (
    id                 INTEGER PRIMARY KEY,
    entry_date         TEXT NOT NULL,
    category           TEXT NOT NULL CHECK (category IN ('CAPITAL_DEPOSIT','CAPITAL_WITHDRAWAL',
                       'TRADING_PNL','COMMISSION','SWAP','AI_API_COST','INFRASTRUCTURE_COST',
                       'DATA_COST','OTHER_COST','REVERSAL')),
    amount_micros      INTEGER NOT NULL,
    currency           TEXT NOT NULL,
    is_demo            INTEGER NOT NULL CHECK (is_demo IN (0,1)),
    reference_type     TEXT,
    reference_id       TEXT,
    reverses_entry_id  INTEGER REFERENCES ledger_entries(id),
    description        TEXT NOT NULL,
    recorded_by        TEXT NOT NULL,
    created_at_utc     TEXT NOT NULL,
    CHECK (category <> 'REVERSAL' OR reverses_entry_id IS NOT NULL)
) STRICT;

CREATE TRIGGER trg_ledger_no_update BEFORE UPDATE ON ledger_entries
BEGIN SELECT RAISE(ABORT, 'ledger_entries are append-only; post a REVERSAL instead'); END;
CREATE TRIGGER trg_ledger_no_delete BEFORE DELETE ON ledger_entries
BEGIN SELECT RAISE(ABORT, 'ledger_entries are append-only; post a REVERSAL instead'); END;

CREATE TABLE daily_performance (
    trading_day            TEXT NOT NULL,
    account_login          INTEGER NOT NULL REFERENCES broker_accounts(account_login),
    start_equity_micros    INTEGER NOT NULL,
    end_equity_micros      INTEGER NOT NULL,
    realized_pnl_micros    INTEGER NOT NULL,
    trades_opened          INTEGER NOT NULL CHECK (trades_opened BETWEEN 0 AND 5),
    experiment_id          TEXT REFERENCES risk_experiments(experiment_id),
    max_drawdown_pct       REAL NOT NULL,
    ai_cost_micros         INTEGER NOT NULL DEFAULT 0,
    no_trade_reasons_json  TEXT CHECK (no_trade_reasons_json IS NULL OR json_valid(no_trade_reasons_json)),
    PRIMARY KEY (trading_day, account_login)
) STRICT;
```

### 4.8 Backtesting and forward testing

```sql
CREATE TABLE backtest_runs (
    run_id               TEXT PRIMARY KEY,
    strategy_id          TEXT NOT NULL,
    strategy_version     TEXT NOT NULL,
    preregistration_ref  TEXT NOT NULL,
    data_start_utc       TEXT NOT NULL,
    in_sample_end_utc    TEXT NOT NULL,
    data_end_utc         TEXT NOT NULL,
    symbol_spec_id       INTEGER REFERENCES symbol_specs(id),
    cost_model_json      TEXT NOT NULL CHECK (json_valid(cost_model_json)),
    parameters_json      TEXT NOT NULL CHECK (json_valid(parameters_json)),
    code_version         TEXT NOT NULL,
    random_seed          INTEGER NOT NULL,
    status               TEXT NOT NULL CHECK (status IN ('RUNNING','COMPLETED','FAILED')),
    metrics_json         TEXT CHECK (metrics_json IS NULL OR json_valid(metrics_json)),
    started_at_utc       TEXT NOT NULL,
    finished_at_utc      TEXT,
    FOREIGN KEY (strategy_id, strategy_version) REFERENCES strategy_registry(strategy_id, version),
    CHECK (data_start_utc < in_sample_end_utc AND in_sample_end_utc < data_end_utc)
) STRICT;

CREATE TABLE backtest_trades (
    id              INTEGER PRIMARY KEY,
    run_id          TEXT NOT NULL REFERENCES backtest_runs(run_id),
    sample          TEXT NOT NULL CHECK (sample IN ('IN_SAMPLE','OUT_OF_SAMPLE')),
    entry_time_utc  TEXT NOT NULL,
    exit_time_utc   TEXT NOT NULL,
    direction       TEXT NOT NULL CHECK (direction IN ('BUY','SELL')),
    volume          REAL NOT NULL CHECK (volume > 0),
    entry_price     REAL NOT NULL,
    sl_price        REAL NOT NULL,
    tp_price        REAL,
    exit_price      REAL NOT NULL,
    exit_reason     TEXT NOT NULL,
    net_pnl_micros  INTEGER NOT NULL,
    r_multiple      REAL NOT NULL
) STRICT;

CREATE TABLE forward_test_runs (
    run_id            TEXT PRIMARY KEY,
    strategy_id       TEXT NOT NULL,
    strategy_version  TEXT NOT NULL,
    operating_mode    TEXT NOT NULL CHECK (operating_mode IN ('DEMO_MANUAL','DEMO_AUTO')),
    criteria_json     TEXT NOT NULL CHECK (json_valid(criteria_json)),
    started_on        TEXT NOT NULL,
    planned_end_on    TEXT NOT NULL,
    status            TEXT NOT NULL CHECK (status IN ('RUNNING','COMPLETED','ABORTED')),
    evaluation_json   TEXT CHECK (evaluation_json IS NULL OR json_valid(evaluation_json)),
    decided_by        TEXT,
    decided_at_utc    TEXT,
    FOREIGN KEY (strategy_id, strategy_version) REFERENCES strategy_registry(strategy_id, version)
) STRICT;
```

### 4.9 Notifications, reporting and backup

```sql
CREATE TABLE notifications (
    id              INTEGER PRIMARY KEY,
    channel         TEXT NOT NULL CHECK (channel IN ('LINE','DASHBOARD')),
    priority        TEXT NOT NULL CHECK (priority IN ('P1','P2','P3')),
    event_type      TEXT NOT NULL,
    dedupe_key      TEXT NOT NULL UNIQUE,
    retry_key       TEXT NOT NULL,           -- sent as X-Line-Retry-Key
    message         TEXT NOT NULL,
    status          TEXT NOT NULL CHECK (status IN ('QUEUED','SENT','FAILED','SUPPRESSED')),
    attempts        INTEGER NOT NULL DEFAULT 0,
    last_error      TEXT,
    created_at_utc  TEXT NOT NULL,
    sent_at_utc     TEXT
) STRICT;

CREATE TABLE report_exports (
    id              INTEGER PRIMARY KEY,
    destination     TEXT NOT NULL CHECK (destination IN ('GOOGLE_SHEETS')),
    report_type     TEXT NOT NULL,
    period          TEXT NOT NULL,
    payload_sha256  TEXT NOT NULL CHECK (length(payload_sha256) = 64),
    status          TEXT NOT NULL CHECK (status IN ('QUEUED','SENT','FAILED')),
    attempts        INTEGER NOT NULL DEFAULT 0,
    last_error      TEXT,
    created_at_utc  TEXT NOT NULL,
    sent_at_utc     TEXT,
    UNIQUE (destination, report_type, period)
) STRICT;

CREATE TABLE backup_runs (
    id               INTEGER PRIMARY KEY,
    started_at_utc   TEXT NOT NULL,
    finished_at_utc  TEXT,
    file_path        TEXT NOT NULL,
    size_bytes       INTEGER,
    sha256           TEXT CHECK (sha256 IS NULL OR length(sha256) = 64),
    integrity_ok     INTEGER CHECK (integrity_ok IN (0,1)),
    offsite_copied   INTEGER NOT NULL DEFAULT 0 CHECK (offsite_copied IN (0,1)),
    status           TEXT NOT NULL CHECK (status IN ('RUNNING','OK','FAILED')),
    error            TEXT
) STRICT;
```

## 5. Integrity Rules Enforced by the Database

These are the **last line of defence**. The Risk Engine and Execution Service enforce every rule first; a database
abort means an upstream defect and is raised as a SEV1 incident.

| Rule | Mechanism | Policy |
|---|---|---|
| Live ENTRY intents per trading day ≤ the active experiment's cap (1 without one, never above 5) | Trigger `trg_order_intents_entry_cap` | TP-01 |
| An intent that reached SENDING keeps the day's slot | Trigger `trg_order_intents_no_cancel_after_send` | COMPANY_POLICY §4.1 |
| Terminal intent states are final | Trigger `trg_order_intents_terminal_final` | ADR-012 |
| ENTRY intents carry a stop loss | `CHECK` on `order_intents` | TP-04 |
| No ENTRY intent without a Risk Engine APPROVE decision | Trigger `trg_order_intents_entry_requires_approve` | TP-12, TP-13 |
| Approved order terms cannot change after creation | Trigger `trg_order_intents_terms_immutable` | TP-12, TP-13 |
| Open positions ≤ the active experiment's maximum (1 without one, never above 3) | Trigger `trg_positions_max_open` | TP-15, TP-07 |
| No opposite positions in the same symbol (no hedging) | Trigger `trg_positions_no_hedge` | RMP-08 |
| A closed position never reopens | Trigger `trg_positions_no_reopen` | DP-02 |
| Stop loss never widened or removed | Triggers on `positions` and `position_modifications` | TP-08 |
| Signal stop on the correct side of entry | `CHECK` on `strategy_signals` | TP-04 |
| Risk per trade ≤ 5% (code ceiling) | `CHECK` on `risk_evaluations`, `trade_proposals` and `risk_experiments` | TP-03 |
| Approved entry risk ≤ the active experiment's risk (0.5% without one) | Trigger `trg_risk_evaluations_within_experiment` | TP-02, TP-35 |
| Experiments: profile ranges, entries cap 1–5, positions 1–3, drawdown level, limit ≥ 3 × risk, evaluation report for DEMO above Conservative, 72-hour escalation delay | `CHECK`s on `risk_experiments` | TP-09, TP-29, TP-35 |
| Approved experiment parameters immutable; experiments never deleted | Triggers on `risk_experiments` | RMP-02 |
| Approved entry: planned risk ≤ allowed risk | `CHECK` on `risk_evaluations` | TP-03 |
| At most 3 send attempts per intent | `CHECK` on `order_attempts.attempt_no` | TP-21 |
| LIVE mode impossible | `CHECK` on `system_state.operating_mode` | TP-14 |
| At most five trades opened per day (reporting) | `CHECK` on `daily_performance.trades_opened` | TP-01 |
| Audit log append-only and chained | Triggers on `audit_log` | DP-03 |
| Decisions and facts immutable | Triggers on `risk_evaluations`, `approvals`, `agent_runs`, `deals`, `ledger_entries`, `kill_switch_events`, `equity_hwm_events` | DP-02 |
| Capital flows and HWM re-baselines need an approver | `CHECK` on `equity_hwm_events` | TP-27, FP-03 |

## 6. Views

```sql
CREATE VIEW v_open_positions_without_sl AS
SELECT position_ticket, account_login, symbol, direction, volume, opened_at_utc
FROM positions
WHERE status = 'OPEN' AND (sl_price IS NULL OR sl_price <= 0);

CREATE VIEW v_daily_entry_count AS
SELECT account_login, trading_day, COUNT(*) AS entries
FROM order_intents
WHERE intent_type = 'ENTRY' AND state <> 'CANCELLED'
GROUP BY account_login, trading_day;

CREATE VIEW v_ai_cost_by_trading_day AS
SELECT trading_day, SUM(cost_micros) AS cost_micros, COUNT(*) AS runs
FROM agent_runs
GROUP BY trading_day;

CREATE VIEW v_ai_cost_by_month AS
SELECT substr(started_at_utc, 1, 7) AS month, SUM(cost_micros) AS cost_micros, COUNT(*) AS runs
FROM agent_runs
GROUP BY substr(started_at_utc, 1, 7);

-- Financial Dashboard (FP-09): AI cost per triggering event and cache effectiveness.
CREATE VIEW v_ai_cost_by_event AS
SELECT substr(started_at_utc, 1, 7) AS month, trigger_event, COUNT(*) AS runs, SUM(cache_hit) AS cache_hits,
       SUM(cost_micros) AS cost_micros
FROM agent_runs
GROUP BY substr(started_at_utc, 1, 7), trigger_event;

CREATE VIEW v_active_experiment AS
SELECT e.*
FROM system_state s
JOIN risk_experiments e ON e.experiment_id = s.active_experiment_id
WHERE s.id = 1 AND e.status = 'ACTIVE';
```

## 7. Data Retention

| Data | Retention |
|---|---|
| `audit_log`, `risk_evaluations`, `approvals`, `order_intents`, `order_attempts`, `positions`, `position_modifications`, `deals`, `ledger_entries`, `journal_entries`, `policy_versions` | At least 5 years (DP-03); never pruned automatically |
| `agent_runs` (full prompts and outputs) | 2 years in the live database, then archived to compressed, checksummed exports |
| `market_bars`, `market_snapshots`, `economic_events` | Kept indefinitely (research and reproducibility) |
| `tick_samples` | 90 days (hourly spread statistics are kept) |
| `system_events`, `notifications`, `report_exports` | 1 year |
| `component_heartbeats` | Latest row per component only |
| Backup files | 30 daily and 12 monthly copies |

## 8. Backup Notes

Backups use the SQLite online backup API so that the WAL is included consistently. A copy is accepted only after its
SHA-256 is recorded and `PRAGMA integrity_check` returns `ok`. Restore steps are in SYSTEM_ARCHITECTURE §17.

## 9. Phase Introduction Map

| Phase | Tables |
|---|---|
| 2 | `schema_migrations`, `policy_versions`, `system_state`, `kill_switch_events`, `component_heartbeats`, `system_events`, `audit_log`, `broker_accounts`, `account_snapshots`, `symbol_specs`, `market_bars`, `tick_samples`, `data_quality_checks`, `market_snapshots`, `economic_events`, `backup_runs` |
| 3 | `news_items`, `agent_registry`, `committee_sessions`, `agent_runs`, `ai_budget_ledger`, `ai_response_cache`, `ceo_directives` |
| 4 | `strategy_registry`, `strategy_signals`, `trade_proposals`, `risk_experiments`, `risk_state`, `equity_hwm_events`, `risk_evaluations` |
| 5 | `backtest_runs`, `backtest_trades` |
| 6 | `commands`, `users`, `approvals`, `order_intents`, `order_attempts`, `positions`, `position_modifications`, `deals`, `journal_entries`, `ledger_entries`, `notifications` |
| 7 | `daily_performance`, `report_exports` (and TOTP columns in use) |
| 9 | `forward_test_runs` |

## 10. Verification in Phase 1

`scripts/verify_phase1.py` extracts every `sql` block in this document, executes them in order on an in-memory SQLite
database with the §2.2 settings, and runs behavioural tests: chain enforcement and immutability of `audit_log`, the
daily entry cap with and without an active experiment, the cancellation rule, the Risk Engine approval requirement
for ENTRY intents, immutable order terms, the open-position cap and the no-hedging rule, both SL-widening guards, the
5% risk ceiling and the experiment risk limit, the experiment validation rules, the LIVE-mode block, and the finality
of approvals and ledger entries (TEST_PLAN §9.1, TC-DB-001 to TC-DB-019).
