// ---------- UI: subtitles, titles, typography, simulated dashboard, phone chat, sheets, notifications, comment box ----------
const SAFE = { cx: 510, maxw: 840, top: 170, bottom: 1500, railX: 950 };
// source-time -> output-time inside a part (for word timings found in the raw voice file)
const st = (id, srcT) => P(id).t0 + (srcT - P(id).src[0]);

// ---- subtitle cues (text follows the voice; '|' = line break; [..] = keyword) ----
const CUES = (() => {
  const c = (a, b, s, kw) => ({ a, b, s, kw });
  const n19s = st('N19', 71.16);
  return [
    c(P('S1').t0, P('S1').t1 + 0.12, 'ของขวัญถึงไหนแล้ว!?'),
    c(P('S2').t0, P('S2').t1 + 0.12, 'คืนนี้จะ[ส่งทันไหม!?]', [[st('S2', 5.54), st('S2', 6.45)]]),
    c(P('E1').t0, P('E1').t1 + 0.12, 'ผมส่งใน LINE แล้วครับ!'),
    c(P('E2').t0, P('E2').t1 + 0.12, 'ผมรออนุมัติอยู่ครับ!'),
    c(P('E3a').t0, P('E3b').t1 + 0.15, 'อ้าว... นึกว่าอีกทีมทำ!'),
    c(P('S3a').t0, P('S3b').t0 - 0.06, 'โอ๊ย...'),
    c(P('S3b').t0, P('S3b').t1 + 0.15, 'คริสต์มาสปีนี้จะรอดไหมเนี่ย!'),
    c(P('N1').t0, P('N1').t1 + 0.12, 'ขนาดซานต้ายังต้องปวดหัว|กับการ[ตามงาน]', [[st('N1', 26.40), st('N1', 27.12)]]),
    c(P('N2').t0, P('N2').t1 + 0.15, 'แล้วบริษัทของคุณล่ะครับ?'),
    c(P('N3').t0, P('N3').t1 + 0.1, '[งานตกหล่น]', [[P('N3').t0, P('N3').t1]]),
    c(P('N4').t0, P('N4').t1 + 0.1, 'ไม่รู้ว่าใครรับผิดชอบ'),
    c(P('N5').t0, P('N5').t1 + 0.1, 'ไม่รู้ว่างานถึงไหนแล้ว'),
    c(P('N6').t0, P('N6').t1 + 0.2, 'แถมยังต้องเสียเวลา|[ตามงาน]ทุกวัน', [[st('N6', 35.36), st('N6', 35.86)]]),
    c(P('N7').t0, P('N7').t1 + 0.25, 'แต่ถ้าเรามีระบบติดตามงาน...'),
    c(P('N8').t0, P('N8').t1 + 0.15, 'ที่เปิดขึ้นมาแล้วรู้ทันทีว่า'),
    c(P('N9').t0, P('N9').t1 + 0.15, 'ใครทำอะไร'),
    c(P('N10').t0, P('N10').t1 + 0.15, 'งานอยู่สถานะไหน'),
    c(P('N11').t0, P('N11').t1 + 0.15, 'และต้องเสร็จเมื่อไหร่'),
    c(P('N12').t0, P('N12').t1 + 0.25, 'การทำงานก็จะง่ายขึ้นครับ'),
    c(P('S4a').t0, P('S4a').t1 + 0.1, 'โฮ่ โฮ่ โฮ่!'),
    c(P('S4b').t0, P('S4b').t1 + 0.2, 'รู้งี้ใช้ระบบตั้งนานแล้ว!'),
    c(P('N13').t0, P('N13').t1 + 0.2, 'และคริสต์มาสปีนี้...'),
    c(P('N14').t0, P('N14').t1 + 0.2, 'ผมมีของขวัญมาฝากทุกคนครับ'),
    c(P('N15').t0, P('N15').t1 + 0.15, '[แจกฟรี!]', [[P('N15').t0, P('N15').t1]]),
    c(P('N16').t0, P('N16').t1 + 0.2, 'ระบบติดตามงาน|[Task Management] System', [[st('N16', 64.16), st('N16', 65.0)]]),
    c(P('N17').t0, P('N17').t1 + 0.1, 'ให้ปีใหม่ของคุณ'),
    c(P('N18').t0, P('N18').t1 + 0.2, 'เริ่มต้นด้วยการทำงาน|ที่เป็นระบบมากกว่าเดิม'),
    c(P('N19').t0, n19s, 'ใครอยากได้ระบบนี้'),
    c(n19s, P('N19').t1 + 0.2, 'พิมพ์คำว่า [Merry Christmas]|ไว้ในคอมเมนต์ได้เลยครับ!', [[st('N19', 71.70), st('N19', 72.58)]]),
    c(P('N20').t0, P('N20').t1 + 0.3, '[Merry Christmas]|และสวัสดีปีใหม่ครับ!', [[P('N20').t0, st('N20', 75.90)]]),
  ];
})();
// parse "[kw]" segments of one line -> [{s, kw}]
function parseLine(s) { const out = []; let buf = '', kw = false; for (const ch of s) { if (ch === '[') { if (buf) out.push({ s: buf, kw }); buf = ''; kw = true; } else if (ch === ']') { out.push({ s: buf, kw }); buf = ''; kw = false; } else buf += ch; } if (buf) out.push({ s: buf, kw }); return out; }
function subs(g, t, o = {}) {
  const cue = CUES.find(c => t >= c.a && t < c.b); if (!cue) return;
  const lines = cue.s.split('|'); const sz = o.size || 64; const lh = sz * 1.42;
  const kwOn = cue.kw ? cue.kw.some(([a, b]) => t >= a - 0.05 && t <= b + 0.25) : false;
  const pop = cue.kw ? Math.max(...cue.kw.map(([a]) => t >= a ? Math.exp(-(t - a) * 7) * Math.sin(clamp((t - a) / 0.25) * PI) : 0)) : 0;
  const appear = outBack(seg(t, cue.a, cue.a + 0.16));
  const fade = 1 - seg(t, cue.b - 0.08, cue.b);
  const baseY = (o.y || 1428) - (lines.length - 1) * lh;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalAlpha = fade;
  lines.forEach((ln, li) => {
    const parts = parseLine(ln.replace(/ /g, '  ')); g.font = font(sz, 800);
    let wsum = parts.reduce((s, p) => s + g.measureText(p.s).width, 0);
    const k = Math.min(1, SAFE.maxw / wsum);
    const y = baseY + li * lh;
    g.save(); g.translate(SAFE.cx, y); const sc = (0.85 + 0.15 * appear) * k; g.scale(sc, sc);
    if (o.backing !== false) { const pw = wsum + sz * 0.9, ph = sz * 1.32; g.fillStyle = 'rgba(14,8,18,0.40)'; rr(g, -pw / 2, -sz * 1.0, pw, ph, ph / 2); g.fill(); }
    let x = -wsum / 2;
    for (const p of parts) {
      const w = g.measureText(p.s).width;
      g.save(); g.translate(x + w / 2, 0);
      if (p.kw) { const s2 = 1 + pop * 0.14; g.scale(s2, s2); }
      g.lineJoin = 'round'; g.textAlign = 'center';
      g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 16; g.shadowOffsetY = 5;
      g.strokeStyle = '#120A0A'; g.lineWidth = sz * 0.2; g.strokeText(p.s, 0, 0); g.shadowColor = 'transparent';
      if (p.kw) { g.fillStyle = lg(g, 0, -sz * 0.8, 0, sz * 0.15, [[0, '#FFF3B0'], [0.55, kwOn ? '#FFD23F' : '#FFE070'], [1, '#F2A900']]); }
      else g.fillStyle = '#FFFFFF';
      g.fillText(p.s, 0, 0);
      g.restore();
      x += w;
    }
    g.restore();
  });
  g.restore();
}

