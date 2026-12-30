{
// ---------------------------------------------------------------------------
// Debt Management System — interactive demo (all data is sample data)
// ---------------------------------------------------------------------------
const qs = new URLSearchParams(location.search);
const REC = qs.has('rec');                 // scripted screen-recording mode (local only)
const TODAY = '2027-01-05';                // the demo's fixed "today"
const KEY = 'dms-demo-v1';

const TH_M = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.'];
const TH_MF = ['มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน', 'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม'];
const TH_D = ['อา', 'จ', 'อ', 'พ', 'พฤ', 'ศ', 'ส'];
const TH_DF = ['อาทิตย์', 'จันทร์', 'อังคาร', 'พุธ', 'พฤหัสบดี', 'ศุกร์', 'เสาร์'];
const TYPES = {
  car: { n: 'สินเชื่อรถยนต์', c: '#34D399', i: 'car', mode: 'flat' },
  card: { n: 'บัตรเครดิต', c: '#F2C14E', i: 'card', mode: 'reduce' },
  personal: { n: 'สินเชื่อส่วนบุคคล', c: '#5AA9F5', i: 'bank', mode: 'reduce' },
  install: { n: 'ผ่อนสินค้า', c: '#F07AB0', i: 'bag', mode: 'flat' },
  home: { n: 'สินเชื่อบ้าน', c: '#A78BFA', i: 'home', mode: 'reduce' },
  other: { n: 'อื่น ๆ', c: '#94A3B8', i: 'people', mode: 'flat' },
};
const TYPE_ORDER = Object.keys(TYPES);
const VIEWS = [
  { id: 'overview', n: 'ภาพรวม', side: 'ภาพรวม', i: 'grid' },
  { id: 'debts', n: 'หนี้สิน', side: 'บัญชีหนี้', i: 'list' },
  { id: 'calendar', n: 'ปฏิทิน', side: 'ปฏิทินชำระ', i: 'cal' },
  { id: 'plan', n: 'แผน', side: 'แผนปลดหนี้', i: 'flag' },
  { id: 'history', n: 'ประวัติ', side: 'ประวัติการชำระ', i: 'clock' },
];
const ST = { paid: 'ชำระแล้ว', over: 'เลยกำหนด', today: 'ครบกำหนดวันนี้', soon: 'ใกล้ครบกำหนด', up: 'รอชำระ' };
const STC = { paid: '#34D399', over: '#F26D6D', today: '#F5A524', soon: '#5AA9F5', up: '#7286A3' };

// ---------- helpers ----------
const $ = s => document.querySelector(s);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const icon = id => `<svg class="i"><use href="#i-${id}"/></svg>`;
const baht = n => '฿' + Math.round(n).toLocaleString('en-US');
const pct = n => (Math.round(n * 1000) / 10).toFixed(1) + '%';
const pad = n => String(n).padStart(2, '0');
const ds = (y, m, d) => `${y}-${pad(m)}-${pad(d)}`;
const pd = s => s.split('-').map(Number);
const dim = (y, m) => new Date(y, m, 0).getDate();
const dn = s => { const [y, m, d] = pd(s); return Date.UTC(y, m - 1, d) / 864e5; };
const fmtD = s => { const [y, m, d] = pd(s); return `${d} ${TH_M[m - 1]} ${y}`; };
const fmtDs = s => { const [, m, d] = pd(s); return `${d} ${TH_M[m - 1]}`; };
const fmtM = (y, m) => `${TH_M[m - 1]} ${y}`;
const addM = (y, m, k) => { const t = y * 12 + (m - 1) + k; return [Math.floor(t / 12), (t % 12) + 1]; };
const toNum = s => +String(s).replace(/[^0-9.]/g, '') || 0;
const hexA = (h, a) => `rgba(${parseInt(h.slice(1, 3), 16)},${parseInt(h.slice(3, 5), 16)},${parseInt(h.slice(5, 7), 16)},${a})`;
const typeIc = t => `<span class="ic" style="background:${hexA(TYPES[t].c, 0.15)};color:${TYPES[t].c}">${icon(TYPES[t].i)}</span>`;
const [TY, TM, TD] = pd(TODAY);
const prog = d => d.original > 0 ? Math.min(1, Math.max(0, (d.original - d.balance) / d.original)) : 0;
const byDateDesc = (a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : (b.id > a.id ? 1 : -1));

// ---------- animation (requestAnimationFrame + performance.now) ----------
const REDUCE = !REC && matchMedia('(prefers-reduced-motion: reduce)').matches;
const easeO = t => 1 - (1 - t) ** 3;
const easeIO = t => (t < 0.5 ? 4 * t * t * t : 1 - ((-2 * t + 2) ** 3) / 2);
function tween(ms, fn, done, ez = easeO) {
  if (REDUCE || ms <= 0) { fn(1); if (done) done(); return; }
  const t0 = performance.now();
  const step = now => { const k = Math.min(1, Math.max(0, (now - t0) / ms)); fn(ez(k)); if (k < 1) requestAnimationFrame(step); else if (done) done(); };
  requestAnimationFrame(step);
}
const shown = {};
function animateNums(root, first) {
  root.querySelectorAll('[data-k]').forEach(el => {
    const k = el.dataset.k, to = +el.dataset.v, f = el.dataset.f || 'baht';
    const from = k in shown ? shown[k] : (first ? 0 : to);
    shown[k] = to;
    if (f === 'w') { el.style.width = from * 100 + '%'; if (from !== to) tween(first ? 1300 : 1000, e => { el.style.width = (from + (to - from) * e) * 100 + '%'; }); return; }
    const fmt = v => (f === 'pct' ? pct(v) : baht(v));
    el.textContent = fmt(from);
    if (from !== to) tween(first ? 1300 : 1100, e => { el.textContent = fmt(from + (to - from) * e); });
  });
}

// ---------- state ----------
let S = null;
const UI = { view: 'overview', q: '', type: 'all', cal: [TY, TM], sel: TD, strat: 'avalanche', extra: 0, hf: 'all', flash: null };
function seed(scn) {
  const all = [
    { id: 'd1', name: 'ผ่อนรถยนต์', type: 'car', original: 591000, balance: 315200, monthly: 9850, rate: 3.19, mode: 'flat', dueDay: 5 },
    { id: 'd2', name: 'บัตรเครดิต', type: 'card', original: 52000, balance: 48500, monthly: 3500, rate: 16, mode: 'reduce', dueDay: 25 },
    { id: 'd3', name: 'สินเชื่อส่วนบุคคล', type: 'personal', original: 120000, balance: 86400, monthly: 4320, rate: 18, mode: 'reduce', dueDay: 15 },
    { id: 'd4', name: 'ผ่อนโทรศัพท์ 0%', type: 'install', original: 36000, balance: 18000, monthly: 3000, rate: 0, mode: 'flat', dueDay: 10 },
    { id: 'd5', name: 'ยืมครอบครัว', type: 'other', original: 30000, balance: 20000, monthly: 2000, rate: 0, mode: 'flat', dueDay: 28 },
  ];
  const debts = scn === 'rec' ? all.filter(d => d.id !== 'd4') : all;
  const pays = []; let n = 1;
  for (const m of [10, 11, 12]) for (const d of debts) {
    pays.push({ id: 'p' + pad(n++), debtId: d.id, amount: d.monthly, date: ds(2026, m, Math.min(d.dueDay, dim(2026, m))), note: d.type === 'car' ? `งวดที่ ${m + 16}` : d.type === 'card' ? 'ตัดบัญชีอัตโนมัติ' : '' });
  }
  return { v: 1, debts: debts.map(d => ({ ...d })), pays, seq: 100 };
}
function load() {
  if (REC) return null;
  try { const j = JSON.parse(localStorage.getItem(KEY)); if (j && j.v === 1 && Array.isArray(j.debts) && Array.isArray(j.pays)) return j; } catch (e) { /* storage unavailable */ }
  return null;
}
function save() { if (REC) return; try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* storage unavailable */ } }

