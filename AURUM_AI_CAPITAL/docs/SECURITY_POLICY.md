# AURUM AI CAPITAL — Security Policy

| Field | Value |
|---|---|
| Document ID | AURUM-DOC-007 |
| Version | 2.0.0 |
| Status | DRAFT — Pending CEO Approval (V2.0) |
| Supersedes | 1.0.0 (Phase 1, 2026-12-20) |
| V2.0 changes | §10.4 repository security audit results and required actions; §11.4 demo lock extended to risk profiles and experiments; AI budget ceilings $0.50 per day and $5.00 per month |
| Owner | CTO |
| Approver | Founder & CEO |
| Related | [COMPANY_POLICY.md](COMPANY_POLICY.md), [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md), [TEST_PLAN.md](TEST_PLAN.md) |
| Last updated | 2026-12-20 |

---

## 1. Purpose and Scope

This policy protects the company's capital, credentials, data and decision integrity. It covers the AURUM software
(`aurum-core`, `aurum-api`), the Windows host, the MT5 terminal, external services (AI provider, LINE, Google, broker,
data sources), the Git repository, and the people who operate the system.

It implements the CEO's security requirements:

| CEO requirement | Where implemented |
|---|---|
| Store secrets in environment variables | §5 |
| Never send API keys or passwords to AI | §5 (SM-05), §6 |
| Validate AI structured output with a schema | §6, SYSTEM_ARCHITECTURE §12.2 |
| Prevent duplicate orders | §11.2, SYSTEM_ARCHITECTURE §8.2 |
| Detect stale market data | §11, SYSTEM_ARCHITECTURE §10 and §16.2 (F-06) |
| Emergency Stop | §11.3, COMPANY_POLICY §8 |
| Fail-safe when the API, database or MT5 fails | §11, SYSTEM_ARCHITECTURE §16.2 |
| Audit log of every decision | §12 |
| Limit the AI API budget | §6, SYSTEM_ARCHITECTURE §12.5 |
| Never enable live trading automatically | §11.4, §11.5 |
| AI must not modify the Trading Policy or bypass the Risk Engine | §11.1, COMPANY_POLICY §4.8 |

## 2. Security Principles

| ID | Principle |
|---|---|
| S1 | **Fail closed.** Any security or integrity doubt ends in NO TRADE or HALT, never in an uncontrolled action |
| S2 | **Least privilege.** Every process, account, key and agent gets only the access it needs |
| S3 | **Defence in depth.** Critical properties (stop loss, the daily entry cap, demo only, no duplicates) are enforced by at least two independent layers |
| S4 | **Secrets stay inside their boundary.** Environment variables only; never in Git, the database, logs, prompts, notifications or chat |
| S5 | **Zero trust towards AI output and external content.** AI output and news text are untrusted data, validated before use and never executed |
| S6 | **Deterministic gates.** Safety-critical decisions are made by deterministic, tested code, not by AI |
| S7 | **No inbound exposure.** The host accepts no inbound connections from the internet |
| S8 | **Everything auditable.** Every decision and every privileged action leaves a tamper-evident record |
| S9 | **Secure by default.** Live trading off, notifications off until configured, dashboard bound to localhost |
| S10 | **Stopping is easy; resuming is hard.** Emergency Stop needs one confirmed action; resuming needs CEO authentication and a reason |

## 3. Assets and Data Classification

| Class | Examples | Handling rules |
|---|---|---|
| **C4 Secret** | AI API key, MT5 password, LINE channel token and secret, Apps Script HMAC secret, dashboard session key, TOTP encryption key, backup encryption key | Environment variables only (§5). Never displayed, logged, sent to AI, committed or backed up in plaintext |
| **C3 Confidential** | MT5 login number and server, balances and trade history, audit log, dashboard password hash, CEO's LINE user ID and e-mail, Apps Script URL | Stored in the database or `.env` on an encrypted disk; masked in logs; never sent to AI; login number never in LINE messages |
| **C2 Internal** | Strategy specifications, prompts, schemas, policy file, architecture documents | Version-controlled; repository should be private (§10.4) |
| **C1 Public** | Market prices, published calendar events, public news | Used under the provider's terms (DP-05) |

**Key assets to protect:** trading capital (even on demo, the controls must already be correct), credentials, integrity of
the policy and Risk Engine, integrity of the audit log, availability of protective functions (SL verification,
Emergency Stop, drawdown monitor).

## 4. Threat Model

### 4.1 Trust boundaries

| ID | Boundary | Direction |
|---|---|---|
| TB1 | Internet ↔ host | Outbound only; no inbound ports |
| TB2 | `aurum-core` ↔ AI provider | Curated prompts out; **untrusted** output in |
| TB3 | `aurum-core` ↔ MT5 terminal ↔ broker | Orders out; account and market data in |
| TB4 | Browser (CEO) ↔ `aurum-api` ↔ database | Authenticated commands written to the `commands` table only |
| TB5 | Calendar and news sources → system | **Untrusted** content in |
| TB6 | Developer ↔ Git repository and CI | Code and documents; never secrets |
| TB7 | System → LINE and Google Sheets | One-way out; nothing is read back as a command |