// ---- generic big title helpers ----
function bigTitle(g, s, x, y, o = {}) {
  const sz = o.size || 150; g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot); const sc = o.scale ?? 1; g.scale(sc, sc);
  g.globalAlpha *= o.alpha ?? 1;
  g.font = font(sz, o.weight || 400, o.fam || 'Bebas'); g.textAlign = 'center'; g.textBaseline = 'alphabetic'; if (o.ls) g.letterSpacing = o.ls + 'px';
  let k = 1; const m = g.measureText(s).width; if (o.maxw && m > o.maxw) { k = o.maxw / m; g.scale(k, k); }
  if (o.glow) { g.shadowColor = o.glow; g.shadowBlur = o.glowBlur || 40; }
  g.lineJoin = 'round'; g.strokeStyle = o.stroke || '#2A0508'; g.lineWidth = o.sw ?? sz * 0.1; if (g.lineWidth > 0) g.strokeText(s, 0, 0);
  g.shadowColor = 'transparent';
  g.fillStyle = o.fill || lg(g, 0, -sz * 0.8, 0, sz * 0.1, o.grad || [[0, '#FFF6D2'], [0.45, '#FFD45A'], [0.55, '#E9A21C'], [1, '#FFE58A']]);
  g.fillText(s, 0, 0);
  if (o.shine !== undefined) {   // moving shine band clipped to text
    g.save(); g.globalCompositeOperation = 'source-atop'; const sx = lerp(-m * 0.8, m * 0.8, o.shine);
    g.fillStyle = lg(g, sx - 90, 0, sx + 90, 0, [[0, 'rgba(255,255,255,0)'], [0.5, 'rgba(255,255,255,0.85)'], [1, 'rgba(255,255,255,0)']]); g.fillRect(-m, -sz, 2 * m, sz * 1.3); g.restore();
  }
  g.restore();
}
// light rays burst behind reveals
function rays(g, x, y, r, n, a, rot, col = '#FFD978') {
  if (a <= 0.01) return; g.save(); g.translate(x, y); g.rotate(rot); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) { const an = i / n * TAU; const w = 0.06 + 0.05 * hash(i); g.fillStyle = rg(g, 0, 0, 0, r, [[0, rgba(col, a * 0.55)], [1, rgba(col, 0)]]); g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, r * (0.7 + 0.3 * hash(i + 7)), an - w, an + w); g.closePath(); g.fill(); }
  g.restore();
}
// confetti burst from (x,y) at time t0 (pure function of t)
function confetti(g, t, t0, x, y, n, spread = 900, seed = 0, cols) {
  const u = t - t0; if (u < 0 || u > 3.2) return; cols = cols || [COL.red2, COL.gold, COL.green2, '#FFFFFF', '#6FC3FF'];
  g.save();
  for (let i = 0; i < n; i++) {
    const an = -PI / 2 + (hash2(seed, i) - 0.5) * PI * 1.6, v = spread * (0.45 + 0.75 * hash2(i, seed + 1));
    const px = x + Math.cos(an) * v * (1 - Math.exp(-u * 2.2)) / 1.1 + Math.sin(u * 3 + i) * 20, py = y + Math.sin(an) * v * (1 - Math.exp(-u * 2.2)) / 1.1 + u * u * 260;
    const a = 1 - seg(u, 2.2, 3.2); g.globalAlpha = a; g.fillStyle = cols[i % cols.length];
    g.save(); g.translate(px, py); g.rotate(u * (4 + hash(i) * 8) + i); g.scale(1, Math.cos(u * 9 + i)); g.fillRect(-9, -5, 18, 10); g.restore();
  }
  g.restore();
}

