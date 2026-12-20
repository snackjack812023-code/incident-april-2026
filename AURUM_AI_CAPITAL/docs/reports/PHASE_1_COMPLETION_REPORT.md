# รายงานผลการดำเนินงานระยะที่ 1: Project Foundation & Architecture

| Field | Value |
|---|---|
| Document ID | AURUM-RPT-P1 |
| Version | 1.0.0 |
| Status | ถูกแทนที่บางส่วนโดย AURUM-RPT-V2 (CEO Directive V2.0) |
| จัดทำโดย | CTO / Senior Python Developer / Quantitative Research Engineer / AI Agent Architect |
| เสนอ | Founder & CEO |
| วันที่ | 2026-12-20 |

> **หมายเหตุ V2.0:** รายงานนี้บันทึกผลของระยะที่ 1 ตาม Trading Policy v1.0.0 และเก็บไว้เป็นหลักฐาน ตัวเลขและข้อเสนอในรายงานนี้
> (เช่น 1 เทรดต่อวัน ความเสี่ยงสูงสุด 1% งบ AI $20 ต่อเดือน และประมาณการเรื่องเป้าหมาย $6,000) **ถูกแทนที่ด้วย**
> [REVISED_PROJECT_BLUEPRINT_V2.md](REVISED_PROJECT_BLUEPRINT_V2.md) (AURUM-RPT-V2) การตัดสินใจในหัวข้อ 6.1 และทะเบียนความเสี่ยง
> ในหัวข้อ 7 ให้ใช้ฉบับในแผนแม่บท V2.0 แทน (หัวข้อ 11 และ 8 ตามลำดับ) ผลการตรวจสอบในหัวข้อ 5 เป็นผลของตัวตรวจสอบรุ่น V1
> ตัวตรวจสอบปัจจุบันตรวจ 13 รายการตามแผนแม่บท V2.0

---

## 1. บทสรุปผู้บริหาร

ระยะที่ 1 ดำเนินการครบทั้ง 12 รายการที่ได้รับมอบหมาย ผลงานประกอบด้วยเอกสารกำกับดูแลและการออกแบบระบบ ไฟล์ Trading Policy
ที่เครื่องอ่านได้ และสคริปต์ตรวจสอบอัตโนมัติ **ยังไม่มีโค้ดสำหรับเทรด ยังไม่เชื่อมต่อ MetaTrader 5 และยังไม่ได้เชื่อมบัญชีเทรดใด ๆ**
ตามคำสั่ง

ผลการตรวจสอบอัตโนมัติ (`scripts/verify_phase1.py`): **ผ่าน 12/12 รายการ** รวมถึงการทดสอบกลไกป้องกันในฐานข้อมูล 15 กรณี
(TC-DB-001 … TC-DB-015)

ประเด็นสำคัญที่ CEO ควรทราบก่อนอนุมัติ:

1. **ปัญหา lot ขั้นต่ำที่ทุน $300 (สำคัญที่สุด):** ที่ 0.01 lot และความเสี่ยง 0.5% ($1.50) วาง Stop Loss ได้ห่างจากราคาเข้าเพียงราว
   $1.28 ของราคาทองคำ (≈ $2.63 ที่ความเสี่ยง 1%) ซึ่งแคบกว่าความผันผวนปกติของทองคำ บนบัญชีมาตรฐานระบบจึงน่าจะตอบ
   NO TRADE เกือบทุกครั้ง นี่คือพฤติกรรมที่ถูกต้องตามนโยบาย ไม่ใช่ข้อบกพร่อง ทางแก้ที่เป็นไปได้คือเลือกประเภทบัญชีที่หน่วยการเทรด
   เล็กลง (เช่น cent account หรือ broker ที่เปิดให้เทรด 0.001 lot) หรือเพิ่มทุน ซึ่งเป็นการตัดสินใจของ CEO หลังได้ Feasibility Report
   ใน Phase 2 ส่วนการเพิ่มความเสี่ยงเกินนโยบาย **ไม่ใช่ทางเลือก**
2. **เพดาน Drawdown 5% มีโอกาสถูกชนสูง:** ผลจำลอง Monte Carlo พบว่าแม้กลยุทธ์ที่ทำกำไรได้ก็มีโอกาสชนเพดาน 5% ราว 40–58%
   ภายใน 150 เทรด และ 90–98% ภายใน 600 เทรด จึงต้องมีขั้นตอนทบทวนและกลับมาเทรดใหม่หลังชนเพดาน (ร่างไว้ใน COMPANY_POLICY §4.5)
