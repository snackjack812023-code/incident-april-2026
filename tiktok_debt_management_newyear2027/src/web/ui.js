// ---------- UI: subtitles, titles, glass cards, icons, bills, device mockups, price reveal, fireworks ----------
const SAFE = { cx: 520, maxw: 860, top: 170, bottom: 1500 };
const TH = (sz, w = 700) => `${w} ${sz}px Kanit`;
const MO = (sz, w = 800) => `${w} ${sz}px Mont`;
const PX = (sz, w = 600) => `${w} ${sz}px Plex`;

// ---- subtitles: cues from the voice edit; {..} = keyword highlight ----
function parseCue(s) { const out = []; let buf = '', kw = false; for (const ch of s) { if (ch === '{') { if (buf) out.push({ s: buf, kw }); buf = ''; kw = true; } else if (ch === '}') { out.push({ s: buf, kw }); buf = ''; kw = false; } else buf += ch; } if (buf) out.push({ s: buf, kw }); return out; }
function subs(g, t, o = {}) {
  const cues = VO.cues; let cue = null;
  for (let i = 0; i < cues.length; i++) { const c = cues[i], nx = cues[i + 1]; const end = Math.min(c.t1 + 0.22, nx ? nx.t0 : 1e9); if (t >= c.t0 - 0.02 && t < end) { cue = { ...c, end }; break; } }
  if (!cue) return;
  const sz = o.size || 62; const y = o.y || 1440;
  const parts = parseCue(cue.text); const hasKw = parts.some(p => p.kw);
  const appear = outBack(seg(t, cue.t0 - 0.02, cue.t0 + 0.14), 1.6), fade = 1 - seg(t, cue.end - 0.07, cue.end);
  const pop = hasKw ? Math.exp(-Math.max(0, t - cue.t0 - 0.05) * 5) * Math.sin(clamp((t - cue.t0) / 0.3) * PI) : 0;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = fade;
  g.font = TH(sz, 800);
  const segs = parts.map(p => ({ ...p, w: g.measureText(p.s).width, sc: p.kw ? 1 + pop * 0.16 : 1 }));
  const wsum = segs.reduce((s, p) => s + p.w * p.sc, 0); const k = Math.min(1, SAFE.maxw / segs.reduce((s, p) => s + p.w, 0));
  g.translate(SAFE.cx, y); const sc = (0.88 + 0.12 * appear) * k; g.scale(sc, sc);
  const pw = wsum + sz * 0.95, ph = sz * 1.36;
  g.fillStyle = 'rgba(4,10,24,' + (o.bgA || 0.58) + ')'; rr(g, -pw / 2, -sz * 1.02, pw, ph, ph / 2); g.fill();
  g.strokeStyle = 'rgba(255,255,255,0.08)'; g.lineWidth = 2; g.stroke();
  let x = -wsum / 2;
  for (const p of segs) {
    g.save(); g.translate(x + p.w * p.sc / 2, 0); if (p.sc !== 1) g.scale(p.sc, p.sc);
    g.textAlign = 'center'; g.lineJoin = 'round';
    g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 14; g.shadowOffsetY = 4;
    g.strokeStyle = '#030814'; g.lineWidth = sz * 0.17; g.strokeText(p.s, 0, 0); g.shadowColor = 'transparent';
    g.fillStyle = p.kw ? lg(g, 0, -sz * 0.8, 0, sz * 0.15, [[0, '#FFF6C8'], [0.55, '#FFD45A'], [1, '#F2A91C']]) : '#FFFFFF';
    g.fillText(p.s, 0, 0);
    g.restore(); x += p.w * p.sc;
  }
  g.restore();
}