// ---- problem typography stickers (scene 2) ----
function sticker(g, kind, s, x, y, rot, sc, a) {
  if (a <= 0.01 || sc <= 0.01) return;
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc); g.globalAlpha *= a;
  g.font = font(kind === 'stamp' ? 84 : 66, 900); const w = g.measureText(s).width + 130, h = kind === 'stamp' ? 140 : 120;
  g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 26; g.shadowOffsetY = 12;
  if (kind === 'stamp') { g.fillStyle = lg(g, 0, -h / 2, 0, h / 2, [[0, '#E8263F'], [1, '#9A0B1E']]); rr(g, -w / 2, -h / 2, w, h, 22); g.fill(); g.shadowColor = 'transparent'; g.strokeStyle = 'rgba(255,255,255,0.85)'; g.lineWidth = 6; rr(g, -w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 14); g.stroke(); }
  else if (kind === 'note') { g.fillStyle = lg(g, 0, -h / 2, 0, h / 2, [[0, '#FFF1A6'], [1, '#F6D55C']]); g.fillRect(-w / 2, -h / 2, w, h); g.shadowColor = 'transparent'; g.fillStyle = 'rgba(0,0,0,0.08)'; g.fillRect(-w / 2, -h / 2, w, 18); }
  else { g.fillStyle = lg(g, 0, -h / 2, 0, h / 2, [[0, '#FFFFFF'], [1, '#E4E8F0']]); rr(g, -w / 2, -h / 2, w, h, 60); g.fill(); g.shadowColor = 'transparent'; }
  // icon circle
  const ix = -w / 2 + 62; g.fillStyle = kind === 'stamp' ? '#FFFFFF' : (kind === 'note' ? '#2A1A0A' : '#E8263F'); circ(g, ix, 0, 34); g.fill();
  g.fillStyle = kind === 'stamp' ? '#C8102E' : (kind === 'note' ? '#FFE58A' : '#FFFFFF'); g.font = font(48, 900); g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillText(kind === 'note' ? '?' : '!', ix, 3);
  g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = font(kind === 'stamp' ? 84 : 66, 900);
  g.fillStyle = kind === 'stamp' ? '#FFFFFF' : '#1B1420'; g.fillText(s, ix + 50, 6);
  g.restore();
}