3. **ค่า AI อาจสูงกว่ากำไรที่คาดหวัง:** หากใช้ model ค่าเริ่มต้นกับทุก agent ค่า AI จะอยู่ราว $12.8–$14.8 ต่อเดือน ขณะที่กำไรขั้นต้น
   ที่คาดหวังที่ทุน $300 อยู่ราว $3.75–$9.38 ต่อเดือน การเลือก model ต่อ agent และงบประมาณเป็นการตัดสินใจของ CEO
4. **เป้าหมาย $6,000 เป็นเป้าหมายระยะยาวหลายปี:** ที่ความเสี่ยง 0.5% และ expectancy +0.3R หลังหักต้นทุน ต้องใช้ราว 2,000 เทรด
   (≈ 13 ปี ที่ 150 เทรดต่อปี) และ **ไม่ใช่ผลตอบแทนที่รับประกัน**
5. **GitHub repository ที่ใช้อยู่เป็นแบบ public:** เอกสารระยะที่ 1 ไม่มีความลับหรือข้อมูลส่วนบุคคล แต่ก่อนเริ่ม Phase 2 ซึ่งจะมี
   กลยุทธ์ prompt และโค้ด ควรเปลี่ยนเป็น private หรือแยกเป็น repository ใหม่แบบ private

**ข้อเสนอของ CTO:** อนุมัติระยะที่ 1 แบบมีเงื่อนไข (APPROVED WITH CONDITIONS) โดยมีเงื่อนไขให้ตัดสินใจเรื่อง D-01, D-04, D-05,
D-06 และ D-07 ในหัวข้อ 6.1 ก่อนเริ่ม Phase 2

## 2. ผลการตรวจสอบสภาพแวดล้อมและเครื่องมือ

ตรวจสอบเมื่อ 2026-12-20 บนเครื่องพัฒนา (cloud container ที่ใช้ทำงานนี้) ซึ่งไม่ใช่เครื่องที่จะใช้เทรดจริง

| รายการ | ผลการตรวจสอบ | ผลกระทบ |
|---|---|---|
| ระบบปฏิบัติการ | Ubuntu 24.04.5 LTS (Linux 6.18), 4 CPU, RAM 15 GiB, พื้นที่ว่างราว 60 GB | เพียงพอสำหรับพัฒนาและทดสอบ |
| Python | 3.13.18 (64-bit), pip 24.0, uv 0.11.32, poetry 2.4.3 | ตรงกับแผน (ใช้ uv และ lockfile) |
| Git / GitHub CLI | git 2.43.0, gh 2.89.0 | พร้อมใช้งาน |
| Node.js | v22.23.5, npm 10.9.9 | ใช้กับเครื่องมือทดสอบ dashboard ในภายหลัง |
| Docker | 29.9.3 (daemon ไม่ทำงาน) | ไม่จำเป็นต่อแผน |
| SQLite (ไลบรารีของ Python) | 3.53.1 รองรับ JSON, WAL และ STRICT tables | ใช้งานได้ตามแบบ (ไม่มี sqlite3 CLI แต่ไม่จำเป็น) |
| แพ็กเกจที่ติดตั้งอยู่แล้ว | pydantic 2.13.5, pytest 9.1.1, numpy 2.5.3, pandas 3.0.5, mypy 2.3.1, python-dotenv 1.2.3, requests 2.34.2, uvicorn 0.54.0 | จะตรึงเวอร์ชันใน lockfile ใน Phase 2 |
| เวอร์ชันล่าสุดบน PyPI | fastapi 0.168.3, anthropic 2.23.0, pydantic 2.14.4, uvicorn 0.58.0, apscheduler 3.11.3, hypothesis 6.177.1, httpx 0.29.0, line-bot-sdk 3.28.0, tzdata 2026.6, pip-audit 2.10.1 | ใช้เป็นฐานของ technology stack |
| MetaTrader5 (PyPI) | 5.0.6231 มีเฉพาะ wheel สำหรับ **Windows** (cp36–cp314, win_amd64) | **รันบน Linux ไม่ได้** ต้องใช้เครื่อง Windows ตั้งแต่ Phase 2 ส่วน CI ใช้ FakeBrokerGateway |
| ไม่พบในเครื่อง | sqlite3 CLI, pipx, PowerShell, Wine | ไม่กระทบระยะที่ 1 |
| เครือข่าย | เข้าถึงได้เฉพาะปลายทางที่อนุญาต (เช่น PyPI, GitHub) | ไม่มีการเชื่อมต่อ broker ใด ๆ |