// ---------- derived data ----------
const debtById = id => S.debts.find(d => d.id === id);
const paidIn = (d, y, m) => S.pays.some(p => p.debtId === d.id && p.date.slice(0, 7) === `${y}-${pad(m)}`);
const dueOf = (d, y, m) => ds(y, m, Math.min(d.dueDay, dim(y, m)));
function nextDue(d) {
  let y = TY, m = TM;
  if (paidIn(d, y, m)) [y, m] = addM(y, m, 1);
  return dueOf(d, y, m);
}
function statusOf(d) {
  if (d.balance <= 0) return { k: 'done', t: 'ปิดยอดแล้ว', diff: 9999 };
  const due = nextDue(d), diff = dn(due) - dn(TODAY);
  if (diff < 0) return { k: 'over', t: `เลยกำหนด ${-diff} วัน`, due, diff };
  if (diff === 0) return { k: 'today', t: 'ครบกำหนดวันนี้', due, diff };
  return { k: diff <= 7 ? 'soon' : 'up', t: `อีก ${diff} วัน`, due, diff };
}
function mStatus(d, y, m) {
  if (paidIn(d, y, m)) return 'paid';
  if (d.balance <= 0) return null;
  const diff = dn(dueOf(d, y, m)) - dn(TODAY);
  return diff < 0 ? 'over' : diff === 0 ? 'today' : diff <= 7 ? 'soon' : 'up';
}
function totals() {
  const t = { orig: 0, bal: 0, monthly: 0, n: S.debts.length, month: 0 };
  for (const d of S.debts) { t.orig += d.original; t.bal += d.balance; if (d.balance > 0) t.monthly += d.monthly; }
  for (const p of S.pays) if (p.date.slice(0, 7) === TODAY.slice(0, 7)) t.month += p.amount;
  t.paid = t.orig - t.bal; t.p = t.orig ? t.paid / t.orig : 0;
  return t;
}
const dueText = s => s.k === 'done' ? 'ปิดยอดแล้ว' : s.k === 'today' ? 'ครบกำหนดวันนี้' : `ครบกำหนด ${fmtDs(s.due)} · ${s.t}`;
const alerts = () => S.debts.map(d => ({ d, s: statusOf(d) })).filter(x => ['over', 'today', 'soon'].includes(x.s.k)).sort((a, b) => a.s.diff - b.s.diff);

// payoff estimate: monthly steps, fixed rates, no new debt. roll=false: every debt pays only its own installment.
function simulate({ roll = true, strategy = 'avalanche', extra = 0 } = {}) {
  const L = S.debts.filter(d => d.balance > 0.5).map(d => ({ id: d.id, name: d.name, type: d.type, b: d.balance, pay: d.monthly, r: d.mode === 'reduce' ? (+d.rate || 0) / 1200 : 0, skip: paidIn(d, TY, TM), m: 0 }));
  const budget = L.reduce((s, d) => s + d.pay, 0) + (roll ? extra : 0);
  const series = [L.reduce((s, d) => s + d.b, 0)];
  let k = 0, interest = 0, stuck = false;
  while (L.some(d => d.b > 0.5)) {
    if (k >= 480) { stuck = true; break; }
    let avail = budget;
    for (const d of L) {
      if (d.b <= 0.5) continue;
      if (k === 0 && d.skip) { avail -= d.pay; continue; }          // this month's installment is already recorded
      const i = d.b * d.r; d.b += i; interest += i;
      const p = Math.min(d.pay, d.b); d.b -= p; avail -= p;
      if (d.b <= 0.5) { d.b = 0; d.m = k + 1; }
    }
    if (roll && avail > 0.5) {
      const order = L.filter(d => d.b > 0.5).sort(strategy === 'snowball' ? (a, b) => a.b - b.b : (a, b) => b.r - a.r || a.b - b.b);
      for (const d of order) { if (avail <= 0.5) break; const p = Math.min(avail, d.b); d.b -= p; avail -= p; if (d.b <= 0.5) { d.b = 0; d.m = k + 1; } }
    }
    k++; series.push(L.reduce((s, d) => s + d.b, 0));
  }
  return { months: k, interest, series, budget, stuck, payoff: L.map(d => ({ id: d.id, name: d.name, type: d.type, m: d.m })).sort((a, b) => a.m - b.m) };
}
const endMonth = months => addM(TY, TM, Math.max(0, months - 1));

// ---------- views ----------
const headActs = () => `<div class="acts"><button class="btn ghost" data-act="add" type="button">${icon('plus')}เพิ่มหนี้</button><button class="btn" data-act="pay" type="button">${icon('wallet')}บันทึกชำระ</button><button class="bell" data-act="alerts" type="button" aria-label="การแจ้งเตือน">${icon('bell')}<em class="bdg" hidden>0</em></button></div>`;
const todayLine = () => `วัน${TH_DF[new Date(TY, TM - 1, TD).getDay()]}ที่ ${fmtD(TODAY)}`;

function alertRows(A, withBtn = true) {
  return A.map(({ d, s }) => `<div class="item"><div class="row">${typeIc(d.type)}<div class="grow"><div class="tt">${esc(d.name)}</div><div class="sub">ครบกำหนด ${fmtDs(s.due)} · <span class="num">${baht(Math.min(d.monthly, d.balance))}</span></div><div style="margin-top:6px"><span class="chip ${s.k}">${s.t}</span></div></div>${withBtn ? `<button class="btn sm" data-act="pay" data-id="${d.id}" type="button">ชำระ</button>` : ''}</div></div>`).join('');
}