// ---- backgrounds ----
function bgStudio(g, t, o = {}) {
  const sx = o.sx ?? 540, sy = o.sy ?? 860, k = o.k ?? 1;
  g.fillStyle = lg(g, 0, 0, 0, H, [[0, '#030814'], [0.5, '#07142C'], [1, '#030814']]); g.fillRect(0, 0, W, H);
  g.fillStyle = rg(g, sx, sy, 20, 980 * k, [[0, rgba('#1E5A8C', 0.85)], [0.35, rgba('#123766', 0.6)], [0.7, rgba('#0A1A38', 0.25)], [1, 'rgba(0,0,0,0)']]); g.fillRect(0, 0, W, H);
  g.save(); g.globalCompositeOperation = 'lighter';
  g.fillStyle = rg(g, sx + 300, sy - 420, 10, 520, [[0, rgba(COL.em, 0.20)], [1, rgba(COL.em, 0)]]); g.fillRect(0, 0, W, H);
  g.fillStyle = rg(g, sx - 320, sy - 300, 10, 460, [[0, rgba(COL.gold, 0.13)], [1, rgba(COL.gold, 0)]]); g.fillRect(0, 0, W, H);
  g.restore();
  // faint grid floor + horizon glow
  g.save(); g.globalAlpha = 0.10 * (o.grid ?? 1); g.strokeStyle = '#6FB6FF'; g.lineWidth = 1.2;
  const hy = o.hy ?? 1560; for (let i = -12; i <= 12; i++) { g.beginPath(); g.moveTo(540 + i * 40, hy); g.lineTo(540 + i * 260, H + 40); g.stroke(); }
  for (let j = 0; j < 7; j++) { const yy = hy + Math.pow(j / 6, 1.8) * (H - hy + 60); g.beginPath(); g.moveTo(0, yy); g.lineTo(W, yy); g.stroke(); }
  g.restore();
  bokeh(g, t, o.nb ?? 22, 7, [COL.gold, COL.em2, '#7FB4FF'], 8, 34, 0.30 * (o.bk ?? 1), [0, 120, W, 1300], 14);
  goldDust(g, t, o.dust ?? 50, 3, 0.65 * (o.bk ?? 1));
}
function goldDust(g, t, n, seed, a = 0.6) {
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const sp = 18 + hash2(seed, i) * 36; const x = (hash2(i, seed) * W + Math.sin(t * 0.5 + i) * 20) % W;
    const y = H - ((hash2(seed + 2, i) * (H + 100) + t * sp) % (H + 100)); const r = 1.2 + hash2(seed + 4, i) * 2.6;
    const tw_ = 0.5 + 0.5 * Math.sin(t * (2 + hash(i) * 3) + i);
    g.fillStyle = rgba(i % 5 === 0 ? '#9FF0CF' : '#FFE29A', a * tw_); circ(g, x, y, r); g.fill();
  }
  g.restore();
}

// ---- glass panel ----
function glass(g, x, y, w, h, r, o = {}) {
  g.save();
  if (o.shadow !== false) { g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = o.blur ?? 40; g.shadowOffsetY = o.sy ?? 16; }
  g.fillStyle = o.fill || lg(g, x, y, x, y + h, [[0, 'rgba(26,48,92,0.88)'], [1, 'rgba(10,22,48,0.92)']]); rr(g, x, y, w, h, r); g.fill();
  g.shadowColor = 'transparent';
  g.strokeStyle = o.stroke || lg(g, x, y, x + w, y + h, [[0, rgba(o.c1 || '#7FB4FF', 0.55)], [0.5, 'rgba(255,255,255,0.08)'], [1, rgba(o.c2 || COL.em2, 0.45)]]); g.lineWidth = o.lw || 2.5; rr(g, x, y, w, h, r); g.stroke();
  g.fillStyle = lg(g, x, y, x, y + h * 0.5, [[0, 'rgba(255,255,255,0.10)'], [1, 'rgba(255,255,255,0)']]); rr(g, x + 3, y + 3, w - 6, h * 0.5, r); g.fill();
  g.restore();
}