// ---- notification popup ----
function notif(g, x, y, s, sub, sc, a, col = '#E8263F') {
  if (a <= 0.01) return; g.save(); g.translate(x, y); g.scale(sc, sc); g.globalAlpha *= a;
  g.font = font(38, 700); const w = Math.max(430, g.measureText(s).width + 150);
  g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 24; g.shadowOffsetY = 10;
  g.fillStyle = 'rgba(252,252,255,0.97)'; rr(g, -w / 2, -58, w, 116, 30); g.fill(); g.shadowColor = 'transparent';
  g.fillStyle = col; rr(g, -w / 2 + 22, -36, 72, 72, 20); g.fill();
  g.fillStyle = '#FFFFFF'; g.font = font(44, 900); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('!', -w / 2 + 58, 2);
  g.textAlign = 'left'; g.fillStyle = '#16121C'; g.font = font(38, 700); g.fillText(s, -w / 2 + 112, -12);
  g.fillStyle = '#6B6575'; g.font = font(28, 500); g.fillText(sub, -w / 2 + 112, 26);
  g.fillStyle = '#E8263F'; circ(g, w / 2 - 6, -52, 22); g.fill(); g.fillStyle = '#fff'; g.font = font(24, 800); g.textAlign = 'center'; g.fillText(String(1 + Math.floor(hash(x + y) * 9)), w / 2 - 6, -50);
  g.restore();
}

// ---- phone with a generic chat (no real-app branding) ----
function phoneChat(g, x, y, s, t, o = {}) {
  g.save(); g.translate(x, y); g.scale(s, s); g.rotate(o.rot || 0);
  g.fillStyle = '#16161C'; rr(g, -130, -250, 260, 500, 40); g.fill();
  g.fillStyle = '#F3F5F8'; rr(g, -116, -234, 232, 468, 30); g.fill();
  g.save(); rr(g, -116, -234, 232, 468, 30); g.clip();
  g.fillStyle = '#1E7A5A'; g.fillRect(-116, -234, 232, 70);
  g.fillStyle = '#FFFFFF'; g.font = font(22, 700); g.textAlign = 'left'; g.fillText('แชทกลุ่ม: ทีมห่อของ', -98, -192);
  g.fillStyle = '#E8263F'; rr(g, 52, -214, 52, 30, 15); g.fill(); g.fillStyle = '#fff'; g.font = font(18, 800); g.textAlign = 'center'; g.fillText('99+', 78, -193);
  const msgs = o.msgs || ['ส่งไฟล์แล้วนะ', 'ไฟล์ไหน?', 'อันล่าสุด', 'final_v7?', 'ใครทำต่อ??', 'ส่งแล้วจ้า ✓✓'];
  const scroll = (o.scroll ?? t * 90) % 260;
  msgs.forEach((m, i) => { const mine = i % 2 === 1; const yy = -140 + i * 74 - scroll + 0; if (yy < -170 || yy > 230) return;
    g.font = font(22, 600); const w = g.measureText(m).width + 34; const bx = mine ? 100 - w : -100;
    g.fillStyle = mine ? '#2FBF84' : '#FFFFFF'; rr(g, bx, yy - 22, w, 46, 18); g.fill();
    g.fillStyle = mine ? '#FFFFFF' : '#222'; g.textAlign = 'left'; g.fillText(m, bx + 17, yy + 9); });
  g.restore();
  g.fillStyle = '#000'; rr(g, -40, -244, 80, 14, 7); g.fill();
  g.restore();
}