### 4.2 Threat actors

Opportunistic malware and credential thieves; attackers scanning public repositories for keys; authors of
manipulative content (prompt injection via news); compromised software dependencies; well-meaning human error
(committing `.env`, pasting a key into a chat, trading manually on the system account); AI model errors (hallucinated
numbers, invalid output, non-compliance).

### 4.3 STRIDE analysis

| ID | STRIDE | Threat | Main mitigations |
|---|---|---|---|
| T-01 | Spoofing | Unauthorised person reaches the dashboard and approves trades or resumes after a HALT | Bound to 127.0.0.1; remote access only via zero-trust tunnel; argon2id password; TOTP for critical actions; rate limiting; session timeouts (§7) |
| T-02 | Spoofing | Forged requests to the Apps Script web app insert false report rows | HMAC-SHA256 signature, ±5 min timestamp, nonce replay cache (SYSTEM_ARCHITECTURE §14.2) |
| T-03 | Spoofing | MT5 terminal logged in to a different or live account | `trade_mode == DEMO` and expected-login check before every order; terminal option to disable algo trading on account change (§11.4) |
| T-04 | Tampering | Policy file edited to loosen limits | SHA-256 verification against the CEO-approved hash; code constants; stricter-only precedence; HALT on mismatch (COMPANY_POLICY §2.3, §4.8) |
| T-05 | Tampering | Audit log altered or rows deleted | Hash chain; database triggers forbid update and delete; daily external anchor in Google Sheets; verifier (§12) |
| T-06 | Tampering | Prompt injection through news changes agent recommendations | Untrusted-data blocks, no tools, ratchet principle, injection flags → NO TRADE (§6, SYSTEM_ARCHITECTURE §12.4) |
| T-07 | Tampering | Malicious or vulnerable dependency | Minimal dependencies; hash-locked lockfile; `pip-audit`; review of every new dependency (§10.2) |
| T-08 | Repudiation | Dispute over who approved a trade or changed a mode | Authenticated actions; immutable approvals; audit records with actor and time |
| T-09 | Information disclosure | Secret leaked through Git, logs, prompts, notifications or screenshots | §5 rules; `.gitignore`; secret scanning before commit and in CI; log redaction; outbound secret firewall; message templates without secrets |
| T-10 | Information disclosure | Account identifiers or personal data sent to the AI provider | Allowlist-based data packets; secret firewall; AP-02 (§6) |
| T-11 | Information disclosure | Strategy, prompts or policy exposed through a **public repository** | Private repository required from Phase 2 (§10.4) |
| T-12 | Information disclosure | Backup stolen | BitLocker locally; AES-256-GCM encryption for off-site copies; no plaintext secrets in the database (§14) |
| T-13 | Denial of service | AI budget drained by a bug, loop or stolen key | Budget reservation, session caps, provider spend limit, circuit breaker, key rotation |
| T-14 | Denial of service | MT5, database, AI or network outage during trading | Fail-safe matrix F-01 … F-18 → NO TRADE; positions protected by server-side SL |
| T-15 | Elevation of privilege | AI output reaches execution without the Risk Engine | Architecture fitness tests; an ENTRY order intent cannot exist without an APPROVE risk evaluation (database trigger); agents have no tools (§11.1) |
| T-16 | Elevation of privilege | Malware running as the host user | Dedicated non-admin user; Defender; updates; BitLocker; single-purpose host; MT5 "Algo Trading" button as an independent manual stop (§9) |
| T-17 | Elevation of privilege | Live trading enabled by mistake or by an attacker | `LIVE` rejected by configuration and database constraints; no live code path in Phases 1–9; future five-key arming (§11.5) |

### 4.4 OWASP Top 10 for LLM Applications (2025) mapping

| Risk | AURUM controls |
|---|---|
| LLM01 Prompt Injection | Untrusted content in labelled data blocks; no tools; enum and bounded outputs; ratchet principle; injection flags → NO TRADE; injection test corpus (AC-P3-05) |
| LLM02 Sensitive Information Disclosure | Allowlist packets; secrets, logins and personal data never included; outbound secret firewall (SM-05) |
| LLM03 Supply Chain | Official provider SDK only, pinned and hash-locked; model IDs from the provider; no third-party plugins or model hubs |
| LLM04 Data and Model Poisoning | No fine-tuning; CEO-approved news sources; no agent-written memory fed back into prompts in the MVP; any future feedback loop needs review |
| LLM05 Improper Output Handling | Output is never executed, never used in SQL, shell commands or file paths, and always HTML-escaped (Jinja2 autoescape); three-layer validation |
| LLM06 Excessive Agency | Advisory only; no tools; no write access; deterministic orchestrator; Risk Engine veto; human approval |
| LLM07 System Prompt Leakage | System prompts contain no secrets or identifiers, so leakage causes no direct harm |
| LLM08 Vector and Embedding Weaknesses | Not applicable in the MVP (no vector store). Introducing one requires a security review |
| LLM09 Misinformation | Semantic validation (numbers must exist in the snapshot); AI cannot originate trades; statements reference their data snapshot (AP-11) |
| LLM10 Unbounded Consumption | Daily and monthly budgets, per-call reservation, `max_tokens`, timeouts, session caps, provider spend limit |