function vOverview() {
  const T = totals(), A = alerts(), base = simulate({ roll: false });
  const mix = TYPE_ORDER.map(t => ({ t, v: S.debts.filter(d => d.type === t).reduce((s, d) => s + d.balance, 0) })).filter(x => x.v > 0);
  const C = 2 * Math.PI * 46; let acc = 0;
  const segs = mix.map(x => { const l = (x.v / (T.bal || 1)) * C; const s = `<circle cx="60" cy="60" r="46" fill="none" stroke="${TYPES[x.t].c}" stroke-width="15" data-l="${Math.max(0, l - 2.2).toFixed(2)}" data-s="${acc.toFixed(2)}" stroke-dasharray="0 ${C}"/>`; acc += l; return s; }).join('');
  const recent = [...S.pays].sort(byDateDesc).slice(0, 4);
  const [ey, em] = endMonth(base.months);
  return `
  <div class="page-head"><div><h1>ภาพรวมหนี้สิน</h1><p>${todayLine()}</p></div>${headActs()}</div>
  <div class="grid ov">
    <section class="card hero">
      <div class="lbl">ยอดหนี้คงเหลือทั้งหมด</div>
      <div class="big num" data-k="tot" data-v="${T.bal}">${baht(T.bal)}</div>
      <div class="of">จากยอดหนี้ตั้งต้น <span class="num">${baht(T.orig)}</span> · ${T.n} บัญชี</div>
      <div class="prog"><span>ความคืบหน้าการชำระ</span><b class="num" data-k="totp" data-v="${T.p}" data-f="pct">${pct(T.p)}</b></div>
      <div class="bar"><i data-k="bar-tot" data-v="${T.p}" data-f="w"></i></div>
      <div class="stats">
        <div class="stat"><span>ยอดชำระสะสม</span><b class="num" data-k="paid" data-v="${T.paid}">${baht(T.paid)}</b></div>
        <div class="stat"><span>ภาระผ่อนต่อเดือน</span><b class="num" data-k="mon" data-v="${T.monthly}">${baht(T.monthly)}</b></div>
        <div class="stat dk"><span>ชำระแล้วเดือนนี้</span><b class="num" data-k="mpaid" data-v="${T.month}">${baht(T.month)}</b></div>
      </div>
    </section>
    <section class="card est">
      <div class="card-h"><h2>ประมาณการวันปลดหนี้</h2><button class="link" data-go="plan" type="button">ดูแผน</button></div>
      ${base.months ? `<div class="small">หากผ่อนตามค่างวดปกติทุกเดือน</div><div class="when">${fmtM(ey, em)}</div><div class="muted">อีกประมาณ ${base.months} เดือน</div>` : '<div class="when">ปลดหนี้ครบแล้ว</div>'}
      <div class="note">ประมาณการตามสมมติฐาน ไม่ใช่การรับประกันผล</div>
    </section>
    <section class="card soon">
      <div class="card-h"><h2>แจ้งเตือนครบกำหนด</h2><span class="chip ${A.length ? 'today' : 'paid'}">${A.length ? A.length + ' รายการใน 7 วัน' : 'ไม่มีรายการ'}</span></div>
      ${A.length ? `<div class="list">${alertRows(A)}</div>` : `<div class="empty">ไม่มีรายการครบกำหนดใน 7 วันนี้</div>`}
    </section>
    <section class="card mixc">
      <div class="card-h"><h2>สัดส่วนหนี้คงเหลือ</h2></div>
      <div class="mix"><div class="donut"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="46" fill="none" stroke="rgba(255,255,255,.06)" stroke-width="15"/>${segs}</svg><div class="c"><span>คงเหลือ</span><b class="num">${baht(T.bal)}</b></div></div>
      <div class="leg">${mix.map(x => `<div><i style="background:${TYPES[x.t].c}"></i><span>${TYPES[x.t].n}</span><b class="num">${pct(x.v / (T.bal || 1))}</b></div>`).join('')}</div></div>
    </section>
    <section class="card lst">
      <div class="card-h"><h2>บัญชีหนี้ของฉัน</h2><button class="link" data-go="debts" type="button">ทั้งหมด</button></div>
      <div class="list">${S.debts.map(d => { const s = statusOf(d), p = prog(d); return `<button class="item" data-act="detail" data-id="${d.id}" type="button"><div class="row">${typeIc(d.type)}<div class="grow"><div class="tt">${esc(d.name)}</div><div class="sub">${dueText(s)}</div></div><div class="amt num" data-k="bal-${d.id}" data-v="${d.balance}">${baht(d.balance)}</div></div><div class="row"><div class="bar thin grow"><i data-k="bar-${d.id}" data-v="${p}" data-f="w"></i></div><span class="small num" data-k="pc-${d.id}" data-v="${p}" data-f="pct">${pct(p)}</span></div></button>`; }).join('') || '<div class="empty">ยังไม่มีรายการหนี้</div>'}</div>
    </section>
    <section class="card rec">
      <div class="card-h"><h2>บันทึกการชำระล่าสุด</h2><button class="link" data-go="history" type="button">ดูประวัติ</button></div>
      <div class="list">${recent.map(payRow).join('') || '<div class="empty">ยังไม่มีการบันทึก</div>'}</div>
    </section>
  </div>
  <div class="demo-note"><span>ข้อมูลทั้งหมดเป็นข้อมูลจำลองเพื่อการสาธิต</span><button class="btn ghost sm" data-act="reset" type="button">รีเซ็ตข้อมูลจำลอง</button></div>`;
}

function payRow(p, del = false) {
  const d = debtById(p.debtId); const t = d ? d.type : 'other';
  return `<div class="item"><div class="row">${typeIc(t)}<div class="grow"><div class="tt">${esc(d ? d.name : 'รายการที่ลบแล้ว')}</div><div class="sub">${fmtD(p.date)}${p.note ? ' · ' + esc(p.note) : ''}</div></div><div class="amt num" style="color:#6EE7B7">−${baht(p.amount)}</div>${del ? `<button class="x" data-act="delpay" data-id="${p.id}" type="button" aria-label="ลบรายการชำระ">${icon('trash')}</button>` : ''}</div></div>`;
}

function debtCard(d) {
  const s = statusOf(d), p = prog(d);
  return `<button class="debt${UI.flash === d.id ? ' flash' : ''}" data-act="detail" data-id="${d.id}" type="button">
    <div class="row">${typeIc(d.type)}<div class="grow"><div class="tt">${esc(d.name)}</div><div class="sub">${TYPES[d.type].n}</div></div><div><div class="amt num" data-k="bal-${d.id}" data-v="${d.balance}">${baht(d.balance)}</div><div class="sub" style="text-align:right">จาก <span class="num">${baht(d.original)}</span></div></div></div>
    <div class="row"><div class="bar thin grow"><i data-k="bar-${d.id}" data-v="${p}" data-f="w"></i></div><span class="small num" data-k="pc-${d.id}" data-v="${p}" data-f="pct">${pct(p)}</span></div>
    <div class="meta"><span class="chip num">${baht(d.monthly)}/เดือน</span><span class="chip">ทุกวันที่ ${d.dueDay}</span><span class="chip">${+d.rate ? 'ดอกเบี้ย ' + d.rate + '%' : 'ไม่มีดอกเบี้ย'}</span><span class="chip ${s.k}">${s.t}</span></div>
  </button>`;
}
function debtList() {
  const q = UI.q.trim().toLowerCase();
  const L = S.debts.filter(d => (UI.type === 'all' || d.type === UI.type) && (!q || d.name.toLowerCase().includes(q) || TYPES[d.type].n.includes(q)));
  return L.length ? L.map(debtCard).join('') : `<div class="empty">ไม่พบรายการที่ค้นหา</div>`;
}
function vDebts() {
  const T = totals();
  const types = TYPE_ORDER.filter(t => S.debts.some(d => d.type === t));
  return `
  <div class="page-head"><div><h1>บัญชีหนี้ของฉัน</h1><p><span id="dcount">${S.debts.length}</span> บัญชี · คงเหลือรวม <span class="num" data-k="tot" data-v="${T.bal}">${baht(T.bal)}</span></p></div><button class="btn sm m-only" data-act="add" type="button">${icon('plus')}เพิ่มหนี้</button>${headActs()}</div>
  <div class="tools">
    <label class="search">${icon('search')}<input id="q" type="search" placeholder="ค้นหาชื่อรายการหนี้" value="${esc(UI.q)}" autocomplete="off" aria-label="ค้นหา"></label>
    <div class="chips">${['all', ...types].map(t => `<button class="fchip${UI.type === t ? ' on' : ''}" data-act="ftype" data-v="${t}" type="button">${t === 'all' ? 'ทั้งหมด' : TYPES[t].n}</button>`).join('')}</div>
  </div>
  <div class="dl" id="dlist">${debtList()}</div>
  <div class="demo-note"><span>ข้อมูลทั้งหมดเป็นข้อมูลจำลองเพื่อการสาธิต</span></div>`;
}