**ข้อสรุป:** เครื่องพัฒนา (Linux) ต่างจากเครื่องที่จะใช้งานจริง (Windows + MT5) จึงต้องตัดสินใจเรื่องเครื่อง Windows (D-05) ก่อน Phase 2

## 3. สิ่งที่ส่งมอบ

| # | งานที่ได้รับมอบหมาย | ผลงาน | สถานะ |
|---|---|---|---|
| 1 | ตรวจสอบ Environment และเครื่องมือ | หัวข้อที่ 2 ของรายงานนี้ | ✅ เสร็จ |
| 2 | สร้างโฟลเดอร์ AURUM_AI_CAPITAL | `AURUM_AI_CAPITAL/` พร้อมโฟลเดอร์ config, docs, scripts | ✅ เสร็จ |
| 3 | Project Charter | [PROJECT_CHARTER.md](../PROJECT_CHARTER.md) | ✅ เสร็จ |
| 4 | COMPANY_POLICY.md | [COMPANY_POLICY.md](../COMPANY_POLICY.md) | ✅ เสร็จ |
| 5 | SYSTEM_ARCHITECTURE.md | [SYSTEM_ARCHITECTURE.md](../SYSTEM_ARCHITECTURE.md) | ✅ เสร็จ |
| 6 | AGENT_ROLES.md | [AGENT_ROLES.md](../AGENT_ROLES.md) | ✅ เสร็จ |
| 7 | DATABASE_SCHEMA.md | [DATABASE_SCHEMA.md](../DATABASE_SCHEMA.md) | ✅ เสร็จ |
| 8 | DEVELOPMENT_ROADMAP.md | [DEVELOPMENT_ROADMAP.md](../DEVELOPMENT_ROADMAP.md) | ✅ เสร็จ |
| 9 | SECURITY_POLICY.md | [SECURITY_POLICY.md](../SECURITY_POLICY.md) | ✅ เสร็จ |
| 10 | TEST_PLAN.md | [TEST_PLAN.md](../TEST_PLAN.md) | ✅ เสร็จ |
| 11 | README.md และ .env.example | [README.md](../../README.md), [.env.example](../../.env.example) | ✅ เสร็จ |
| 12 | สรุปผล สิ่งที่ยังขาด ความเสี่ยง และ Acceptance Criteria | รายงานฉบับนี้ | ✅ เสร็จ |

ส่งมอบเพิ่มเติม:

- [config/trading_policy.toml](../../config/trading_policy.toml): Trading Policy ฉบับเครื่องอ่านได้ (สถานะ DRAFT รอ CEO อนุมัติ)
  Risk Engine จะตรวจค่า SHA-256 ของไฟล์นี้ทุกครั้ง หากไม่ตรงกับค่าที่ CEO อนุมัติ ระบบจะหยุด (HALT)
- [.gitignore](../../.gitignore): ป้องกันการ commit ความลับ ฐานข้อมูล log และ backup
- [scripts/verify_phase1.py](../../scripts/verify_phase1.py): สคริปต์ตรวจสอบระยะที่ 1 ใช้เฉพาะ standard library และไม่เชื่อมต่อสิ่งใด

## 4. สาระสำคัญของการออกแบบ

### 4.1 Trading Policy

- **TP-01 … TP-14** ตามที่ CEO กำหนด: เทรดได้ไม่เกิน 1 ครั้งต่อวัน ความเสี่ยงเริ่มต้น 0.5% เพดาน 1% ต้องมี Stop Loss ทุกคำสั่ง
  ห้าม martingale, revenge trading และ averaging down ห้ามขยาย Stop Loss Drawdown สูงสุด 5% จาก equity high-water mark
  ข้อมูลไม่ครบหรือความเสี่ยงสูงเกินให้ NO TRADE ต้องตรวจสเปกจาก broker จริง AI ห้ามแก้นโยบายหรือข้าม Risk Engine
  Risk Engine เป็น deterministic code ที่มีสิทธิ์ veto และใช้ DEMO เท่านั้นเป็นค่าเริ่มต้น
- **TP-15 … TP-29** เป็นข้อเสนอของ CTO เพื่อให้กฎข้างต้นบังคับใช้ได้จริง เช่น เปิด position ได้ครั้งละ 1 รายการ เส้นแบ่งวันเทรด
  17:00 ตามเวลา New York งดเปิดเทรดช่วงข่าวสำคัญ ±30 นาที พักเทรด 1 วันหลังแพ้ติดกัน 3 ครั้ง ปิด position ก่อนตลาดปิดสุดสัปดาห์
  และความเสี่ยงเกิน 0.5% ต้องได้รับอนุมัติจาก CEO เป็นรายเทรดและห้ามใช้หลังเทรดที่ขาดทุน **ทั้งหมดนี้รอ CEO อนุมัติหรือแก้ไข**