## 5. Secrets Management

### 5.1 Rules

| ID | Rule |
|---|---|
| SM-01 | Secrets are stored **only** in environment variables, loaded from a `.env` file on the host or from the Windows user environment. Never in source code, `config/*.toml`, the database, logs, prompts, LINE messages, Google Sheets, screenshots, tickets or chat |
| SM-02 | `.env` is excluded by `.gitignore`. Only `.env.example` with **empty placeholders** is committed |
| SM-03 | On the host, `.env` sits on a BitLocker-encrypted volume with NTFS permissions limited to the `aurum` user and Administrators |
| SM-04 | Each process loads only the variables it needs (separate settings classes; `aurum-api` never loads the AI key or MT5 credentials). Settings use `pydantic.SecretStr`, so values are masked in `repr` and logs |
| SM-05 | **No API key or password is ever sent to an AI model** (CEO mandate). The LLM Gateway scans every outbound prompt for the exact values of all loaded secrets and for known secret patterns; a match blocks the call and raises a SEV1 incident |
| SM-06 | Separate credentials per environment. CI and development use fakes and never hold production secrets |
| SM-07 | Least privilege per credential: a dedicated AI-provider workspace and key with a spend limit; a LINE channel used only by AURUM; an Apps Script deployment used only for reporting |
| SM-08 | Rotation every **90 days** and immediately on any suspicion of exposure. Rotation is audit-logged (event only, never the value) |
| SM-09 | Secrets are never typed into a chat with any AI assistant, including development assistants. The CEO enters credentials directly into the host's `.env` or the MT5 terminal |
| SM-10 | Never print, echo or log the environment. Traceback tools that print local variables are disabled in production |
| SM-11 | The MT5 password is optional: the preferred setup is the terminal's saved login, leaving `MT5_PASSWORD` empty |
| SM-12 | The CEO keeps a recovery copy of all secrets in a password manager (not on the host), so the host can be rebuilt |

### 5.2 Secrets inventory

| Secret | Variable | Used by | Source | Rotation |
|---|---|---|---|---|
| AI provider API key | `ANTHROPIC_API_KEY` | `aurum.llm` only | Provider console (dedicated workspace, spend limit) | 90 days |
| MT5 password (optional) | `MT5_PASSWORD` | `aurum.broker` | Broker | 90 days or broker policy |
| Dashboard session key | `DASHBOARD_SECRET_KEY` | `aurum.api` | Generated locally (`secrets.token_urlsafe(48)`) | 90 days (rotation ends all sessions) |
| Dashboard admin password hash | `DASHBOARD_ADMIN_PASSWORD_HASH` | `aurum.api` (first-start bootstrap) | Generated locally with argon2id | On password change |
| TOTP encryption key | `DASHBOARD_TOTP_ENCRYPTION_KEY` | `aurum.api` (Phase 7) | Generated locally | Annually, with re-encryption |
| LINE channel access token | `LINE_CHANNEL_ACCESS_TOKEN` | `aurum.notify` | LINE Developers Console | 90 days (or short-lived tokens) |
| LINE channel secret | `LINE_CHANNEL_SECRET` | `aurum.notify` (only if a webhook is ever used) | LINE Developers Console | On exposure |
| Apps Script HMAC secret | `GAS_HMAC_SECRET` | `aurum.notify` and Apps Script Script Properties | Generated locally (≥ 32 random bytes) | 90 days (both sides together) |
| Backup encryption key | `BACKUP_ENCRYPTION_KEY` | `aurum.backup` | Generated locally | Annually; old keys kept offline to read old backups |

Not in `.env`: Windows account passwords, BitLocker recovery key, GitHub credentials, provider console logins. These
live in the CEO's password manager, protected by 2FA where offered.

### 5.3 Dashboard credentials

- At first start, if the `users` table is empty, the CEO account is created from `DASHBOARD_ADMIN_USERNAME` and
  `DASHBOARD_ADMIN_PASSWORD_HASH`. Afterwards the `users` table is authoritative and the variable may be cleared.
- Only the argon2id **hash** is ever stored. The TOTP seed is stored encrypted (`users.totp_secret_encrypted`) with
  `DASHBOARD_TOTP_ENCRYPTION_KEY`.

### 5.4 Detection