function vCalendar() {
  const [y, m] = UI.cal, n = dim(y, m), first = new Date(y, m - 1, 1).getDay();
  const items = S.debts.map(d => ({ d, day: Math.min(d.dueDay, n), s: mStatus(d, y, m) })).filter(x => x.s).sort((a, b) => a.day - b.day);
  const isNow = y === TY && m === TM;
  const sel = Math.min(UI.sel, n);
  let cells = '';
  for (let i = 0; i < first; i++) cells += '<div class="day out"></div>';
  for (let d = 1; d <= n; d++) {
    const its = items.filter(x => x.day === d);
    cells += `<button class="day${isNow && d === TD ? ' td' : ''}${d === sel ? ' sel' : ''}" data-act="day" data-v="${d}" type="button" aria-label="${d} ${TH_MF[m - 1]}${its.length ? ' มี ' + its.length + ' รายการ' : ''}"><span>${d}</span>${its.length ? `<span class="dots">${its.map(x => `<i style="background:${STC[x.s]}"></i>`).join('')}</span>` : ''}</button>`;
  }
  const selIts = items.filter(x => x.day === sel);
  const due = items.reduce((s, x) => s + Math.min(x.d.monthly, x.d.balance || x.d.monthly), 0);
  const paid = S.pays.filter(p => p.date.slice(0, 7) === `${y}-${pad(m)}`).reduce((s, p) => s + p.amount, 0);
  const row = x => `<div class="item"><div class="row">${typeIc(x.d.type)}<div class="grow"><div class="tt">${esc(x.d.name)}</div><div class="sub">วันที่ ${x.day} ${TH_M[m - 1]} · <span class="num">${baht(x.d.monthly)}</span></div><div style="margin-top:6px"><span class="chip ${x.s}">${x.s === 'soon' || x.s === 'up' ? `${ST[x.s]} · อีก ${dn(ds(y, m, x.day)) - dn(TODAY)} วัน` : ST[x.s]}</span></div></div>${x.s !== 'paid' && x.d.balance > 0 ? `<button class="btn sm" data-act="pay" data-id="${x.d.id}" type="button">ชำระ</button>` : icon('check')}</div></div>`;
  return `
  <div class="page-head"><div><h1>ปฏิทินกำหนดชำระ</h1><p>${todayLine()}</p></div>${headActs()}</div>
  <div class="cv">
    <section class="card">
      <div class="cal-h"><button data-act="calm" data-v="-1" type="button" aria-label="เดือนก่อนหน้า">${icon('left')}</button><h2>${TH_MF[m - 1]} ${y}</h2><button data-act="calm" data-v="1" type="button" aria-label="เดือนถัดไป">${icon('right')}</button></div>
      <div class="wk">${TH_D.map(d => `<span>${d}</span>`).join('')}</div>
      <div class="days">${cells}</div>
      <div class="legend">${['paid', 'today', 'soon', 'up', 'over'].map(k => `<span class="chip ${k === 'up' ? '' : k}"><i style="width:8px;height:8px;border-radius:50%;background:${STC[k]}"></i>${ST[k]}</span>`).join('')}</div>
    </section>
    <div class="grid">
      <section class="card">
        <div class="card-h"><h2>วันที่ ${sel} ${TH_MF[m - 1]}</h2><span class="chip">${selIts.length} รายการ</span></div>
        <div class="list">${selIts.map(row).join('') || '<div class="empty">ไม่มีกำหนดชำระในวันนี้</div>'}</div>
      </section>
      <section class="card">
        <div class="card-h"><h2>ทั้งเดือน</h2><span class="small num">ชำระแล้ว ${baht(paid)} / ${baht(due)}</span></div>
        <div class="list">${items.map(row).join('') || '<div class="empty">ไม่มีกำหนดชำระในเดือนนี้</div>'}</div>
      </section>
    </div>
  </div>`;
}