- รหัสเหตุผล NO TRADE 20 รหัส (NT-01 … NT-20) ทำให้ตรวจสอบย้อนหลังได้เสมอว่าทำไมระบบไม่เทรด

### 4.2 หลักการกำกับดูแล

- **Risk Engine เป็นผู้ตัดสินสุดท้าย:** เป็น pure function ที่ไม่เรียก AI หรือ network ใช้เลขทศนิยมแบบ Decimal ปัดขนาด lot ลงเสมอ
  และมีค่าคงที่ในโค้ด (1%, 1 เทรดต่อวัน, DD 5%, SL บังคับ, DEMO เท่านั้น) ที่ไฟล์ config ทำให้หลวมขึ้นไม่ได้
- **Ratchet principle:** AI และการตั้งค่าใด ๆ ทำได้เพียงทำให้ "เข้มงวดขึ้น" ไม่มีทางผ่อนคลายกฎ
- **AI เป็นที่ปรึกษาเท่านั้น:** การเทรดต้องเริ่มจากกลยุทธ์แบบ deterministic ที่ CEO อนุมัติ AI ทำหน้าที่กรองและคัดค้าน
  ไม่มีเครื่องมือ (tools) และไม่เห็นความลับใด ๆ
- **ล้มเหลวแล้วหยุดอย่างปลอดภัย (fail closed):** ความผิดปกติทั้ง 18 กรณี (F-01 … F-18) จบที่ NO TRADE หรือ HALT
- **Emergency Stop:** มี 3 ช่องทางในซอฟต์แวร์ บวกปุ่ม Algo Trading ใน MT5 มีผลภายใน 2 วินาที และกลับมาเทรดได้โดย CEO เท่านั้น

### 4.3 สถาปัตยกรรม

- แยกเป็น 2 process: `aurum-core` (ไม่มีพอร์ตรับการเชื่อมต่อจากภายนอก ถือสิทธิ์เข้าถึง MT5 และ AI) และ `aurum-api`
  (dashboard ที่ 127.0.0.1) ทั้งสองสื่อสารกันผ่านฐานข้อมูลเท่านั้น
- ป้องกันคำสั่งซ้ำ: บันทึก order intent ก่อนส่ง (write-ahead) ติด magic number และ comment ใช้ unique index ในฐานข้อมูล
  และกระทบยอดกับ MT5 (reconcile) เมื่อผลไม่ชัดเจน โดยไม่ส่งคำสั่งซ้ำแบบเสี่ยง
- ฐานข้อมูล SQLite: 44 ตาราง (STRICT ทั้งหมด) และ 26 triggers มี audit log แบบ hash chain ที่แก้ไขหรือลบไม่ได้ และส่ง hash
  ประจำวันไปเก็บที่ Google Sheets เป็นพยานภายนอก
- AI layer: LLM Gateway เป็นจุดเดียวที่เรียก AI ใช้ structured output และตรวจสอบ 3 ชั้น มี secret firewall กันการส่ง API key
  หรือรหัสผ่านให้ AI จำกัดงบ AI ไม่เกิน $1 ต่อวันและ $20 ต่อเดือน พร้อม spend limit ฝั่งผู้ให้บริการ
- แจ้งเตือนผ่าน LINE Messaging API (ภาษาไทย ส่งทางเดียว) และรายงานไปยัง Google Sheets ผ่าน Apps Script ที่ลงลายเซ็น HMAC
- CEO Dashboard โทน Midnight Navy, Gold และ White รองรับ PC, tablet และ mobile ตามมาตรฐานการเข้าถึง WCAG 2.2 AA

## 5. ผลการตรวจสอบ (Verification)

คำสั่ง: `python scripts/verify_phase1.py`