- `gitleaks` as a pre-commit hook and in CI, scanning the full Git history.
- The Phase 1 verifier (`scripts/verify_phase1.py`) scans the project for common key patterns.
- GitHub secret scanning and push protection enabled for the repository where the plan offers them.
- The outbound secret firewall (SM-05) and log redaction (§12) use the same detection engine.

A suspected leak follows playbook PB-01 (§15.4).

## 6. AI Isolation and Data Minimisation

| Allowed in AI data packets | Never in AI data packets |
|---|---|
| Deterministic market features and bar summaries | Secrets of any kind |
| Calendar events and approved news (marked untrusted) | MT5 login number, server name, broker account identifiers |
| Candidate signal (direction, entry, SL, TP), strategy ID | Personal data (names, e-mail, LINE user ID) |
| Risk state as percentages and R multiples | Absolute account values that agents do not need |
| Relevant public policy excerpts | File paths, host names, environment variables, raw logs, database dumps |

Controls:

1. **Allowlist packet builders.** Each packet is a Pydantic model with `extra="forbid"`; there is no "dump the context" path.
2. **Outbound secret firewall** (SM-05) on every request.
3. **Output is untrusted.** Three-layer validation (SYSTEM_ARCHITECTURE §12.2). Output is never executed, never used to
   build SQL, shell commands or file paths, and always HTML-escaped when displayed.
4. **No tools** for MVP agents. Adding a tool to any agent requires a security review and CEO approval.
5. **Provider account hardening:** dedicated workspace, workspace spend limit, 2FA on the console, key rotation.
   The CEO records the provider's data-retention and data-use terms before Phase 3.
6. **Budget limits** in code and at the provider: $0.50 per day and $5.00 per month, event-driven calls only
   (SYSTEM_ARCHITECTURE §12.5 and §12.7).
7. **Development-time AI assistants** may see code and documents but never production secrets or real account data.
   This repository contains no secrets by design.

## 7. Access Control and Authentication

### 7.1 Roles

| Role | Permissions |
|---|---|
| CEO | View everything; approve or reject trades; Emergency Stop; resume; change mode; acknowledge spec changes |
| VIEWER (optional, Phase 7+) | Read-only dashboard |
| OPERATOR (reserved) | Not used in the MVP |
| System (`aurum-core`) | Executes only through the Risk Engine and Execution Service; processes validated commands |

### 7.2 Dashboard security requirements

| ID | Requirement |
|---|---|
| IAM-01 | Bind to `127.0.0.1` by default. Remote access only through a zero-trust tunnel with identity checks and MFA (SYSTEM_ARCHITECTURE §22 Q6); never router port forwarding |
| IAM-02 | Passwords hashed with **argon2id** at or above the OWASP Password Storage Cheat Sheet minimum (19 MiB memory, 2 iterations, parallelism 1). Minimum length 14 characters (passphrase) |
| IAM-03 | TOTP (RFC 6238) from Phase 7 for: approve, resume after HALT, mode change, spec acknowledgement. Before Phase 7: password re-entry |
| IAM-04 | **Emergency Stop never requires TOTP**: a logged-in session plus a hold-to-confirm action is enough (S10) |
| IAM-05 | Sessions: `HttpOnly`, `SameSite=Strict`, `Secure` when served over HTTPS; idle timeout 30 min; absolute timeout 12 h; new session identifier at login |
| IAM-06 | CSRF token on every state-changing request |
| IAM-07 | Login rate limit: 5 failures → 15-minute lockout and a LINE alert |
| IAM-08 | Security headers: Content-Security-Policy limited to `self` (fonts and scripts self-hosted), `frame-ancestors 'none'`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, HSTS when served over HTTPS |
| IAM-09 | No approvals through LINE or Sheets (ADR-014). `/healthz` returns no data |
| IAM-10 | All privileged actions are audit-logged with actor, time, source and outcome |

### 7.3 Process separation

`aurum-api` writes only to `commands`, `approvals`, `users.last_login_at_utc` and its own audit records. It holds no MT5
or AI credentials. `aurum-core` validates every command (type allowlist, actor, expiry, required re-authentication flag)
before acting. Both processes run as the same OS user, so this separation limits the impact of a web vulnerability
but does **not** protect against a compromised host (§9 covers the host).

### 7.4 Accounts outside the application

- Windows: dedicated standard user `aurum` runs the system; a separate administrator account for maintenance.
- MT5: a dedicated demo account used only by AURUM (TP-28).
- GitHub, AI provider console, LINE Developers, Google: individual accounts with 2FA; no shared passwords.

## 8. Network Security