function planParts() {
  const base = simulate({ roll: false }), plan = simulate({ roll: true, strategy: UI.strat, extra: UI.extra });
  UI._base = base; UI._plan = plan;
  const [py, pm] = endMonth(plan.months), faster = base.months - plan.months, saved = Math.max(0, base.interest - plan.interest);
  const res = plan.stuck ? `<div class="when" style="font-size:22px">ประมาณการไม่ได้</div><div class="note">ค่างวดของบางรายการไม่พอจ่ายดอกเบี้ย ลองเพิ่มยอดชำระต่อเดือน</div>`
    : !plan.months ? `<div class="when">ปลดหนี้ครบแล้ว</div>`
    : `<div class="small">ประมาณการวันปลดหนี้</div><div class="when">${fmtM(py, pm)}</div><div class="muted">อีกประมาณ ${plan.months} เดือน</div>
      <div class="res">
        <div class="stat"><span>เร็วขึ้นกว่าผ่อนตามค่างวดปกติ</span><b class="g">${faster > 0 ? faster + ' เดือน' : 'เท่าเดิม'}</b></div>
        <div class="stat"><span>ยอดชำระต่อเดือน</span><b class="num">${baht(plan.budget)}</b></div>
        <div class="stat"><span>ดอกเบี้ยรวมโดยประมาณ</span><b class="num">${baht(plan.interest)}</b></div>
        <div class="stat"><span>ดอกเบี้ยลดลงประมาณ</span><b class="num g">${baht(saved)}</b></div>
      </div>`;
  const order = plan.payoff.filter(x => x.m).map((x, i) => { const [y, m] = endMonth(x.m); return `<div class="row">${typeIc(x.type)}<div class="grow"><div class="tt">${i + 1}. ${esc(x.name)}</div><div class="sub">ปิดยอดประมาณ ${fmtM(y, m)}</div></div><span class="chip">${x.m} เดือน</span></div>`; }).join('');
  return { res, order };
}
function vPlan() {
  const p = planParts();
  return `
  <div class="page-head"><div><h1>แผนปลดหนี้</h1><p>เลือกวิธีจัดลำดับและยอดชำระเพิ่ม แล้วดูวันปลดหนี้โดยประมาณ</p></div>${headActs()}</div>
  <div class="pv">
    <section class="card">
      <h2 style="margin-bottom:10px">วิธีจัดลำดับการชำระ</h2>
      <div class="seg" role="group" aria-label="วิธีจัดลำดับ"><button class="${UI.strat === 'snowball' ? 'on' : ''}" data-act="strat" data-v="snowball" type="button">ยอดน้อยก่อน<br><span style="font-weight:500;font-size:13px">Snowball</span></button><button class="${UI.strat === 'avalanche' ? 'on' : ''}" data-act="strat" data-v="avalanche" type="button">ดอกเบี้ยสูงก่อน<br><span style="font-weight:500;font-size:13px">Avalanche</span></button></div>
      <div class="slider"><div class="row"><span class="grow muted">ชำระเพิ่มต่อเดือน</span><b class="num" id="xval">${baht(UI.extra)}</b></div><input id="extra" type="range" min="0" max="15000" step="500" value="${UI.extra}" aria-label="ชำระเพิ่มต่อเดือน"></div>
      <div id="planres" style="margin-top:16px">${p.res}</div>
      <div class="note">สมมติฐาน: ชำระตามค่างวดทุกเดือนตรงเวลา อัตราดอกเบี้ยคงที่ ไม่มีหนี้ใหม่ และเมื่อปิดยอดรายการใดแล้วจะนำค่างวดนั้นไปโปะรายการถัดไป ผลลัพธ์เป็นการประมาณการเพื่อช่วยวางแผน ไม่ใช่การรับประกันผล</div>
    </section>
    <section class="card">
      <div class="card-h"><h2>ยอดหนี้คงเหลือตามเวลา</h2></div>
      <div class="legend" style="margin:0"><span class="chip"><i style="width:14px;height:3px;background:#34D399"></i>แผนที่เลือก</span><span class="chip"><i style="width:14px;height:0;border-top:2px dashed #7286A3"></i>ผ่อนตามค่างวดปกติ</span></div>
      <svg id="chart" class="chart" role="img" aria-label="กราฟยอดหนี้คงเหลือตามเวลา"></svg>
      <h2 style="margin:14px 0 4px">ลำดับการปิดยอด</h2>
      <div class="order list" id="planorder">${p.order}</div>
    </section>
  </div>`;
}
let chartRO = null;
function drawChart() {
  const svg = $('#chart'); if (!svg) return;
  const draw = () => {
    const el = $('#chart'); if (!el) return;
    const W = el.clientWidth || 320, H = 190, pl = 6, pr = 6, pt = 12, pb = 24;
    const a = UI._base.series, b = UI._plan.series;
    const n = Math.max(a.length, b.length, 2) - 1, max = Math.max(...a, ...b, 1);
    const X = i => pl + (W - pl - pr) * i / n, Y = v => pt + (H - pt - pb) * (1 - v / max);
    const path = s => s.map((v, i) => `${i ? 'L' : 'M'}${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join('');
    const [ey, em] = endMonth(n);
    el.setAttribute('viewBox', `0 0 ${W} ${H}`);
    el.innerHTML = `<defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#12B886" stop-opacity=".42"/><stop offset="1" stop-color="#12B886" stop-opacity="0"/></linearGradient></defs>
      <line x1="${pl}" x2="${W - pr}" y1="${Y(0)}" y2="${Y(0)}" stroke="rgba(255,255,255,.12)"/>
      <path d="${path(b)}L${X(b.length - 1).toFixed(1)},${Y(0).toFixed(1)}L${X(0)},${Y(0).toFixed(1)}Z" fill="url(#ga)"/>
      <path d="${path(a)}" fill="none" stroke="#7286A3" stroke-width="2" stroke-dasharray="5 5"/>
      <path d="${path(b)}" fill="none" stroke="#34D399" stroke-width="3" stroke-linejoin="round"/>
      <circle cx="${X(b.length - 1).toFixed(1)}" cy="${Y(0).toFixed(1)}" r="5" fill="#F2C14E"/>
      <text x="${pl}" y="${H - 5}" fill="#7286A3" font-size="12">${fmtM(TY, TM)}</text>
      <text x="${W - pr}" y="${H - 5}" fill="#7286A3" font-size="12" text-anchor="end">${fmtM(ey, em)}</text>`;
  };
  if (!chartRO) chartRO = new ResizeObserver(() => draw());
  chartRO.disconnect(); chartRO.observe(svg); draw();
}
function updatePlan() {
  const p = planParts();
  $('#planres').innerHTML = p.res; $('#planorder').innerHTML = p.order; $('#xval').textContent = baht(UI.extra);
  document.querySelectorAll('.seg button').forEach(b => b.classList.toggle('on', b.dataset.v === UI.strat));
  drawChart(); snap();
}

function vHistory() {
  const L = S.pays.filter(p => UI.hf === 'all' || p.debtId === UI.hf).sort(byDateDesc);
  const groups = []; for (const p of L) { const k = p.date.slice(0, 7); let g = groups.find(x => x.k === k); if (!g) groups.push(g = { k, items: [] }); g.items.push(p); }
  const total = L.reduce((s, p) => s + p.amount, 0);
  return `
  <div class="page-head"><div><h1>ประวัติการชำระ</h1><p>${L.length} รายการ · รวม <span class="num">${baht(total)}</span></p></div>${headActs()}</div>
  <div class="tools"><div class="chips">${[{ id: 'all', name: 'ทั้งหมด' }, ...S.debts].map(d => `<button class="fchip${UI.hf === d.id ? ' on' : ''}" data-act="hf" data-v="${d.id}" type="button">${esc(d.name)}</button>`).join('')}</div></div>
  <div class="grid">${groups.map(g => { const [y, m] = pd(g.k + '-01'); return `<section class="card"><div class="card-h"><h2>${TH_MF[m - 1]} ${y}</h2><span class="small num">รวม ${baht(g.items.reduce((s, p) => s + p.amount, 0))}</span></div><div class="list">${g.items.map(p => payRow(p, true)).join('')}</div></section>`; }).join('') || '<div class="card empty">ยังไม่มีประวัติการชำระ</div>'}</div>`;
}

const VIEW_FN = { overview: vOverview, debts: vDebts, calendar: vCalendar, plan: vPlan, history: vHistory };

// ---------- shell ----------
let first = true;
function render(scrollTop = false) {
  if (!VIEW_FN[UI.view]) UI.view = 'overview';
  document.body.dataset.view = UI.view;
  $('#main').innerHTML = VIEW_FN[UI.view]();
  $('#tabs').innerHTML = VIEWS.map(v => `<a href="#${v.id}" class="${v.id === UI.view ? 'on' : ''}">${icon(v.i)}<span>${v.n}</span></a>`).join('');
  $('#sidenav').innerHTML = VIEWS.map(v => `<a href="#${v.id}" class="${v.id === UI.view ? 'on' : ''}">${icon(v.i)}<span>${v.side}</span></a>`).join('');
  const n = alerts().length;
  document.querySelectorAll('#badge,.bdg').forEach(b => { b.hidden = !n; b.textContent = n; });
  animateNums($('#main'), first);
  if (UI.view === 'overview') {
    const segs = [...document.querySelectorAll('.donut circle[data-l]')], C = 2 * Math.PI * 46;
    const set = e => segs.forEach(c => { c.setAttribute('stroke-dasharray', `${(+c.dataset.l * e).toFixed(2)} ${C}`); c.setAttribute('stroke-dashoffset', (-c.dataset.s * e).toFixed(2)); });
    if (first) tween(1300, set); else set(1);
  }
  if (UI.view === 'plan') drawChart();
  if (scrollTop) scrollTo(0, 0);
  first = false; snap();
}
function go(v) { if (location.hash.slice(1) !== v) location.hash = v; else { UI.view = v; render(true); } }
addEventListener('hashchange', () => { const v = location.hash.slice(1); UI.view = VIEW_FN[v] ? v : 'overview'; closeSheet(true); document.querySelectorAll('.toast').forEach(t => t.remove()); render(true); });

// ---------- sheets ----------
const DESK = () => matchMedia('(min-width:980px)').matches;
function openSheet(html, onOpen) {
  closeSheet(true);
  document.querySelectorAll('.toast').forEach(t => t.remove());
  const layer = $('#layer');
  layer.innerHTML = `<div class="back" data-act="close"></div><div class="sheet" role="dialog" aria-modal="true"><div class="grab"></div>${html}</div>`;
  const back = layer.firstElementChild, sh = layer.lastElementChild, desk = DESK();
  const set = e => { back.style.opacity = e; sh.style.transform = desk ? `translate(-50%, calc(-50% + ${(1 - e) * 26}px))` : `translateY(${(1 - e) * 104}%)`; if (desk) sh.style.opacity = e; };
  set(0); tween(desk ? 220 : 340, set);
  document.body.style.overflow = 'hidden';
  if (onOpen) onOpen(sh);
}
function closeSheet(now) {
  const layer = $('#layer'); const sh = layer.querySelector('.sheet'), back = layer.querySelector('.back');
  document.body.style.overflow = '';
  if (!sh) return;
  if (now) { layer.innerHTML = ''; return; }
  const desk = DESK();
  sh.classList.add('closing');
  tween(desk ? 180 : 260, e => { back.style.opacity = 1 - e; sh.style.transform = desk ? `translate(-50%, calc(-50% + ${e * 26}px))` : `translateY(${e * 104}%)`; if (desk) sh.style.opacity = 1 - e; }, () => { if (layer.contains(sh)) layer.innerHTML = ''; }, t => t * t);
}
const sheetHead = (title, sub = '') => `<div class="sh-h"><div><h2 style="font-size:20px">${title}</h2>${sub ? `<div class="small" style="margin-top:2px">${sub}</div>` : ''}</div><button class="x" data-act="close" type="button" aria-label="ปิด">${icon('x')}</button></div>`;

function sheetQuick() {
  openSheet(`${sheetHead('เพิ่มรายการ')}<div class="grid"><button class="btn wide" data-act="pay" type="button">${icon('wallet')}บันทึกการชำระ</button><button class="btn wide ghost" data-act="add" type="button">${icon('plus')}เพิ่มรายการหนี้</button></div>`);
}
function sheetAlerts() {
  const A = alerts();
  openSheet(`${sheetHead('การแจ้งเตือน', 'รายการที่ครบกำหนดหรือจะครบกำหนดภายใน 7 วัน (แจ้งเตือนภายในระบบ)')}<div class="list panel">${alertRows(A) || '<div class="empty">ไม่มีรายการใกล้ครบกำหนด</div>'}</div>`);
}
function sheetDetail(id) {
  const d = debtById(id); if (!d) return;
  const s = statusOf(d), p = prog(d), base = simulate({ roll: false }), po = base.payoff.find(x => x.id === id);
  const hist = S.pays.filter(x => x.debtId === id).sort(byDateDesc);
  const [py, pm] = po && po.m ? endMonth(po.m) : [0, 0];
  openSheet(`${sheetHead(esc(d.name), TYPES[d.type].n)}
    <div class="row" style="align-items:flex-end;gap:10px"><div class="grow"><div class="small">ยอดคงเหลือ</div><div class="big num" style="font-size:36px">${baht(d.balance)}</div></div><span class="chip ${s.k}">${s.t}</span></div>
    <div class="prog" style="color:var(--ink2);margin-top:10px"><span>ชำระแล้ว <span class="num">${baht(d.original - d.balance)}</span> จาก <span class="num">${baht(d.original)}</span></span><b class="num">${pct(p)}</b></div>
    <div class="bar"><i style="width:${p * 100}%"></i></div>
    <div class="res">
      <div class="stat"><span>ค่างวดต่อเดือน</span><b class="num">${baht(d.monthly)}</b></div>
      <div class="stat"><span>งวดถัดไป</span><b>${s.due ? fmtDs(s.due) : '-'}</b></div>
      <div class="stat"><span>ดอกเบี้ยต่อปี</span><b>${+d.rate ? d.rate + '%' : '0%'}</b></div>
      <div class="stat"><span>ปิดยอดโดยประมาณ</span><b>${po && po.m ? fmtM(py, pm) : '-'}</b></div>
    </div>
    <div class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));margin:16px 0 6px"><button class="btn" data-act="pay" data-id="${d.id}" type="button" ${d.balance > 0 ? '' : 'disabled'}>ชำระ</button><button class="btn ghost" data-act="edit" data-id="${d.id}" type="button">${icon('edit')}แก้ไข</button><button class="btn danger" data-act="del" data-id="${d.id}" type="button">${icon('trash')}ลบ</button></div>
    <h2 style="margin:16px 0 4px">ประวัติการชำระ</h2>
    <div class="list">${hist.map(x => payRow(x)).join('') || '<div class="empty">ยังไม่มีการบันทึก</div>'}</div>`);
}

function sheetPay(preId) {
  const act = S.debts.filter(d => d.balance > 0);
  if (!act.length) { toast('ไม่มีรายการหนี้ที่ต้องชำระ'); return; }
  const A = alerts();
  const one = !!(preId && debtById(preId) && debtById(preId).balance > 0 && act.length > 1);
  let sel = preId && debtById(preId) && debtById(preId).balance > 0 ? preId : (A[0] ? A[0].d.id : act[0].id);
  const d0 = debtById(sel);
  openSheet(`${sheetHead('บันทึกการชำระ', 'ยอดคงเหลือจะลดลงทันทีหลังบันทึก')}
    <form id="payf" novalidate>
      <div class="f"><div class="fh"><span>เลือกรายการหนี้</span>${one ? '<button class="link" type="button" id="pchg">เปลี่ยนรายการ</button>' : ''}</div><div class="pick${one ? ' one' : ''}">${act.map(d => { const s = statusOf(d); return `<label class="${d.id === sel ? 'on' : ''}"><input type="radio" name="pdebt" value="${d.id}" ${d.id === sel ? 'checked' : ''}>${typeIc(d.type)}<span class="grow"><span class="tt" style="display:block">${esc(d.name)}</span><span class="sub num">คงเหลือ ${baht(d.balance)}</span></span><span class="chip ${s.k}">${s.k === 'up' ? fmtDs(s.due) : s.t}</span></label>`; }).join('')}</div></div>
      <div class="two"><label class="f"><span>จำนวนเงิน (บาท)</span><input id="pamt" inputmode="numeric" autocomplete="off" value="${Math.min(d0.monthly, d0.balance).toLocaleString('en-US')}"></label><label class="f"><span>วันที่ชำระ</span><div class="dv"><span id="pdtxt">${fmtD(TODAY)}</span>${icon('cal')}<input id="pdate" type="date" value="${TODAY}" max="2030-12-31" aria-label="วันที่ชำระ"></div></label></div>
      <label class="f"><span>หมายเหตุ (ไม่บังคับ)</span><input id="pnote" autocomplete="off" placeholder="เช่น โอนผ่านแอปธนาคาร"></label>
      <div class="after"><span>ยอดคงเหลือหลังชำระ</span><b class="num" id="pafter">-</b></div>
      <div class="err" id="perr"></div>
      <button class="btn wide" type="submit" id="psave">${icon('check')}บันทึกการชำระ</button>
    </form>`, sh => {
    const f = sh.querySelector('#payf'), amt = sh.querySelector('#pamt');
    const cur = () => debtById(f.querySelector('input[name=pdebt]:checked').value);
    const upd = () => { const d = cur(); $('#pafter').textContent = baht(Math.max(0, d.balance - toNum(amt.value))); };
    f.addEventListener('change', e => {
      if (e.target.name !== 'pdebt') return;
      f.querySelectorAll('.pick label').forEach(l => l.classList.toggle('on', l.contains(e.target)));
      const d = cur(); amt.value = Math.min(d.monthly, d.balance).toLocaleString('en-US'); upd();
    });
    amt.addEventListener('input', () => { fmtInput(amt); upd(); });
    const chg = sh.querySelector('#pchg');
    if (chg) chg.addEventListener('click', () => { sh.querySelector('.pick').classList.remove('one'); chg.remove(); });
    const dt = sh.querySelector('#pdate');
    dt.addEventListener('change', () => { sh.querySelector('#pdtxt').textContent = /^\d{4}-\d{2}-\d{2}$/.test(dt.value) ? fmtD(dt.value) : 'เลือกวันที่'; });
    dt.addEventListener('click', () => { try { dt.showPicker(); } catch (err) { /* picker unavailable */ } });
    upd();
    f.addEventListener('submit', e => {
      e.preventDefault();
      const d = cur(), a = toNum(amt.value), date = sh.querySelector('#pdate').value, err = sh.querySelector('#perr');
      if (!(a > 0)) { err.textContent = 'กรุณากรอกจำนวนเงินที่มากกว่า 0'; amt.focus(); return; }
      if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) { err.textContent = 'กรุณาเลือกวันที่ชำระ'; return; }
      const paid = Math.min(a, d.balance);
      const p = { id: 'p' + (++S.seq), debtId: d.id, amount: paid, date, note: sh.querySelector('#pnote').value.trim().slice(0, 80) };
      S.pays.push(p); d.balance = Math.max(0, d.balance - paid); save();
      closeSheet(); render();
      toast(paid < a ? `บันทึก ${baht(paid)} (เท่ายอดคงเหลือ)` : `บันทึกการชำระ ${baht(paid)} แล้ว`, () => { S.pays = S.pays.filter(x => x.id !== p.id); d.balance += paid; save(); render(); });
    });
  });
}

function fmtInput(el) {
  const atEnd = el.selectionStart === el.value.length;
  const raw = el.value.replace(/[^0-9]/g, '').replace(/^0+(?=\d)/, '');
  const v = raw ? (+raw).toLocaleString('en-US') : '';
  if (atEnd || el.value === '') el.value = v;
}
function sheetDebt(id) {
  const ed = id ? debtById(id) : null;
  const d = ed || { name: '', type: 'card', original: '', balance: '', monthly: '', rate: '', mode: 'reduce', dueDay: 1 };
  const nf = v => (v === '' ? '' : (+v).toLocaleString('en-US'));
  openSheet(`${sheetHead(ed ? 'แก้ไขรายการหนี้' : 'เพิ่มรายการหนี้', 'กรอกข้อมูลตามสัญญาหรือใบแจ้งยอด')}
    <form id="debtf" novalidate>
      <label class="f"><span>ชื่อรายการหนี้</span><input id="dname" autocomplete="off" maxlength="40" placeholder="เช่น บัตรเครดิต, ผ่อนรถยนต์" value="${esc(d.name)}"></label>
      <div class="f"><span>ประเภทหนี้</span><div class="types">${TYPE_ORDER.map(t => `<label class="${d.type === t ? 'on' : ''}"><input type="radio" name="dtype" value="${t}" ${d.type === t ? 'checked' : ''}>${typeIc(t)}${TYPES[t].n}</label>`).join('')}</div></div>
      <div class="two"><label class="f"><span>ยอดหนี้ตั้งต้น (บาท)</span><input id="dorig" inputmode="numeric" autocomplete="off" value="${nf(d.original)}" placeholder="0"></label><label class="f"><span>ยอดคงเหลือปัจจุบัน</span><input id="dbal" inputmode="numeric" autocomplete="off" value="${nf(d.balance)}" placeholder="0"></label></div>
      <div class="two"><label class="f"><span>ค่างวดต่อเดือน (บาท)</span><input id="dmon" inputmode="numeric" autocomplete="off" value="${nf(d.monthly)}" placeholder="0"></label><label class="f"><span>ครบกำหนดทุกวันที่</span><select id="dday">${Array.from({ length: 31 }, (_, i) => `<option value="${i + 1}" ${+d.dueDay === i + 1 ? 'selected' : ''}>${i + 1}</option>`).join('')}</select></label></div>
      <div class="two"><label class="f"><span>ดอกเบี้ยต่อปี (%)</span><input id="drate" inputmode="decimal" autocomplete="off" value="${d.rate === '' ? '' : d.rate}" placeholder="0"></label><label class="f"><span>วิธีคิดดอกเบี้ย</span><select id="dmode"><option value="reduce" ${d.mode === 'reduce' ? 'selected' : ''}>ลดต้นลดดอก</option><option value="flat" ${d.mode === 'flat' ? 'selected' : ''}>คงที่ / ไม่มีดอกเบี้ย</option></select></label></div>
      <div class="err" id="derr"></div>
      <button class="btn wide" type="submit" id="dsave">${icon('check')}${ed ? 'บันทึกการแก้ไข' : 'บันทึกรายการหนี้'}</button>
    </form>`, sh => {
    const f = sh.querySelector('#debtf');
    ['#dorig', '#dbal', '#dmon'].forEach(s => sh.querySelector(s).addEventListener('input', e => fmtInput(e.target)));
    f.addEventListener('change', e => {
      if (e.target.name !== 'dtype') return;
      f.querySelectorAll('.types label').forEach(l => l.classList.toggle('on', l.contains(e.target)));
      sh.querySelector('#dmode').value = TYPES[e.target.value].mode;
    });
    f.addEventListener('submit', e => {
      e.preventDefault();
      const err = sh.querySelector('#derr'), g = s => sh.querySelector(s).value;
      const v = { name: g('#dname').trim(), type: f.querySelector('input[name=dtype]:checked').value, original: toNum(g('#dorig')), balance: toNum(g('#dbal')), monthly: toNum(g('#dmon')), dueDay: +g('#dday'), rate: Math.min(100, toNum(g('#drate'))), mode: g('#dmode') };
      if (!v.name) { err.textContent = 'กรุณาตั้งชื่อรายการหนี้'; sh.querySelector('#dname').focus(); return; }
      if (!(v.original > 0)) { err.textContent = 'กรุณากรอกยอดหนี้ตั้งต้น'; return; }
      if (g('#dbal').trim() === '') v.balance = v.original;
      if (v.balance > v.original) { err.textContent = 'ยอดคงเหลือต้องไม่เกินยอดหนี้ตั้งต้น'; return; }
      if (!(v.monthly > 0)) { err.textContent = 'กรุณากรอกค่างวดต่อเดือน'; return; }
      if (ed) { Object.assign(ed, v); save(); closeSheet(); render(); toast('บันทึกการแก้ไขแล้ว'); return; }
      const nd = { id: 'd' + (++S.seq), ...v };
      S.debts.unshift(nd); save();
      UI.flash = nd.id; closeSheet(); render();
      const el = document.querySelector(`[data-id="${nd.id}"].debt`);
      if (el) setTimeout(() => { el.classList.remove('flash'); }, 1800);
      UI.flash = null;
      toast(`เพิ่ม “${nd.name}” แล้ว`, () => { S.debts = S.debts.filter(x => x.id !== nd.id); save(); render(); });
    });
  });
}
function sheetConfirm(title, text, okLabel, onOk) {
  openSheet(`${sheetHead(title)}<p class="muted" style="margin-bottom:18px">${text}</p><div class="two"><button class="btn ghost" data-act="close" type="button">ยกเลิก</button><button class="btn danger" id="okbtn" type="button">${okLabel}</button></div>`, sh => { sh.querySelector('#okbtn').addEventListener('click', onOk); });
}
function delDebt(id) {
  const d = debtById(id); if (!d) return;
  sheetConfirm('ลบรายการหนี้นี้?', `“${esc(d.name)}” และประวัติการชำระของรายการนี้จะถูกลบออกจากเดโม`, 'ลบรายการ', () => {
    const i = S.debts.indexOf(d), pays = S.pays.filter(p => p.debtId === id);
    S.debts.splice(i, 1); S.pays = S.pays.filter(p => p.debtId !== id); save(); closeSheet(); render();
    toast(`ลบ “${d.name}” แล้ว`, () => { S.debts.splice(i, 0, d); S.pays.push(...pays); save(); render(); });
  });
}
function delPay(id) {
  const p = S.pays.find(x => x.id === id); if (!p) return;
  const d = debtById(p.debtId);
  S.pays = S.pays.filter(x => x.id !== id); if (d) d.balance = Math.min(d.original, d.balance + p.amount); save(); render();
  toast('ลบรายการชำระแล้ว', () => { S.pays.push(p); if (d) d.balance = Math.max(0, d.balance - p.amount); save(); render(); });
}

// ---------- toast + touch indicator ----------
function toast(msg, undo) {
  const el = document.createElement('div'); el.className = 'toast';
  el.innerHTML = `<span class="ok">${icon('check')}</span><span>${esc(msg)}</span>${undo ? '<button type="button">เลิกทำ</button>' : ''}`;
  $('#toasts').appendChild(el);
  tween(260, e => { el.style.opacity = e; el.style.transform = `translateY(${(1 - e) * 18}px)`; });
  let gone = false;
  const kill = () => { if (gone) return; gone = true; tween(240, e => { el.style.opacity = 1 - e; }, () => el.remove()); };
  if (undo) el.querySelector('button').addEventListener('click', () => { undo(); kill(); });
  setTimeout(kill, 4200);
}
let tEl = null;
function tDown(e) { if (tEl) tEl.remove(); const el = tEl = document.createElement('div'); el.className = 'touch'; document.body.appendChild(el); tMove(e); tween(130, k => { el.style.transform = `scale(${0.55 + 0.45 * k})`; el.style.opacity = String(0.3 + 0.7 * k); }); }
function tMove(e) { if (tEl) { tEl.style.left = e.clientX + 'px'; tEl.style.top = e.clientY + 'px'; } }
function tUp() { const el = tEl; tEl = null; if (!el) return; tween(420, k => { el.style.transform = `scale(${1 + 0.4 * k})`; el.style.opacity = String(1 - k); }, () => el.remove(), t => t); }
if (REC || qs.has('touch')) { addEventListener('pointerdown', tDown, true); addEventListener('pointermove', tMove, true); addEventListener('pointerup', tUp, true); }

// ---------- events ----------
document.addEventListener('click', e => {
  const a = e.target.closest('[data-act],[data-go]'); if (!a) return;
  if (a.dataset.go) { go(a.dataset.go); return; }
  const id = a.dataset.id, v = a.dataset.v;
  switch (a.dataset.act) {
    case 'pay': sheetPay(id); break;
    case 'detail': sheetDetail(id); break;
    case 'add': sheetDebt(); break;
    case 'edit': sheetDebt(id); break;
    case 'del': delDebt(id); break;
    case 'quick': sheetQuick(); break;
    case 'alerts': sheetAlerts(); break;
    case 'close': closeSheet(); break;
    case 'reset': sheetConfirm('รีเซ็ตข้อมูลจำลอง?', 'ข้อมูลทั้งหมดจะกลับเป็นข้อมูลตัวอย่างเริ่มต้นของเดโม', 'รีเซ็ต', () => { S = seed('full'); save(); closeSheet(); for (const k in shown) delete shown[k]; first = true; render(true); toast('รีเซ็ตข้อมูลจำลองแล้ว'); }); break;
    case 'ftype': UI.type = v; render(); break;
    case 'calm': UI.cal = addM(UI.cal[0], UI.cal[1], +v); UI.sel = UI.cal[0] === TY && UI.cal[1] === TM ? TD : 1; render(); break;
    case 'day': UI.sel = +v; render(); break;
    case 'strat': UI.strat = v; updatePlan(); break;
    case 'hf': UI.hf = v; render(); break;
    case 'delpay': delPay(id); break;
  }
});
document.addEventListener('input', e => {
  if (e.target.id === 'q') { UI.q = e.target.value; $('#dlist').innerHTML = debtList(); animateNums($('#dlist'), false); snap(); }
  if (e.target.id === 'extra') { UI.extra = +e.target.value; updatePlan(); }
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeSheet(); });

// ---------- boot ----------
function snap() { /* state for live reloads lives in the closure registered below */ }
const hot = window.claude && window.claude.hot;
if (hot && hot.snapshot && !REC) hot.snapshot(() => ({ S, UI: { view: UI.view, q: UI.q, type: UI.type, cal: UI.cal, sel: UI.sel, strat: UI.strat, extra: UI.extra, hf: UI.hf } }));
function start(data) {
  S = (!REC && data && data.S && Array.isArray(data.S.debts)) ? data.S : (load() || seed(REC ? 'rec' : 'full'));
  if (!REC && data && data.UI) Object.assign(UI, data.UI);
  const v = location.hash.slice(1); if (VIEW_FN[v]) UI.view = v;
  render(true);
}
window.__demo = {
  scroll(y, ms = 600) { const y0 = scrollY; tween(ms, e => scrollTo(0, y0 + (y - y0) * e), null, easeIO); },
  scrollEl(sel, y, ms = 400) { const el = document.querySelector(sel); if (!el) return; const y0 = el.scrollTop; tween(ms, e => { el.scrollTop = y0 + (y - y0) * e; }, null, easeIO); },
  touch(x, y, hold = 130) { tDown({ clientX: x, clientY: y }); setTimeout(tUp, hold); },
  set(st) { S = st; for (const k in shown) delete shown[k]; first = true; render(true); },
  state: () => S,
};
if (hot && hot.ready && !REC) hot.ready(start); else start((hot && hot.data) || {});
}