```text
AURUM AI CAPITAL - Phase 1 verification
Root: /home/user/incident-april-2026/AURUM_AI_CAPITAL
Python 3.13.18, SQLite 3.53.1
This script connects to nothing (no network, no MetaTrader 5, no AI provider).

[PASS] V-01 Required files exist and are not empty (AC-P1-01) - 14 files checked
[PASS] V-02 Document control headers (ID, version, status) (AC-P1-01) - 9 documents checked
[PASS] V-03 Required sections and identifiers in each document (AC-P1-01) - 422 required items checked
[PASS] V-04 TP-01..TP-29 traceability: policy, config file, test matrix (AC-P1-03) - 29 rules traced (14 CEO-mandated, 15 proposed)
[PASS] V-05 Trading policy values match the CEO mandate (AC-P1-02) - policy AURUM-TP v1.0.0, status DRAFT_PENDING_CEO_APPROVAL
[PASS] V-06 .env.example: placeholders only, safe defaults (TC-ENV-001) (AC-P1-04) - 47 variables, 9 secret-named (all empty)
[PASS] V-07 .gitignore excludes secrets and runtime data (AC-P1-04) - 16 required patterns checked
[PASS] V-08 No secrets or e-mail addresses in project files (AC-P1-04) - 14 text files scanned
[PASS] V-09 Relative Markdown links resolve (AC-P1-01) - 46 relative links checked
[PASS] V-10 No MetaTrader5 import and no order functions in code (AC-P1-06) - 0 other Python files, 0 MQL files
[PASS] V-11 Schema DDL compiles (STRICT tables, integrity, foreign keys) (AC-P1-05) - SQLite 3.53.1: 44 tables, 26 triggers, 12 explicit indexes, 4 views
[PASS] V-12 Database integrity tests TC-DB-001..TC-DB-015 (AC-P1-05) - 16/16 database tests passed
         PASS  TC-DB-001  second ENTRY intent on the same trading day rejected; an unsent cancelled intent frees the slot
         PASS  TC-DB-002  an intent that reached SENDING cannot be cancelled and keeps the day's slot
         PASS  TC-DB-003  an ENTRY intent without a stop loss is rejected
         PASS  TC-DB-004  a second open position on the account is rejected
         PASS  TC-DB-005  SL widening or removal on positions rejected; tightening accepted (BUY and SELL)
         PASS  TC-DB-006  SL modification records: widening, removal and a stale old_sl are rejected
         PASS  TC-DB-007  risk above 1%, planned > allowed, or an approved entry without lot or risk is rejected
         PASS  TC-DB-008  an ENTRY intent requires an APPROVE risk evaluation of type ENTRY
         PASS  TC-DB-009  approved order terms (volume, SL, evaluation) are immutable; state may change
         PASS  TC-DB-010  LIVE operating mode is impossible; the default mode is DEMO_MANUAL
         PASS  TC-DB-011  a fourth or duplicate send attempt for one intent is rejected
         PASS  TC-DB-012  audit chain rejects a wrong prev_hash; audit rows cannot be updated or deleted
         PASS  TC-DB-013  an approval decision needs an approver and, once recorded, is final
         PASS  TC-DB-014  ledger entries are append-only; a REVERSAL must reference the entry it reverses
         PASS  TC-DB-015  a terminal intent state (CANCELLED) cannot change
         PASS  TC-DB-END  test database passes integrity_check and foreign_key_check afterwards

Summary: 12/12 checks passed. RESULT: PASS
```

การควบคุมคุณภาพเพิ่มเติม:

- **ทดสอบตัวตรวจสอบเอง:** ฝังข้อผิดพลาดโดยเจตนา 10 จุดลงในสำเนาทดลอง เช่น ปรับเพดานความเสี่ยงเป็น 2%, ฝัง API key ปลอม,
  ใส่ค่าลับใน `.env.example`, ตั้ง `AURUM_LIVE_TRADING_ARMED=true`, ลบ trigger และ import MetaTrader5 สคริปต์ตรวจพบครบทุกจุด
- **ข้อบกพร่องที่พบและแก้ไขแล้วระหว่างระยะที่ 1:**
  1. CHECK constraint ของตาราง `risk_evaluations` มีช่องโหว่: หาก `lot` เป็น NULL เงื่อนไขจะถูกประเมินเป็น NULL และ SQLite
     ถือว่าผ่าน แก้ไขแล้ว และมีการทดสอบ TC-DB-007 ป้องกันไม่ให้กลับมาอีก
  2. เพิ่มกลไกระดับฐานข้อมูล: order intent ประเภท ENTRY ต้องอ้างอิงผลประเมิน APPROVE จาก Risk Engine เท่านั้น และแก้ไขเงื่อนไข
     ของคำสั่งหลังอนุมัติไม่ได้ (TC-DB-008, TC-DB-009)
  3. แก้ตัวเลขใน Project Charter ให้สอดคล้องกับสูตรในนโยบาย (ระยะ SL ≈ $1.28 / ≈ $2.63 และงบ AI ขั้นต่ำ ≈ $0.40)
     และแก้การอ้างอิงข้ามเอกสารให้ถูกต้อง