// ---- line icons (unit box ~100) ----
function icon(g, kind, x, y, s, col = '#FFFFFF', lw = 7) {
  g.save(); g.translate(x, y); g.scale(s / 100, s / 100); g.strokeStyle = col; g.fillStyle = col; g.lineWidth = lw; g.lineJoin = 'round'; g.lineCap = 'round';
  const P = () => g.beginPath();
  if (kind === 'card') { rr(g, -42, -28, 84, 56, 9); g.stroke(); P(); g.moveTo(-42, -10); g.lineTo(42, -10); g.stroke(); P(); g.moveTo(-28, 12); g.lineTo(-6, 12); g.stroke(); }
  else if (kind === 'car') { P(); g.moveTo(-40, 14); g.lineTo(-40, -2); g.lineTo(-28, -24); g.lineTo(28, -24); g.lineTo(40, -2); g.lineTo(40, 14); g.closePath(); g.stroke(); P(); g.moveTo(-40, -2); g.lineTo(40, -2); g.stroke(); circ(g, -24, 18, 8); g.stroke(); circ(g, 24, 18, 8); g.stroke(); }
  else if (kind === 'bank') { P(); g.moveTo(-42, -14); g.lineTo(0, -38); g.lineTo(42, -14); g.closePath(); g.stroke(); for (const xx of [-28, -9, 9, 28]) { P(); g.moveTo(xx, -8); g.lineTo(xx, 22); g.stroke(); } P(); g.moveTo(-44, 32); g.lineTo(44, 32); g.stroke(); }
  else if (kind === 'bill') { P(); g.moveTo(-30, -40); g.lineTo(18, -40); g.lineTo(32, -26); g.lineTo(32, 40); g.lineTo(-30, 40); g.closePath(); g.stroke(); for (const yy of [-16, 0, 16]) { P(); g.moveTo(-18, yy); g.lineTo(20, yy); g.stroke(); } }
  else if (kind === 'home') { P(); g.moveTo(-38, -4); g.lineTo(0, -38); g.lineTo(38, -4); g.stroke(); P(); g.moveTo(-28, -10); g.lineTo(-28, 34); g.lineTo(28, 34); g.lineTo(28, -10); g.stroke(); rr(g, -9, 10, 18, 24, 3); g.stroke(); }
  else if (kind === 'phone') { rr(g, -24, -42, 48, 84, 10); g.stroke(); P(); g.moveTo(-6, 30); g.lineTo(6, 30); g.stroke(); }
  else if (kind === 'cal') { rr(g, -38, -30, 76, 68, 9); g.stroke(); P(); g.moveTo(-38, -10); g.lineTo(38, -10); g.stroke(); P(); g.moveTo(-18, -40); g.lineTo(-18, -22); g.moveTo(18, -40); g.lineTo(18, -22); g.stroke(); }
  else if (kind === 'clock') { circ(g, 0, 0, 38); g.stroke(); P(); g.moveTo(0, -22); g.lineTo(0, 0); g.lineTo(16, 10); g.stroke(); }
  else if (kind === 'check') { P(); g.moveTo(-26, 2); g.lineTo(-8, 20); g.lineTo(28, -18); g.stroke(); }
  else if (kind === 'x') { P(); g.moveTo(-20, -20); g.lineTo(20, 20); g.moveTo(20, -20); g.lineTo(-20, 20); g.stroke(); }
  else if (kind === 'q') { g.font = '900 96px Kanit'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('?', 0, 4); }
  else if (kind === 'bell') { P(); g.moveTo(-30, 18); g.quadraticCurveTo(-24, 8, -24, -6); g.quadraticCurveTo(-24, -34, 0, -36); g.quadraticCurveTo(24, -34, 24, -6); g.quadraticCurveTo(24, 8, 30, 18); g.closePath(); g.stroke(); P(); g.moveTo(-8, 28); g.quadraticCurveTo(0, 36, 8, 28); g.stroke(); }
  else if (kind === 'chart') { P(); g.moveTo(-38, 30); g.lineTo(-38, -34); g.moveTo(-38, 30); g.lineTo(40, 30); g.stroke(); P(); g.moveTo(-26, 12); g.lineTo(-6, -6); g.lineTo(8, 6); g.lineTo(34, -22); g.stroke(); }
  else if (kind === 'flag') { P(); g.moveTo(-24, 40); g.lineTo(-24, -38); g.stroke(); P(); g.moveTo(-24, -34); g.lineTo(28, -24); g.lineTo(-24, -6); g.stroke(); }
  g.restore();
}
// glass badge with an icon (floating hook elements)
function iconBadge(g, kind, x, y, s, a = 1, col = COL.gold, rot = 0) {
  if (a <= 0.01) return;
  g.save(); g.translate(x, y); g.rotate(rot); g.globalAlpha *= a; g.scale(s, s);
  glow(g, 0, 0, 120, col, 0.18);
  glass(g, -62, -62, 124, 124, 34, { c1: col, c2: '#FFFFFF', blur: 30 });
  icon(g, kind, 0, 0, 76, col, 8);
  g.restore();
}
function amountTag(g, label, amt, x, y, s, a = 1, col = COL.gold) {
  if (a <= 0.01) return;
  g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha *= a;
  g.font = TH(40, 800); const w1 = g.measureText(amt).width; g.font = TH(26, 500); const w0 = g.measureText(label).width; const w = Math.max(w1, w0) + 60;
  glass(g, -w / 2, -52, w, 104, 26, { c1: col, blur: 24 });
  txt(g, label, 0, -12, { size: 26, weight: 500, fill: '#A9B8CE', fam: 'Kanit' });
  txt(g, amt, 0, 32, { size: 40, weight: 800, fill: '#FFFFFF', fam: 'Kanit' });
  g.restore();
}
// paper bill / statement
function billPaper(g, x, y, s, rot, a, o = {}) {
  if (a <= 0.01) return;
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s); g.globalAlpha *= a;
  g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 30; g.shadowOffsetY = 14;
  g.fillStyle = '#F6F4EF'; rr(g, -130, -170, 260, 340, 10); g.fill(); g.shadowColor = 'transparent';
  g.fillStyle = o.col || '#1B3466'; rr(g, -130, -170, 260, 56, 10); g.fill(); g.fillRect(-130, -130, 260, 16);
  txt(g, o.title || 'ใบแจ้งยอด', 0, -132, { size: 30, weight: 700, fill: '#FFFFFF', fam: 'Kanit' });
  g.fillStyle = '#C9CED6'; for (let i = 0; i < 4; i++) rr(g, -100, -86 + i * 30, i % 2 ? 140 : 200, 12, 6), g.fill();
  txt(g, 'ยอดที่ต้องชำระ', -100, 58, { size: 24, weight: 500, fill: '#6B7383', align: 'left', fam: 'Kanit' });
  txt(g, o.amt || '฿3,500', -100, 104, { size: 46, weight: 800, fill: '#141A28', align: 'left', fam: 'Kanit' });
  g.fillStyle = '#E8495A'; rr(g, -100, 122, 200, 34, 17); g.fill();
  txt(g, o.due || 'ครบกำหนด 25 ม.ค.', 0, 148, { size: 22, weight: 700, fill: '#FFFFFF', fam: 'Kanit' });
  g.restore();
}
function stickyNote(g, x, y, s, rot, a, text, col = '#FFD860') {
  if (a <= 0.01) return;
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s); g.globalAlpha *= a;
  g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 20; g.shadowOffsetY = 10; g.fillStyle = col; g.fillRect(-90, -90, 180, 180); g.shadowColor = 'transparent';
  g.fillStyle = 'rgba(0,0,0,0.08)'; g.fillRect(-90, -90, 180, 26);
  const L = text.split('|'); L.forEach((ln, i) => txt(g, ln, 0, -10 + i * 46 - (L.length - 1) * 16, { size: 34, weight: 700, fill: '#3A2A08', fam: 'Kanit' }));
  g.restore();
}
// pain-point card
function painCard(g, text, x, y, s, a, o = {}) {
  if (a <= 0.01) return;
  g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha *= a;
  g.font = TH(46, 700); const w = g.measureText(text).width + 170;
  glass(g, -w / 2, -58, w, 116, 30, { c1: '#FF6B6B', c2: '#FF9A6B', fill: lg(g, 0, -58, 0, 58, [[0, 'rgba(60,18,30,0.92)'], [1, 'rgba(28,10,22,0.94)']]) });
  g.fillStyle = rg(g, -w / 2 + 62, 0, 4, 40, [[0, '#FF7A7A'], [1, '#D93A4A']]); circ(g, -w / 2 + 62, 0, 34); g.fill();
  icon(g, 'x', -w / 2 + 62, 0, 44, '#FFFFFF', 10);
  txt(g, text, -w / 2 + 112, 16, { size: 46, weight: 700, fill: '#FFFFFF', align: 'left', fam: 'Kanit' });
  g.restore();
}
// benefit chip (emerald check)
function benefitChip(g, text, x, y, s, a) {
  if (a <= 0.01) return;
  g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha *= a;
  g.font = TH(44, 700); const w = g.measureText(text).width + 150;
  glow(g, 0, 0, w * 0.6, COL.em, 0.22);
  glass(g, -w / 2, -50, w, 100, 50, { c1: COL.em2, c2: COL.gold, fill: lg(g, 0, -50, 0, 50, [[0, 'rgba(14,92,70,0.95)'], [1, 'rgba(6,52,42,0.95)']]) });
  g.fillStyle = lg(g, 0, -30, 0, 30, [[0, '#4BE3A9'], [1, '#12B886']]); circ(g, -w / 2 + 54, 0, 30); g.fill();
  icon(g, 'check', -w / 2 + 54, 2, 40, '#03251B', 11);
  txt(g, text, -w / 2 + 100, 15, { size: 44, weight: 700, fill: '#FFFFFF', align: 'left', fam: 'Kanit' });
  g.restore();
}
function smallNote(g, text, x, y, a = 1, o = {}) {
  if (a <= 0.01) return;
  g.save(); g.globalAlpha *= a; g.font = TH(o.size || 26, 500); const w = g.measureText(text).width + 36;
  g.fillStyle = 'rgba(3,8,20,0.62)'; rr(g, x - w / 2, y - 24, w, 40, 20); g.fill();
  txt(g, text, x, y + 5, { size: o.size || 26, weight: 500, fill: o.fill || '#C9D6EA', fam: 'Kanit' });
  g.restore();
}
// brand logo (same mark as the demo app)
function logoMark(g, x, y, s, a = 1) {
  g.save(); g.translate(x, y); g.scale(s / 40, s / 40); g.globalAlpha *= a;
  g.fillStyle = lg(g, -20, -20, 20, 20, [[0, '#2BE3A6'], [1, '#0A7F62']]); rr(g, -20, -20, 40, 40, 12); g.fill();
  g.strokeStyle = '#03251B'; g.lineWidth = 3.2; g.lineCap = 'round'; g.beginPath(); g.moveTo(-9, 7); g.lineTo(-9, 1); g.moveTo(-3, 7); g.lineTo(-3, -3); g.moveTo(3, 7); g.lineTo(3, -7); g.stroke();
  g.fillStyle = '#FFD978'; circ(g, 9.5, -8.5, 3.6); g.fill();
  g.restore();
}
// english title with gold gradient, glow, shine
function goldTitle(g, s, x, y, sz, o = {}) {
  g.save(); g.translate(x, y); g.scale(o.scale ?? 1, o.scale ?? 1); g.globalAlpha *= o.alpha ?? 1;
  g.font = o.fam ? `${o.weight || 800} ${sz}px ${o.fam}` : MO(sz, o.weight || 800); g.textAlign = 'center'; g.letterSpacing = (o.ls ?? (o.fam ? 0 : sz * 0.06)) + 'px';
  const m = g.measureText(s).width; if (o.maxw && m > o.maxw) { const k = o.maxw / m; g.scale(k, k); }
  if (o.glow !== false) { g.shadowColor = o.glowCol || 'rgba(242,193,78,0.65)'; g.shadowBlur = o.glowBlur ?? 40; }
  g.fillStyle = o.fill || lg(g, 0, -sz * 0.85, 0, sz * 0.1, o.grad || [[0, '#FFF7D6'], [0.45, '#FFD86A'], [0.55, '#E5A626'], [1, '#FFE596']]);
  g.fillText(s, 0, 0); g.shadowColor = 'transparent';
  if (o.shine !== undefined && o.shine > 0 && o.shine < 1) {
    const sx = lerp(-m * 0.7, m * 0.7, o.shine);
    g.fillStyle = lg(g, sx - 90, 0, sx + 90, 0, [[0, 'rgba(255,255,255,0)'], [0.5, 'rgba(255,255,255,0.85)'], [1, 'rgba(255,255,255,0)']]);
    g.fillText(s, 0, 0);
  }
  g.restore();
}
function rays(g, x, y, r, n, a, rot, col = '#FFD978') {
  if (a <= 0.01) return; g.save(); g.translate(x, y); g.rotate(rot); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) { g.rotate(TAU / n); g.fillStyle = lg(g, 0, 0, r, 0, [[0, rgba(col, 0.32 * a)], [1, rgba(col, 0)]]); g.beginPath(); g.moveTo(0, 0); g.lineTo(r, -r * 0.05); g.lineTo(r, r * 0.05); g.closePath(); g.fill(); }
  g.restore();
}