| ID | Rule |
|---|---|
| NET-01 | No inbound internet connections. No port forwarding, no UPnP, no publicly exposed RDP |
| NET-02 | Outbound destinations limited to: AI provider API, `api.line.me`, Google Apps Script hosts, broker MT5 servers, NTP, approved calendar and news hosts, and software updates (PyPI, GitHub, Windows Update) during maintenance windows |
| NET-03 | TLS certificate verification is always on. `verify=False` or its equivalent is forbidden and caught by static analysis |
| NET-04 | Remote administration only through a VPN or zero-trust tunnel with MFA. RDP, if used, requires Network Level Authentication and is never reachable directly from the internet |
| NET-05 | The dashboard is reachable remotely only through the tunnel, which adds identity verification in front of the application login |

## 9. Host Hardening Checklist (Windows)

Completed with evidence before Phase 6 (production demo host) and verified in Phase 8 (AC-P8-06).

| ID | Control | Evidence |
|---|---|---|
| H-01 | Supported Windows 10/11 Pro or Windows Server, fully patched; active hours cover trading hours; restarts only outside them | Update history screenshot |
| H-02 | BitLocker on every drive holding AURUM data; recovery key stored offline, not on the host | `manage-bde -status` |
| H-03 | Dedicated standard user `aurum` runs the system; separate admin account; no e-mail or general browsing on the host | Local users list |
| H-04 | Microsoft Defender real-time and tamper protection on; scheduled scans outside trading hours | Defender status |
| H-05 | Windows Firewall on for all profiles; no inbound allow rules for AURUM | Firewall rule export |
| H-06 | RDP disabled, or only via VPN or tunnel with NLA (NET-04) | Settings screenshot |
| H-07 | Auto-logon (required for the MT5 desktop session) configured with Sysinternals Autologon (password stored as an LSA secret, not in plain text), only on a dedicated machine or VPS | Configuration note |
| H-08 | Screen lock after 5 minutes of inactivity (MT5 keeps running while locked) | Settings screenshot |
| H-09 | NTFS permissions: `C:\AURUM` limited to `aurum` and Administrators; `.env` readable only by `aurum` | `icacls` output |
| H-10 | Windows Time synchronised to a reliable NTP source; drift monitored (≤ 5 s) | `w32tm /query /status` |
| H-11 | Sleep and hibernate disabled; UPS and "restore on AC power loss" for a local PC | Power plan screenshot |
| H-12 | Only required software installed: Python (uv), Git, MT5 portable terminal, tunnel client | Installed programs list |
| H-13 | MT5 from the broker or the official MetaQuotes source. In the terminal's Expert Advisors options: disable algo trading when the account or profile changes; DLL imports off; WebRequest list empty (verify the option names on the installed build in Phase 2) | Options screenshot |
| H-14 | `C:\AURUM` is not inside a cloud-sync folder; off-site copies are encrypted before upload | Path check |
| H-15 | AutoRun disabled for removable media | Policy setting |
| H-16 | Production host runs a tagged release; no development on the host; Git access on the host is read-only | `git status`, remote configuration |
| H-17 | VPS only (if chosen): 2FA on the provider console; provider firewall denies inbound traffic; snapshots encrypted | Provider settings |
| H-18 | Windows log-on auditing (success and failure) enabled | Audit policy export |

## 10. Secure Development and Supply Chain

### 10.1 Coding rules

| ID | Rule |
|---|---|
| SD-01 | Every change goes through a branch, automated checks and review. Changes to the Risk Engine, execution, authentication, the LLM Gateway or the policy loader need an explicit security review |
| SD-02 | Parameterised SQL only; no string-built SQL |
| SD-03 | No `eval`, `exec` or `pickle` on untrusted data; `subprocess` without `shell=True`; safe parsers only |
| SD-04 | Jinja2 autoescape on; no raw HTML from AI output or external content |
| SD-05 | All external inputs (HTTP forms, commands, AI outputs, configuration, data files) are validated by Pydantic models with `extra="forbid"` |
| SD-06 | Decimal arithmetic for money and risk; no floats in the Risk Engine |
| SD-07 | Errors fail closed; exceptions are never silently swallowed in safety paths |

### 10.2 Dependencies

- Minimal dependency set; every new dependency needs a written justification (purpose, maintenance, licence, security history).
- `uv` lockfile with hashes; installation from the lockfile only. Exact package names are checked to avoid
  typosquatting (for example `MetaTrader5`, `anthropic`).
- `pip-audit` in CI and weekly. Fix deadlines: Critical 48 h, High 7 days, Medium 30 days, Low next release.

### 10.3 Automated security checks (CI)

`gitleaks` (secrets), `pip-audit` (vulnerable dependencies), `bandit` and ruff security rules (insecure code patterns),
`mypy` (types), import-linter (architecture rules: only `aurum.execution` may call order functions; `aurum.llm` and
`aurum.agents` cannot import execution or broker modules).

### 10.4 Repository visibility and security audit

The AURUM repository must be **private** before strategy specifications, prompts or application code are committed
(from Phase 2). **Status on 2026-12-20: the hosting repository is public.** The CEO has stated that it will be made
private before Phase 2 (CEO Directive V2.0, item 7).