- **แผนภาพ Mermaid:** render ได้ครบทั้ง 9 แผนภาพใน 6 ไฟล์ ไม่มี syntax error (ตรวจด้วย mermaid-cli 12.2.0 / mermaid 12.4.1
  บน Chromium) และเปิดดูภาพ state diagram ของ order intent เพื่อตรวจลำดับสถานะด้วยตาอีกชั้นหนึ่ง

## 6. สิ่งที่ยังขาด และการตัดสินใจที่ต้องการจาก CEO

### 6.1 การตัดสินใจที่ต้องการ

| รหัส | เรื่อง | ข้อเสนอของ CTO | ต้องการก่อน |
|---|---|---|---|
| D-01 | อนุมัติระยะที่ 1 และ Trading Policy v1.0.0 | อนุมัติ TP-01 … TP-14 ตามคำสั่ง CEO | Phase 2 |
| D-02 | กฎเสริม TP-15 … TP-29 | อนุมัติตามร่าง หรือระบุข้อที่ต้องแก้ (เลื่อนไปตัดสินได้ถึง Phase 4) | Phase 4 |
| D-03 | ขั้นตอนหลังชนเพดาน DD 5% | ทบทวนอย่างน้อย 5 วันทำการ แล้ว CEO จึงอนุมัติให้กลับมาเทรด (COMPANY_POLICY §4.5) | Phase 4 |
| D-04 | Broker และประเภทบัญชี demo | เลือกบัญชีที่หน่วย XAUUSD เล็กพอ: `volume_min × contract_size × ระยะ SL ทั่วไป ≤ 0.5% × equity` | Phase 2 |
| D-05 | เครื่อง Windows สำหรับ MT5 | PC ที่ใช้เฉพาะงานนี้ หรือ Windows VPS (ราว $10–30 ต่อเดือน) | Phase 2 |
| D-06 | แหล่ง Economic Calendar | ทางเลือก A: ส่งออกจากปฏิทินใน MQL5 (แนะนำ ไม่มีค่าใช้จ่าย) | Phase 2 |
| D-07 | ความเป็นส่วนตัวของ repository | เปลี่ยนเป็น private หรือสร้าง repository ใหม่แบบ private สำหรับ AURUM | Phase 2 |
| D-08 | AI: บัญชีผู้ให้บริการ, model ต่อ agent และงบประมาณ | ใช้ API key เฉพาะพร้อม spend limit และเลือก model tier ตามตารางต้นทุน (SYSTEM_ARCHITECTURE §12.6) | Phase 3 |
| D-09 | แหล่งข่าวที่อนุญาต | รายชื่อ RSS หรือ API ที่ CEO อนุมัติ | Phase 3 |
| D-10 | การเข้าถึง dashboard จากภายนอก | Zero-trust tunnel ที่มีการยืนยันตัวตน หรือใช้เฉพาะบนเครื่อง (localhost) | Phase 6 |
| D-11 | บัญชี demo ที่สองสำหรับ integration test | ใช้ test profile แยก เพื่อไม่ให้กินโควตา 1 เทรดต่อวันของบัญชีหลัก (กฎอื่นยังบังคับครบ) | Phase 6 |
| D-12 | LINE Official Account และ Google Sheet | สร้าง Messaging API channel และ Sheet สำหรับรายงาน | Phase 6–7 |
| D-13 | ปลายทาง backup นอกเครื่อง | ที่เก็บที่ CEO เลือก โดยเข้ารหัส AES-256 ก่อนส่งออก | Phase 8 |
| D-14 | แผนเงินทุน | ตัดสินหลัง Feasibility Report: คง $300 เป็นช่วงวิจัย หรือเพิ่มทุน | Phase 4 |
| D-15 | Cooling-off 72 ชั่วโมง | อนุมัติหลักการ: การผ่อนคลายนโยบายจะมีผลหลังอนุมัติแล้ว 72 ชั่วโมง | พร้อม D-01 |

### 6.2 สิ่งที่ยังไม่ได้ทำ (ตั้งใจเลื่อนไป หรือเป็นข้อจำกัด)