// ---- device mockups (original, unbranded) ----
// phone: screen = 390 x 844 CSS units below a 46-unit status bar; k = px per CSS unit
function phoneMock(g, cx, cy, k, drawScreen, o = {}) {
  const sw = 390 * k, shh = (844 + 46) * k, bz = 13 * k, R = 54 * k;
  const x = cx - sw / 2, y = cy - shh / 2;
  g.save();
  if (o.alpha !== undefined) g.globalAlpha *= o.alpha;
  g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 70 * k; g.shadowOffsetY = 30 * k;
  g.fillStyle = lg(g, x - bz, y, x + sw + bz, y + shh, [[0, '#3A4A66'], [0.5, '#121A2B'], [1, '#2D3B55']]); rr(g, x - bz, y - bz, sw + 2 * bz, shh + 2 * bz, R + bz); g.fill();
  g.shadowColor = 'transparent';
  g.strokeStyle = rgba(o.rim || COL.em2, 0.55); g.lineWidth = 2.2 * k; rr(g, x - bz + 1, y - bz + 1, sw + 2 * bz - 2, shh + 2 * bz - 2, R + bz); g.stroke();
  g.fillStyle = '#05080F'; rr(g, x - 2 * k, y - 2 * k, sw + 4 * k, shh + 4 * k, R + 2 * k); g.fill();
  g.save(); rr(g, x, y, sw, shh, R); g.clip();
  g.fillStyle = '#06101E'; g.fillRect(x, y, sw, shh);
  // status bar
  g.save(); g.translate(x, y); g.scale(k, k);
  g.fillStyle = '#06101E'; g.fillRect(0, 0, 390, 46);
  txt(g, '9:41', 44, 32, { size: 17, weight: 600, fill: '#FFFFFF', fam: 'Plex', align: 'center' });
  g.fillStyle = '#FFFFFF'; for (let i = 0; i < 4; i++) { rr(g, 296 + i * 6, 28 - i * 3, 4, 6 + i * 3, 1); g.fill(); }
  rr(g, 328, 19, 30, 14, 4); g.strokeStyle = 'rgba(255,255,255,0.8)'; g.lineWidth = 1.5; g.stroke(); rr(g, 330.5, 21.5, 20, 9, 2); g.fill(); g.fillRect(359, 23, 2.5, 6);
  g.fillStyle = '#000'; circ(g, 195, 22, 8); g.fill(); g.fillStyle = 'rgba(80,110,160,0.6)'; circ(g, 193, 20, 2.4); g.fill();
  g.restore();
  g.save(); g.translate(x, y + 46 * k); g.scale(k, k); g.beginPath(); g.rect(0, 0, 390, 844); g.clip(); drawScreen(g); g.restore();
  // glass reflection
  g.fillStyle = lg(g, x, y, x + sw, y + shh, [[0, 'rgba(255,255,255,0.07)'], [0.35, 'rgba(255,255,255,0)'], [1, 'rgba(255,255,255,0)']]); g.fillRect(x, y, sw, shh);
  g.restore();
  g.restore();
}
// laptop (front view): screen 1440 x 900 CSS units, k = px per unit
function laptopMock(g, cx, cy, k, drawScreen, o = {}) {
  const sw = 1440 * k, sh = 900 * k, bz = 22 * k;
  const x = cx - sw / 2, y = cy - sh / 2;
  g.save(); if (o.alpha !== undefined) g.globalAlpha *= o.alpha;
  g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 60 * k; g.shadowOffsetY = 26 * k;
  g.fillStyle = lg(g, x, y, x, y + sh, [[0, '#2B3850'], [1, '#121A2A']]); rr(g, x - bz, y - bz, sw + 2 * bz, sh + 2 * bz + 10 * k, 26 * k); g.fill();
  g.shadowColor = 'transparent';
  g.fillStyle = '#04070D'; rr(g, x - 4 * k, y - 4 * k, sw + 8 * k, sh + 8 * k, 8 * k); g.fill();
  g.save(); g.beginPath(); g.rect(x, y, sw, sh); g.clip(); g.translate(x, y); g.scale(k, k); drawScreen(g); g.restore();
  g.fillStyle = lg(g, x, y, x + sw, y + sh, [[0, 'rgba(255,255,255,0.06)'], [0.4, 'rgba(255,255,255,0)'], [1, 'rgba(255,255,255,0)']]); g.fillRect(x, y, sw, sh);
  // base deck
  const by = y + sh + bz + 10 * k, bw = sw * 1.16;
  g.fillStyle = lg(g, 0, by, 0, by + 46 * k, [[0, '#4A5A78'], [0.4, '#2A3650'], [1, '#141C2C']]);
  g.beginPath(); g.moveTo(cx - sw / 2 - bz, by); g.lineTo(cx + sw / 2 + bz, by); g.lineTo(cx + bw / 2, by + 34 * k); g.quadraticCurveTo(cx + bw / 2, by + 46 * k, cx + bw / 2 - 20 * k, by + 46 * k); g.lineTo(cx - bw / 2 + 20 * k, by + 46 * k); g.quadraticCurveTo(cx - bw / 2, by + 46 * k, cx - bw / 2, by + 34 * k); g.closePath(); g.fill();
  g.fillStyle = 'rgba(0,0,0,0.35)'; rr(g, cx - 120 * k, by + 2 * k, 240 * k, 10 * k, 5 * k); g.fill();
  g.strokeStyle = rgba(COL.em2, 0.4); g.lineWidth = 2 * k; g.beginPath(); g.moveTo(cx - bw / 2 + 20 * k, by + 45 * k); g.lineTo(cx + bw / 2 - 20 * k, by + 45 * k); g.stroke();
  g.restore();
}