**Repository security audit, 2026-12-20.** The full report is in Thai:
[REPOSITORY_SECURITY_AUDIT_2026-12-20.md](reports/REPOSITORY_SECURITY_AUDIT_2026-12-20.md). Personal data is described
there only in general terms.

| Item | Scope or result |
|---|---|
| Scope | Every branch and pull-request ref and the full history: 68 commits and 468 file versions (332 text versions scanned, 81 images checked for metadata, 3 videos sampled visually), plus commit metadata and pull-request titles and descriptions |
| Method | Pattern scan for secrets and personal data; detect-secrets 1.5.0 over every text version; image metadata (EXIF) scan |
| Credentials | **None found**: no API keys, tokens, private keys, passwords, webhook URLs or MT5 account data. Every hit was a false positive (package integrity hashes, test fixtures, placeholders) |
| Personal data | Found, all outside AURUM: (1) the account owner's personal e-mail address in the metadata of 6 commits; (2) a Google account e-mail address visible in a screen-recorded tutorial video on another branch; (3) a third party's name, job title and workplace-injury details in a pre-existing HTML file, and a person's name in a demo video, both on the default branch |
| Image metadata | No EXIF or GPS data in any of the 81 images |
| Repository settings | Public; secret scanning and push protection on; validity checks, non-provider patterns and Dependabot security updates off; GitHub Pages enabled |

**Required actions (CEO, before Phase 2):**

1. Make the repository private, or create a new private repository that contains only `AURUM_AI_CAPITAL/` without
   the unrelated history (recommended).