// ---- spreadsheet window (generic) ----
function sheetWin(g, x, y, w, h, title, sc, a, seed) {
  if (a <= 0.01) return; g.save(); g.translate(x, y); g.scale(sc, sc); g.globalAlpha *= a;
  g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 30; g.shadowOffsetY = 12;
  g.fillStyle = '#FFFFFF'; rr(g, -w / 2, -h / 2, w, h, 14); g.fill(); g.shadowColor = 'transparent';
  g.fillStyle = '#217A4E'; rr(g, -w / 2, -h / 2, w, 54, 14); g.fill(); g.fillRect(-w / 2, -h / 2 + 30, w, 24);
  g.fillStyle = '#FFFFFF'; g.font = font(26, 700); g.textAlign = 'left'; g.fillText(title, -w / 2 + 20, -h / 2 + 36);
  g.strokeStyle = '#D5DCE4'; g.lineWidth = 2;
  for (let r = 0; r < 12; r++) { const yy = -h / 2 + 70 + r * 32; if (yy > h / 2 - 10) break; g.beginPath(); g.moveTo(-w / 2 + 10, yy); g.lineTo(w / 2 - 10, yy); g.stroke();
    for (let cI = 0; cI < 5; cI++) { const xx = -w / 2 + 20 + cI * (w - 40) / 5; g.fillStyle = r === 0 ? '#C9E8D6' : `rgba(60,60,70,${0.25 + 0.3 * hash2(seed + r, cI)})`; g.fillRect(xx, yy + 8, (w - 60) / 5 * (r === 0 ? 0.9 : 0.3 + 0.6 * hash2(cI, seed + r)), 14); } }
  g.restore();
}