// ---- recorded demo frames (loaded asynchronously before each frame) ----
const REC = { cache: new Map(), order: [] };
function recKey(clip, i) { return clip + '/' + String(Math.max(0, i | 0)).padStart(5, '0'); }
function recLoad(clip, i) {
  const key = recKey(clip, i); if (REC.cache.has(key)) return REC.cache.get(key).p;
  const img = new Image(); const ent = { img, ok: false }; ent.p = new Promise(res => { img.onload = () => { ent.ok = true; res(); }; img.onerror = () => { console.error('[log] missing ' + key); res(); }; });
  img.src = '../rec/' + key + '.jpg'; REC.cache.set(key, ent); REC.order.push(key);
  while (REC.order.length > 24) { const k = REC.order.shift(); REC.cache.delete(k); }
  return ent.p;
}
function recImg(clip, i) { const e = REC.cache.get(recKey(clip, i)); return e && e.ok ? e.img : null; }
function drawRec(g, clip, i, w, h) { const im = recImg(clip, i); if (im) { g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, w, h); } else { g.fillStyle = '#06101E'; g.fillRect(0, 0, w, h); } }
// piecewise time map: [[vt0, vt1, f0, f1], ...] -> frame index
function tmap(t, segs) { for (const [a, b, f0, f1] of segs) if (t < b) return Math.round(f0 + clamp((t - a) / (b - a)) * (f1 - f0)); const l = segs[segs.length - 1]; return l[3]; }