- ยังไม่มีโค้ดแอปพลิเคชัน ตามขอบเขตของระยะที่ 1
- ข้อมูลเฉพาะของ broker ยังไม่ได้ยืนยัน ได้แก่ contract size, tick value, ค่าคอมมิชชัน, spread, เขตเวลาของ server และชื่อ symbol
  จะตรวจด้วยข้อมูลจริงจากบัญชี demo ใน Phase 2
- `max_spread_points` ยังเป็น 0 (ยังไม่กำหนด ซึ่งหมายถึง NO TRADE) จนกว่าจะเก็บสถิติ spread จริง
- ตัวเลขต้นทุน AI อ้างอิงราคาที่บันทึกไว้ ณ 2026-11-03 ต้องตรวจราคาปัจจุบันก่อนอนุมัติงบ
- ระยะเวลาในแผนเป็นการประมาณการ
- ยังไม่ได้รับคำปรึกษาด้านกฎหมายและภาษี ซึ่งจำเป็นก่อนพิจารณา live trading ใด ๆ

## 7. ทะเบียนความเสี่ยง (Risk Register)

R1–R10 ตรงกับ PROJECT_CHARTER §13 ส่วน R11–R16 เป็นความเสี่ยงที่พบเพิ่มในระยะที่ 1

| รหัส | ความเสี่ยง | โอกาส | ผลกระทบ | การจัดการ | ผู้รับผิดชอบ |
|---|---|---|---|---|---|
| R1 | Lot ขั้นต่ำทำให้เทรดแทบไม่ได้ที่ทุน $300 | สูง | สูง | เกณฑ์เลือกบัญชี, Feasibility Report ใน Phase 2, CEO ตัดสิน (D-04, D-14) | CEO / CTO |
| R2 | ไม่มี edge ที่เป็นบวกหลังหักต้นทุน | สูง | สูง | Backtest ที่ลงทะเบียนสมมติฐานล่วงหน้า และ forward test; ยอมรับผล No-Go | CTO |
| R3 | ค่า AI สูงกว่ากำไร | สูง | กลาง | รัน agent เฉพาะเมื่อมีสัญญาณ, เพดานงบ, เลือก model ต่อ agent (D-08) | CEO |
| R4 | Look-ahead bias ของ LLM ทำให้ผล backtest ดีเกินจริง | กลาง | สูง | ประเมิน AI เฉพาะใน forward test (Phase 9) | CTO |
| R5 | ชนเพดาน DD 5% แล้วระบบหยุด | สูง | กลาง | ขั้นตอนหลังชนเพดาน (D-03) | CEO |
| R6 | ราคากระโดด (gap) หรือ slippage ทะลุ SL | กลาง | กลาง | Weekend-flat, news blackout, slippage buffer (TP-17, TP-20, TP-24) | CTO |
| R7 | Prompt injection ผ่านเนื้อหาข่าว | กลาง | กลาง | ข่าวเป็น untrusted data, agent ไม่มี tools, ratchet principle | CTO |
| R8 | เครื่อง Windows ไม่เสถียร (update, sleep, ไฟดับ) | กลาง | กลาง | Watchdog, SL ฝั่ง server, ตัวเลือก VPS, host hardening checklist | CTO |
| R9 | สเปกบัญชี demo ต่างจากบัญชีจริง | กลาง | กลาง | ตรวจสเปกบัญชีจริงก่อนพิจารณา live | CEO / CTO |
| R10 | ภาระด้านกฎหมาย การกำกับดูแล และภาษี | ต่ำ (ปัจจุบัน) | สูง (หาก live) | ขอคำปรึกษาผู้เชี่ยวชาญก่อน live | CEO |
| R11 | Repository เป็น public ทำให้แผน กลยุทธ์ หรือความลับรั่วไหล | กลาง | สูง | เปลี่ยนเป็น private (D-07), secret scanning, ความลับอยู่ใน environment variables เท่านั้น | CEO / CTO |
| R12 | ข้อบกพร่องในการส่งคำสั่ง (คำสั่งซ้ำ หรือไม่มี SL) | ต่ำ | สูง | Write-ahead intent, unique index, reconcile, fault injection, ตรวจ SL ภายใน 5 วินาที | CTO |
| R13 | แรงกดดันจากเป้าหมาย $6,000 ทำให้อยากผ่อนกฎ | กลาง | สูง | Ratchet principle, cooling-off 72 ชั่วโมง, ค่าคงที่ในโค้ด | CEO |
| R14 | เครื่องพัฒนา (Linux) ต่างจากเครื่องใช้งานจริง (Windows + MT5) | สูง | กลาง | Gateway interface และ contract test กับ MT5 จริงบน Windows | CTO |
| R15 | เวลา server ของ broker หรือ DST คลาดเคลื่อน ทำให้คำนวณวันเทรดหรือช่วงข่าวผิด | กลาง | กลาง | ตรวจเวลาเชิงประจักษ์ใน Phase 2 และเก็บทุกอย่างเป็น UTC | CTO |
| R16 | CEO อนุมัติคำขอเทรดไม่ทันภายใน 15 นาที | กลาง | ต่ำ | คำขอหมดอายุแล้วเป็น NO TRADE (ปลอดภัย) และแจ้งเตือนผ่าน LINE | CEO |