2. Turn on GitHub e-mail privacy ("Keep my email addresses private" and "Block command line pushes that expose my
   email"). Treat the exposed address as public: expect phishing and keep two-factor authentication on GitHub and
   Google.
3. Remove files with third-party personal data from every public location and decide on their retention under the
   PDPA (§16). Removing them from the history needs a history rewrite, which is disruptive and a separate decision.
4. Turn off GitHub Pages unless it is needed, and check the Security tab for secret-scanning alerts (the audit could
   not read them through the API).
5. Turn on Dependabot alerts and security updates; optionally turn on validity checks and non-provider patterns.

**Credential rotation.** No credential was exposed, so no rotation is required. As a precaution, rotate any credential
that was ever shared outside a secrets store, for example in a chat, a screenshot or a video. Rotation is done by the
CEO directly in each provider's console; credentials are never given to an AI agent (§5.1).

## 11. Trading Safety Controls (security view)

### 11.1 Risk Engine integrity

- Pure deterministic function: no AI calls, no network calls, Decimal arithmetic, code-level hard limits.
- Policy file SHA-256 verified at start-up and on every evaluation; a mismatch causes HALT and a SEV1 incident.
- Only `aurum.execution` can send orders, and only for an order intent linked to an **approved** risk evaluation
  (foreign key plus the database trigger `trg_order_intents_entry_requires_approve`) and, in `DEMO_MANUAL`, an
  approved CEO approval. The approved order terms are immutable in the database.
- 100% branch coverage, property tests and mutation testing (TEST_PLAN §7).

### 11.2 Order integrity

Write-ahead order intents, idempotency comment and magic number, database triggers that enforce the daily entry cap, the
open-position limit and the no-hedging rule of the active experiment (Conservative defaults without one), return-code
classes, reconciliation after any unknown outcome and server-side SL verification (SYSTEM_ARCHITECTURE §8).

### 11.3 Emergency Stop

Three independent software signals (file, database flag, dashboard command) checked every second and before every order,
plus the MT5 "Algo Trading" button as an independent manual stop. Target effect ≤ 2 s. Resume by the CEO only, with
a reason and (from Phase 7) TOTP.

### 11.4 Demo lock (Phases 1–9)

- `account_info().trade_mode` must be DEMO and the login must equal `MT5_EXPECTED_LOGIN` before **every** order.
- `LIVE` is rejected by settings validation, the policy file (`live_trading_enabled = false`) and a database CHECK
  constraint on `system_state.operating_mode`.
- `AURUM_LIVE_TRADING_ARMED=true` makes the application **refuse to start** in Phases 1–9, because no live code path exists.
- No live execution code is written in Phases 1–9.
- Every risk profile above Conservative and every risk experiment is limited to BACKTEST, SIMULATION and DEMO
  (TP-14, RMP-03). `AURUM_RISK_PROFILE_CEILING` defaults to `CONSERVATIVE`; raising it is a CEO action on the host.
  Passing an evaluation never enables live trading or adds risk to a real-money account.

### 11.5 Live-trading multi-key arming (future; not available in Phases 1–9)

If the CEO ever authorises live trading after Phase 9, it can work only while **all five keys** are present at the
same time. If any key is missing or revoked, the system stays in, or returns to, HALT. No single person, process or
AI agent holds all five keys.

| Key | Requirement | Holder |
|---|---|---|
| K1 Code release | A separately reviewed release containing a live execution path, with all tests passing and an independent review | CTO and reviewer |
| K2 Policy | A CEO-approved policy version with `live_trading_enabled = true`, live-specific risk limits and a new SHA-256 | CEO |
| K3 Environment | `AURUM_LIVE_TRADING_ARMED=true` set by the CEO directly on the host, never by software | CEO |
| K4 Interactive confirmation | CEO confirmation with TOTP in the dashboard, repeated after every restart and at least daily | CEO |
| K5 Broker allowlist | Terminal login and server match the live account listed in the approved policy; `trade_mode` is checked before every order | CEO and system |

Preconditions: a Phase 9 "Go" decision, legal and tax advice, verification of the live account specification, a
fresh security review and reduced initial risk. Every arming or disarming event raises a LINE alert and an audit record.
AI agents can never read or set K3 or K4.

## 12. Logging, Monitoring and Audit

| ID | Rule |
|---|---|
| LG-01 | Structured JSON-lines logs with rotation; application logs kept 90 days; the audit log is kept at least 5 years (DP-03) |
| LG-02 | Never logged: secrets, passwords, TOTP codes, session cookies, `Authorization` headers, bodies of authentication requests |
| LG-03 | MT5 login numbers are masked in logs and messages (for example `****123`) |
| LG-04 | A redaction filter in the logging configuration removes known secret values and patterns before any write |
| LG-05 | The audit log is append-only and hash-chained; the verifier runs at start-up and daily; the head hash is anchored daily in Google Sheets as an external witness |
| LG-06 | Security events logged: logins and failures, lockouts, TOTP failures, commands, Emergency Stop and resume, mode changes, policy hash checks, configuration hash, secret-firewall blocks, budget exhaustion, reconciliation differences |
| LG-07 | P1 and P2 events are sent to LINE immediately (SYSTEM_ARCHITECTURE §14.1) |
| LG-08 | All timestamps in UTC from an NTP-synchronised clock |

## 13. Third-Party Services

| Service | Purpose | Data sent | Never sent | Credential |
|---|---|---|---|---|
| AI provider (Anthropic) | Agent inference | Curated data packets (§6) | Secrets, logins, personal data | `ANTHROPIC_API_KEY` |
| LINE Messaging API | Notifications to the CEO | Short Thai event messages: event type, direction, lot, prices, P&L, reason codes | Secrets, login number, server name | `LINE_CHANNEL_ACCESS_TOKEN` |
| Google Apps Script and Sheets | Reports and audit anchors | Daily summaries, trades, costs, audit head hash | Secrets, login number | `GAS_HMAC_SECRET` |
| Broker (MT5 demo) | Execution and data | Orders | — | Saved in the terminal |
| Calendar and news sources | Input data | Nothing (download only) | — | Per source |
| GitHub | Source code and documents | Code, documents, policy file | Secrets, databases, logs, backups | Developer account with 2FA |

Each service is used under its terms of service and usage policies. The Google Sheet is shared only with the CEO.

## 14. Backup Security

- Local backups sit on the BitLocker volume with restricted NTFS permissions.
- Off-site copies are encrypted with **AES-256-GCM** (authenticated encryption) before leaving the host, using
  `BACKUP_ENCRYPTION_KEY`. The key is also stored offline; losing it makes off-site backups unreadable.
- Database backups contain C3 data (balances, trades, audit log, the dashboard password hash and the encrypted TOTP seed)
  but **no plaintext secrets**, because secrets never enter the database.
- `.env` is not part of database backups; its recovery copy lives in the CEO's password manager (SM-12).
- Every backup is checked with SHA-256 and `PRAGMA integrity_check`. A restore always starts in SAFE state (HALT on),
  followed by reconciliation with MT5 (SYSTEM_ARCHITECTURE §17).

## 15. Incident Response

### 15.1 Severity levels

| Severity | Definition | Examples | Automatic response | Human response target |
|---|---|---|---|---|
| SEV1 | Safety or security breach, or possible financial harm | Order without SL, duplicate order, unknown position, secret leak, policy hash mismatch, audit chain break, unauthorised access | HALT (and flatten where HALT_AND_FLATTEN applies), LINE P1 | CEO acknowledges as soon as possible; root-cause analysis before resume |
| SEV2 | Protection or availability degraded | MT5 or AI outage, stale data, DD warning, backup failure, repeated login failures | NO TRADE, LINE P2 | Investigation within 1 trading day |
| SEV3 | Non-critical failure | Report or notification delivery failure | Retry, dashboard warning | Within 1 week |
| SEV4 | Cosmetic or documentation issue | Typo in a report | — | Next release |

Three or more SEV2 incidents within 7 days escalate to SEV1 (COMPANY_POLICY §13).

### 15.2 Lifecycle

Based on the NIST SP 800-61 incident-handling model:

1. **Detect**: automatic monitors, reconciliation, verifiers, alerts or human report.
2. **Triage**: assign severity; open an incident (`system_events.incident_id`).
3. **Contain**: automatic HALT or NO TRADE; manual steps from the playbook.
4. **Eradicate**: remove the cause (rotate credentials, fix code, restore files).
5. **Recover**: restart in SAFE state, reconcile, CEO resume.
6. **Learn**: blameless post-incident review within 5 trading days for SEV1 and SEV2; corrective actions tracked;
   a regression test for every SEV1 cause.

### 15.3 Evidence preservation

Before changing anything after a SEV1: copy the database and logs read-only, record their SHA-256 hashes, and take
screenshots of the MT5 terminal (positions, orders, journal).

### 15.4 Playbooks

| ID | Scenario | Key steps |
|---|---|---|
| PB-01 | Secret leaked (committed, pasted, logged) | 1. Revoke or rotate the secret at the provider **first**. 2. Check the provider's usage logs for misuse. 3. Purge it from logs, Sheets and backups; if committed, rewrite history only with CEO approval, but treat the secret as compromised regardless. 4. Find out why detection failed. 5. SEV1 report |
| PB-02 | Duplicate order or order without SL | 1. Automatic HALT. 2. Check positions directly in MT5; protect or close unprotected and excess positions (manually in the terminal if needed, with Algo Trading off). 3. Reconcile database and MT5. 4. Root cause from `order_attempts` and the audit log. 5. Fix and add a regression test before resuming |
| PB-03 | Unknown position or order (TP-28) | 1. HALT. 2. Identify the source (manual trade, other software, compromise). 3. If unexplained, treat it as account compromise: change the MT5 password and check login history. 4. CEO decides how to close. 5. Reconcile |
| PB-04 | Drawdown breach | 1. Automatic HALT_AND_FLATTEN. 2. Confirm the account is flat. 3. Run the post-breach procedure (COMPANY_POLICY §4.5). 4. CEO resume only |
| PB-05 | Policy hash mismatch | 1. HALT. 2. Compare the file with Git and the approved hash. 3. Check the host for unauthorised access. 4. Restore the approved file from Git. 5. CEO resume |
| PB-06 | Suspected host compromise | 1. Emergency Stop and Algo Trading off (positions keep server-side SL). 2. From a clean device, rotate every credential (§5.2) and the MT5 password. 3. Rebuild the host from clean media. 4. Restore a verified backup. 5. Reconcile; CEO resume |
| PB-07 | AI cost spike or key misuse | 1. Budget limits stop calls automatically. 2. If the usage did not come from AURUM, rotate the key. 3. Look for loops in `agent_runs`. 4. Fix before re-enabling |
| PB-08 | Audit chain verification failure | 1. HALT. 2. Preserve evidence. 3. Find the first broken row; compare with backups and Sheets anchors. 4. Decide whether it was tampering or a defect. 5. CEO decision |
| PB-09 | Unauthorised dashboard access suspected | 1. Rotate `DASHBOARD_SECRET_KEY` (ends all sessions). 2. Change the password; re-enrol TOTP. 3. Review audit records for actions in the suspicious session. 4. Review tunnel access logs |

### 15.5 Communication

SEV1 and SEV2 go to the CEO via LINE immediately (no secrets in messages). Each incident has a record with timeline,
impact, root cause and corrective actions. External notification is not expected while the company trades its own demo
account; if personal data of anyone other than the CEO is ever processed, Thailand's PDPA breach-notification rules
must be checked with legal counsel.

## 16. Compliance and Legal Notes (not legal advice)

- AURUM trades only the company's own account. Offering signals, advice or account management to third parties may need
  a licence (for example from the Securities and Exchange Commission, Thailand) and is out of scope.
- Before any live trading: confirm the legal and tax position of trading XAUUSD with the chosen broker from Thailand,
  and record-keeping duties, with qualified advisers.
- Personal data in AURUM is minimal (the CEO's own contact identifiers) and handled under the PDPA principles of
  purpose limitation and data minimisation. Third-party personal data found elsewhere in the hosting repository
  (§10.4) must not stay in a public location.
- Use of the broker, MetaQuotes software, the AI provider, LINE, Google and data sources must follow their terms and
  usage policies. The design (advisory AI, deterministic gates, human approval, internal use only) is intended to be
  consistent with them; re-check whenever the scope changes.
- Retain records for at least 5 years (DP-03); confirm the period with an accountant.

## 17. Security Testing

Security tests are part of TEST_PLAN §11: secret scanning, dependency audit, static analysis, authentication and session
tests, CSRF tests, prompt-injection corpus, secret-firewall tests, fault injection, restore drills and tabletop exercises.

## 18. Exceptions and Review

- Exceptions need written CEO approval with an expiry date and compensating controls, recorded in the audit log.
- This policy is reviewed at every phase gate and at least every 6 months, and after every SEV1 incident.