// ---- celebration ----
function firework(g, t, t0, x, y, seed, col, r = 300) {
  const u = t - t0; if (u < 0 || u > 2.2) return;
  g.save(); g.globalCompositeOperation = 'lighter';
  if (u < 0.35) { const k = u / 0.35; const yy = lerp(y + 520, y, outQ(k)); g.fillStyle = rgba('#FFF0C0', 0.9); circ(g, x, yy, 5); g.fill(); g.fillStyle = rgba(col, 0.35); circ(g, x, yy + 22, 3.5); g.fill(); g.restore(); return; }
  const v = u - 0.35, n = 46, R = r * outC(Math.min(1, v / 1.1)), fade = 1 - seg(v, 0.7, 1.85);
  for (let i = 0; i < n; i++) {
    const a = i / n * TAU + hash2(seed, i) * 0.12, rr_ = R * (0.75 + 0.25 * hash2(i, seed)); const gy = v * v * 60;
    const px = x + Math.cos(a) * rr_, py = y + Math.sin(a) * rr_ + gy;
    const tail = 0.86; const qx = x + Math.cos(a) * rr_ * tail, qy = y + Math.sin(a) * rr_ * tail + gy * 0.9;
    g.strokeStyle = rgba(i % 3 ? col : '#FFF4D0', 0.75 * fade); g.lineWidth = 3; g.beginPath(); g.moveTo(qx, qy); g.lineTo(px, py); g.stroke();
    if (hash2(seed + 3, i) > 0.5) { g.fillStyle = rgba('#FFFFFF', fade * (0.5 + 0.5 * Math.sin(v * 30 + i))); circ(g, px, py, 2.4); g.fill(); }
  }
  g.fillStyle = rg(g, x, y, 0, r * 0.6, [[0, rgba(col, 0.25 * fade)], [1, rgba(col, 0)]]); g.fillRect(x - r, y - r, 2 * r, 2 * r);
  g.restore();
}
function confettiGold(g, t, t0, n = 90, seed = 5) {
  const u = t - t0; if (u < 0 || u > 4) return;
  g.save();
  for (let i = 0; i < n; i++) {
    const x0 = hash2(seed, i) * W, vx = (hash2(i, seed) - 0.5) * 220, vy = 260 + hash2(seed + 1, i) * 380;
    const x = x0 + vx * u + Math.sin(u * 3 + i) * 30, y = -40 + vy * u + 40 * u * u; if (y > H + 40) continue;
    const rot = u * (3 + hash(i) * 5) + i; const sz = 8 + hash2(seed + 2, i) * 10; const a = 1 - seg(u, 3, 4);
    g.save(); g.translate(x, y); g.rotate(rot); g.scale(1, Math.abs(Math.cos(u * 6 + i))); g.globalAlpha = a;
    g.fillStyle = i % 4 === 0 ? '#34D399' : i % 4 === 1 ? '#FFF3C4' : '#F2C14E'; g.fillRect(-sz / 2, -sz / 4, sz, sz / 2); g.restore();
  }
  g.restore();
}
// generic comment input bar (unbranded)
function commentBar(g, x, y, s, typed, caret, a = 1) {
  if (a <= 0.01) return;
  g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha *= a;
  g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 34; g.shadowOffsetY = 12;
  g.fillStyle = '#FFFFFF'; rr(g, -400, -62, 800, 124, 62); g.fill(); g.shadowColor = 'transparent';
  g.fillStyle = '#E9F8F2'; circ(g, -330, 0, 42); g.fill();
  g.strokeStyle = '#0E8F68'; g.lineWidth = 6; g.lineJoin = 'round'; g.beginPath(); g.moveTo(-352, -18); g.lineTo(-308, -18); g.lineTo(-308, 12); g.lineTo(-324, 12); g.lineTo(-336, 24); g.lineTo(-336, 12); g.lineTo(-352, 12); g.closePath(); g.stroke();
  txt(g, typed || 'เพิ่มความคิดเห็น...', -270, 17, { size: 46, weight: typed ? 800 : 500, align: 'left', fill: typed ? '#0B1A33' : '#9AA1B0', fam: 'Kanit' });
  if (typed && caret) { g.font = TH(46, 800); const w = g.measureText(typed).width; g.fillStyle = '#0E8F68'; g.fillRect(-264 + w, -28, 4, 56); }
  g.fillStyle = typed ? '#12B886' : '#C9CED8'; circ(g, 330, 0, 44); g.fill();
  g.fillStyle = '#FFFFFF'; g.beginPath(); g.moveTo(310, -20); g.lineTo(354, 0); g.lineTo(310, 20); g.lineTo(317, 0); g.closePath(); g.fill();
  g.restore();
}