## 8. สถานะ Acceptance Criteria ของระยะที่ 1

| รหัส | เกณฑ์ (ย่อ) | ผล | หลักฐาน |
|---|---|---|---|
| AC-P1-01 | เอกสารครบและมีหัวข้อที่กำหนด | ✅ ผ่าน | V-01, V-02, V-03, V-09 |
| AC-P1-02 | `config/trading_policy.toml` ตรงกับคำสั่ง CEO | ✅ ผ่าน | V-05 |
| AC-P1-03 | TP-01 … TP-29 อยู่ในนโยบาย ไฟล์ config และ traceability matrix | ✅ ผ่าน | V-04 และการทบทวนเอกสาร |
| AC-P1-04 | `.env.example` มีแต่ placeholder, ไม่มีความลับ, `.gitignore` ครอบคลุม | ✅ ผ่าน | V-06, V-07, V-08 |
| AC-P1-05 | DDL compile ได้และ trigger ทำงานตามแบบ | ✅ ผ่าน | V-11, V-12 (TC-DB-001 … TC-DB-015) |
| AC-P1-06 | ไม่มีโค้ด import MetaTrader5 และไม่เชื่อมบัญชีเทรด | ✅ ผ่าน | V-10 |
| AC-P1-07 | รายงานภาษาไทยระบุผล สิ่งที่ขาด ความเสี่ยง และการตัดสินใจ | ✅ ผ่าน | รายงานฉบับนี้ |
| AC-P1-08 | CEO บันทึกการตัดสินใจ Gate 1 (รวม TP-15 … TP-29) | ⏳ รอ CEO | หัวข้อที่ 10 |

## 9. ขั้นตอนถัดไป

- **จะไม่เริ่มงาน Phase 2 จนกว่า CEO จะอนุมัติ** และจะไม่เชื่อมต่อบัญชีเทรดใด ๆ
- เมื่อได้รับอนุมัติ Phase 2 (Market Data & Database ประมาณ 2–3 สัปดาห์) จะเริ่มจาก: ตั้งค่า `pyproject.toml`, lockfile และ CI,
  migrations ของฐานข้อมูลและ audit log, gateway แบบอ่านอย่างเดียวสำหรับ MT5 (ไม่มีฟังก์ชันส่งคำสั่ง), ตรวจสเปก symbol และเวลา
  server, เก็บข้อมูลราคาและ calendar และจัดทำ **Feasibility Report** เรื่อง lot ขั้นต่ำด้วยข้อมูลจริง
- สิ่งที่ CEO ต้องเตรียมสำหรับ Phase 2: ตัดสินใจ D-01, D-04, D-05, D-06 และ D-07 จากนั้นเปิดบัญชี demo แล้ว login ใน MT5 บนเครื่อง
  Windows ด้วยตนเอง **ไม่ต้องส่งรหัสผ่านให้ทีมพัฒนาหรือ AI**
- วิธีตรวจทานที่แนะนำ: (1) รัน `python scripts/verify_phase1.py` (2) อ่าน PROJECT_CHARTER §4 (3) อ่าน COMPANY_POLICY §3 และ §5
  (4) ตัดสินใจตามตารางในหัวข้อ 6.1

## 10. การอนุมัติของ CEO (Phase Gate 1)

| รายการ | การตัดสินใจ |
|---|---|
| ผลการพิจารณาระยะที่ 1 | ☐ APPROVED ☐ APPROVED WITH CONDITIONS ☐ REJECTED |
| Trading Policy v1.0.0 (TP-01 … TP-14) | ☐ อนุมัติ ☐ แก้ไข: ________ |
| กฎเสริม TP-15 … TP-29 | ☐ อนุมัติทั้งหมด ☐ อนุมัติบางข้อ: ________ ☐ เลื่อนไปตัดสินใน Phase 4 |
| เงื่อนไขเพิ่มเติม | ________ |
| ลงนาม CEO / วันที่ | ________ / ________ |