// ---- simulated task dashboard (shows only: summary, owner, status, priority, due date, progress) ----
const TASKS = [
  { n: 'ห่อของขวัญโซน A', who: 'elf1', nm: 'ปิ๊ป', st: 2, pr: 0, due: '24 ธ.ค. 18:00', p: 100 },
  { n: 'ตรวจรายชื่อเด็กดี', who: 'elf2', nm: 'โบ้', st: 1, pr: 0, due: '24 ธ.ค. 20:00', p: 70 },
  { n: 'โหลดของขึ้นรถเลื่อน', who: 'elf3', nm: 'ตุ้ย', st: 1, pr: 1, due: '24 ธ.ค. 22:00', p: 45 },
  { n: 'เช็กเส้นทางบิน', who: 'santa', nm: 'ซานต้า', st: 0, pr: 1, due: '24 ธ.ค. 23:00', p: 0 },
];
const STATUS = [['ยังไม่เริ่ม', '#8A93A6'], ['กำลังทำ', '#F2A33A'], ['เสร็จแล้ว', '#22B573']];
const PRIO = [['สูง', '#E8263F'], ['กลาง', '#F2A33A'], ['ต่ำ', '#3D8BE0']];
function avatar(g, who, x, y, r) {
  const hatC = who === 'santa' ? COL.red : (ELF[who].hat), face = who === 'santa' ? SANTA.skin : ELF_SKIN;
  g.save(); circ(g, x, y, r); g.clip(); g.fillStyle = '#E9EEF6'; g.fillRect(x - r, y - r, 2 * r, 2 * r);
  g.fillStyle = face; circ(g, x, y + r * 0.25, r * 0.62); g.fill();
  if (who === 'santa') { g.fillStyle = '#FFFFFF'; ell(g, x, y + r * 0.72, r * 0.62, r * 0.45); g.fill(); }
  g.fillStyle = hatC; g.beginPath(); g.moveTo(x - r * 0.7, y - r * 0.1); g.quadraticCurveTo(x, y - r * 1.25, x + r * 0.75, y - r * 0.1); g.fill();
  if (who !== 'santa' && ELF[who].glasses) { g.strokeStyle = '#222'; g.lineWidth = r * 0.08; circ(g, x - r * 0.22, y + r * 0.2, r * 0.17); g.stroke(); circ(g, x + r * 0.22, y + r * 0.2, r * 0.17); g.stroke(); }
  g.restore(); g.strokeStyle = '#FFFFFF'; g.lineWidth = r * 0.12; circ(g, x, y, r); g.stroke();
}
// hl: {owner, status, prio, due, prog} 0..1 highlight amounts; build: 0..1 reveal; t for anims
function dashboard(g, x, y, sc, t, o = {}) {
  const hl = o.hl || {}; const b = o.build ?? 1;
  g.save(); g.translate(x, y); g.scale(sc, sc);
  const Wd = 840, Hd = 1000;
  g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 60; g.shadowOffsetY = 24;
  g.fillStyle = lg(g, 0, -Hd / 2, 0, Hd / 2, [[0, '#FFFFFF'], [1, '#F1F4F9']]); rr(g, -Wd / 2, -Hd / 2, Wd, Hd, 40); g.fill(); g.shadowColor = 'transparent';
  // header
  g.fillStyle = lg(g, -Wd / 2, 0, Wd / 2, 0, [[0, '#0F6B4C'], [1, '#14855F']]); rr(g, -Wd / 2, -Hd / 2, Wd, 130, 40); g.fill(); g.fillRect(-Wd / 2, -Hd / 2 + 90, Wd, 40);
  g.fillStyle = '#FFFFFF'; rr(g, -Wd / 2 + 30, -Hd / 2 + 32, 66, 66, 18); g.fill();
  g.strokeStyle = '#0F6B4C'; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(-Wd / 2 + 46, -Hd / 2 + 66); g.lineTo(-Wd / 2 + 58, -Hd / 2 + 80); g.lineTo(-Wd / 2 + 82, -Hd / 2 + 50); g.stroke();
  txt(g, 'Task Management System', -Wd / 2 + 116, -Hd / 2 + 78, { size: 40, weight: 700, align: 'left', fill: '#FFFFFF' });
  // simulated badge
  g.fillStyle = 'rgba(255,255,255,0.95)'; rr(g, Wd / 2 - 176, -Hd / 2 + 38, 148, 54, 27); g.fill();
  txt(g, 'ภาพจำลอง', Wd / 2 - 102, -Hd / 2 + 75, { size: 28, weight: 800, fill: '#C8102E' });
  // summary cards (dashboard summary)
  const sums = [['งานทั้งหมด', '24', '#1B2A4A'], ['กำลังทำ', '9', '#F2A33A'], ['เสร็จแล้ว', '12', '#22B573'], ['ยังไม่เริ่ม', '3', '#8A93A6']];
  sums.forEach(([lab, v, c], i) => { const cw = 186, cx = -Wd / 2 + 24 + i * (cw + 10), cy = -Hd / 2 + 156; const a = clamp(b * 4 - i * 0.4);
    g.save(); g.globalAlpha *= a; g.fillStyle = '#FFFFFF'; g.shadowColor = 'rgba(20,40,80,0.12)'; g.shadowBlur = 16; g.shadowOffsetY = 4; rr(g, cx, cy, cw, 130, 22); g.fill(); g.shadowColor = 'transparent';
    g.fillStyle = c; rr(g, cx, cy, 10, 130, 5); g.fill();
    txt(g, lab, cx + cw / 2 + 4, cy + 44, { size: 26, weight: 600, fill: '#5B6275' });
    const vv = Math.round(+v * clamp(b * 2 - 0.2 - i * 0.1)); txt(g, String(vv), cx + cw / 2 + 4, cy + 108, { size: 58, weight: 800, fill: c });
    g.restore(); });
  // task rows
  TASKS.forEach((tk, i) => {
    const ry = -Hd / 2 + 318 + i * 164; const a = clamp(b * 3 - 0.6 - i * 0.25); if (a <= 0) return;
    g.save(); g.globalAlpha *= a; g.translate((1 - a) * 60, 0);
    g.fillStyle = '#FFFFFF'; g.shadowColor = 'rgba(20,40,80,0.10)'; g.shadowBlur = 14; g.shadowOffsetY = 4; rr(g, -Wd / 2 + 24, ry, Wd - 48, 148, 24); g.fill(); g.shadowColor = 'transparent';
    txt(g, tk.n, -Wd / 2 + 52, ry + 50, { size: 34, weight: 700, align: 'left', fill: '#16121C' });
    // owner
    const ho = hl.owner || 0; if (ho > 0) { g.fillStyle = `rgba(242,193,78,${0.35 * ho})`; rr(g, -Wd / 2 + 40, ry + 66, 250, 66, 33); g.fill(); }
    avatar(g, tk.who, -Wd / 2 + 78, ry + 99, 26 * (1 + ho * 0.15));
    txt(g, tk.nm, -Wd / 2 + 116, ry + 111, { size: 28, weight: 600, align: 'left', fill: '#3A3F4E' });
    // status chip
    const hs = hl.status || 0; const [sl, sc_] = STATUS[o.allDone ? 2 : tk.st];
    g.save(); g.translate(Wd / 2 - 130, ry + 40); g.scale(1 + hs * 0.12, 1 + hs * 0.12); g.fillStyle = sc_; rr(g, -86, -24, 172, 48, 24); g.fill(); txt(g, sl, 0, 12, { size: 26, weight: 700, fill: '#FFFFFF' }); g.restore();
    // priority tag
    const hp_ = hl.prio || 0; const [pl, pc] = PRIO[tk.pr];
    g.save(); g.translate(-Wd / 2 + 360, ry + 99); g.scale(1 + hp_ * 0.12, 1 + hp_ * 0.12); g.strokeStyle = pc; g.lineWidth = 3; rr(g, -62, -22, 124, 44, 22); g.stroke(); g.fillStyle = rgba(pc, 0.12); g.fill(); txt(g, pl, 0, 10, { size: 24, weight: 700, fill: pc }); g.restore();
    // due date
    const hd = hl.due || 0; g.save(); g.translate(-Wd / 2 + 548, ry + 99); g.scale(1 + hd * 0.1, 1 + hd * 0.1); txt(g, '📅 ' + tk.due, 0, 10, { size: 24, weight: 600, fill: hd > 0.3 ? '#C8102E' : '#5B6275' }); g.restore();
    // progress
    const hg = hl.prog || 0; const pv = o.allDone ? 100 : tk.p * clamp(0.3 + hg + (o.progAnim ?? 1) * 0.7);
    g.fillStyle = '#E7EBF2'; rr(g, Wd / 2 - 210, ry + 90, 160, 18, 9); g.fill();
    g.fillStyle = pv >= 100 ? '#22B573' : '#3D8BE0'; rr(g, Wd / 2 - 210, ry + 90, 160 * pv / 100, 18, 9); g.fill();
    txt(g, Math.round(pv) + '%', Wd / 2 - 40, ry + 108, { size: 24, weight: 700, align: 'right', fill: '#3A3F4E' });
    g.restore();
  });
  g.restore();
}
// floating label callout used while highlighting dashboard columns
function callout(g, s, x, y, a, col = '#0F6B4C') {
  if (a <= 0.01) return; g.save(); g.translate(x, y); const sc = outBack(clamp(a)); g.scale(sc, sc); g.globalAlpha *= clamp(a * 1.5);
  g.font = font(40, 800); const w = g.measureText(s).width + 60;
  g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 20; g.shadowOffsetY = 8;
  g.fillStyle = col; rr(g, -w / 2, -38, w, 76, 38); g.fill(); g.shadowColor = 'transparent';
  txt(g, s, 0, 14, { size: 40, weight: 800, fill: '#FFFFFF' });
  g.restore();
}
// flow chain TASK -> OWNER -> STATUS -> DEADLINE -> DONE (vertical)
function flowChain(g, t, x, y0, gap, prog, o = {}) {
  const nodes = [['TASK', 'งาน', '📋'], ['OWNER', 'ผู้รับผิดชอบ', '🧝'], ['STATUS', 'สถานะ', '🔄'], ['DEADLINE', 'กำหนดส่ง', '⏰'], ['DONE', 'เสร็จ', '✅']];
  nodes.forEach((nd, i) => {
    const y = y0 + i * gap; const a = clamp(prog * 5 - i);
    if (i > 0) { const la = clamp(prog * 5 - i + 0.6); g.strokeStyle = rgba(COL.gold, 0.25); g.lineWidth = 8; g.beginPath(); g.moveTo(x, y - gap + 62); g.lineTo(x, y - 62); g.stroke();
      g.strokeStyle = COL.gold; g.beginPath(); g.moveTo(x, y - gap + 62); g.lineTo(x, lerp(y - gap + 62, y - 62, la)); g.stroke(); if (la > 0 && la < 1) glow(g, x, lerp(y - gap + 62, y - 62, la), 40, '#FFE08A', 0.9); }
    if (a <= 0) return;
    g.save(); g.translate(x, y); const sc = outBack(a); g.scale(sc, sc);
    const done = i === 4; const w = 580, h = 124;
    g.shadowColor = done ? 'rgba(34,181,115,0.8)' : 'rgba(242,193,78,0.6)'; g.shadowBlur = 30;
    g.fillStyle = done ? lg(g, 0, -h / 2, 0, h / 2, [[0, '#2FD089'], [1, '#13895A']]) : lg(g, 0, -h / 2, 0, h / 2, [[0, '#1B2A4A'], [1, '#0D1630']]); rr(g, -w / 2, -h / 2, w, h, h / 2); g.fill();
    g.shadowColor = 'transparent'; g.strokeStyle = done ? '#BFFFE0' : COL.gold; g.lineWidth = 4; rr(g, -w / 2, -h / 2, w, h, h / 2); g.stroke();
    txt(g, nd[2], -w / 2 + 64, 18, { size: 50, weight: 400 });
    txt(g, nd[0], -w / 2 + 136, 4, { size: 58, fam: 'Bebas', weight: 400, align: 'left', fill: '#FFFFFF', ls: 3 });
    txt(g, nd[1], -w / 2 + 136, 44, { size: 30, weight: 600, align: 'left', fill: done ? '#E8FFF3' : COL.gold2 });
    g.restore();
  });
}
// comment input (generic) with typing text
function commentBox(g, x, y, s, typed, caret, a = 1) {
  g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha *= a;
  g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 30; g.shadowOffsetY = 10;
  g.fillStyle = '#FFFFFF'; rr(g, -400, -60, 800, 120, 60); g.fill(); g.shadowColor = 'transparent';
  g.fillStyle = '#EEF1F6'; circ(g, -330, 0, 40); g.fill(); txt(g, '💬', -330, 16, { size: 44, weight: 400 });
  txt(g, typed || 'เพิ่มความคิดเห็น...', -272, 16, { size: 44, weight: typed ? 700 : 500, align: 'left', fill: typed ? '#16121C' : '#9AA1B0' });
  if (typed && caret) { g.font = font(44, 700); const w = g.measureText(typed).width; g.fillStyle = '#0F6B4C'; g.fillRect(-268 + w, -26, 4, 52); }
  g.fillStyle = typed ? COL.red : '#C9CED8'; circ(g, 330, 0, 42); g.fill();
  g.fillStyle = '#FFFFFF'; g.beginPath(); g.moveTo(312, -18); g.lineTo(352, 0); g.lineTo(312, 18); g.lineTo(318, 0); g.closePath(); g.fill();
  g.restore();
}
