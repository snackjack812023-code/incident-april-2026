// ---------- sets: North Pole exterior, factory interior, Santa's desk, night sky ----------
function camT(g, c) { g.setTransform(c.z, 0, 0, c.z, 540 - c.x * c.z, 960 - c.y * c.z); if (c.r) { g.translate(c.x, c.y); g.rotate(c.r); g.translate(-c.x, -c.y); } }
function w2s(c, x, y) { return [540 + (x - c.x) * c.z, 960 + (y - c.y) * c.z]; }

// ---------------- pine tree ----------------
function pine(g, x, y, h, col = '#0E4D3A', snowy = true, lights = 0, t = 0, seed = 0) {
  const w = h * 0.46;
  g.fillStyle = '#4A2E1C'; g.fillRect(x - h * 0.03, y - h * 0.1, h * 0.06, h * 0.1);
  for (let k = 0; k < 4; k++) {
    const yy = y - h * 0.08 - k * h * 0.22, ww = w * (1 - k * 0.2), hh = h * 0.36;
    g.fillStyle = lg(g, x - ww, 0, x + ww, 0, [[0, shade(col, 0.15)], [1, shade(col, -0.45)]]);
    g.beginPath(); g.moveTo(x, yy - hh); g.lineTo(x + ww, yy); g.quadraticCurveTo(x, yy + hh * 0.12, x - ww, yy); g.closePath(); g.fill();
    if (snowy) { g.fillStyle = 'rgba(240,246,255,0.92)'; g.beginPath(); g.moveTo(x, yy - hh); g.lineTo(x + ww * 0.42, yy - hh * 0.55); g.quadraticCurveTo(x + ww * 0.1, yy - hh * 0.42, x - ww * 0.05, yy - hh * 0.5); g.quadraticCurveTo(x - ww * 0.25, yy - hh * 0.4, x - ww * 0.42, yy - hh * 0.52); g.closePath(); g.fill(); }
  }
  if (lights) {
    const cols = ['#FFD54A', '#FF5A5A', '#6BE3A1', '#7FC8FF'];
    for (let i = 0; i < lights; i++) { const u = hash2(seed, i), v = hash2(i, seed + 2); const yy = y - h * 0.12 - v * h * 0.75; const ww = w * (1 - v * 0.8) * 0.85; const xx = x + (u - 0.5) * 2 * ww; const tw = 0.5 + 0.5 * Math.sin(t * 3 + i * 1.3); glow(g, xx, yy, h * 0.035, cols[i % 4], 0.6 + 0.4 * tw); }
  }
}
// ---------------- exterior: North Pole gift factory at night ----------------
function drawSkyNight(g, t, o = {}) {
  g.fillStyle = lg(g, 0, -400, 0, 1300, [[0, '#060B22'], [0.45, '#142152'], [0.8, '#3A3470'], [1, '#6B4A7E']]); g.fillRect(-1200, -1200, 3600, 2600);
  // stars
  for (let i = 0; i < 170; i++) { const x = -500 + hash2(1, i) * 2100, y = -500 + hash2(2, i) * 1300; const tw = 0.55 + 0.45 * Math.sin(t * (1.5 + hash(i) * 3) + i); g.fillStyle = `rgba(255,255,240,${(0.35 + 0.65 * hash2(3, i)) * tw})`; circ(g, x, y, 0.8 + hash2(4, i) * 1.8); g.fill(); }
  // aurora ribbons
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let r = 0; r < 3; r++) {
    const base = 260 + r * 120, amp = 60 + r * 20, a = (o.aurora ?? 1) * (0.32 - r * 0.07);
    g.beginPath();
    for (let i = 0; i <= 40; i++) { const x = -500 + i * 52; const y = base + Math.sin(i * 0.33 + t * 0.35 + r * 2) * amp + Math.sin(i * 0.11 + t * 0.2) * 40; i ? g.lineTo(x, y) : g.moveTo(x, y); }
    for (let i = 40; i >= 0; i--) { const x = -500 + i * 52; const y = base + Math.sin(i * 0.33 + t * 0.35 + r * 2) * amp + Math.sin(i * 0.11 + t * 0.2) * 40 - 260 - 40 * Math.sin(i * 0.5 + t); g.lineTo(x, y); }
    g.closePath(); g.fillStyle = lg(g, 0, base - 300, 0, base + 40, [[0, 'rgba(60,255,170,0)'], [0.6, `rgba(60,255,170,${a})`], [0.85, `rgba(120,220,255,${a * 0.6})`], [1, 'rgba(60,255,170,0)']]); g.fill();
  }
  g.restore();
}
function moon(g, x, y, r, a = 1) {
  glow(g, x, y, r * 4.2, '#BFD4FF', 0.35 * a);
  g.fillStyle = rg(g, x - r * 0.3, y - r * 0.3, r * 0.1, r * 1.1, [[0, '#FFFDF2'], [0.7, '#F1EBD6'], [1, '#CFC6AE']]); circ(g, x, y, r); g.fill();
  g.fillStyle = 'rgba(160,150,130,0.25)'; [[0.3, -0.2, 0.18], [-0.35, 0.25, 0.14], [0.1, 0.4, 0.1], [-0.15, -0.4, 0.08]].forEach(([dx, dy, rr_]) => { circ(g, x + dx * r, y + dy * r, rr_ * r); g.fill(); });
}
function snowHills(g, y0, col1, col2, seed, amp, n = 6) {
  g.beginPath(); g.moveTo(-1200, 2600); g.lineTo(-1200, y0);
  for (let i = 0; i <= n * 4; i++) { const x = -1200 + i * (3600 / (n * 4)); g.lineTo(x, y0 - amp * (0.5 + 0.5 * Math.sin(i * 0.9 + seed)) - amp * 0.4 * hash2(seed, i)); }
  g.lineTo(2400, 2600); g.closePath(); g.fillStyle = lg(g, 0, y0 - amp, 0, y0 + 400, [[0, col1], [1, col2]]); g.fill();
}
function cabin(g, x, y, w, h, wall, t, seed) {
  g.fillStyle = lg(g, x - w / 2, 0, x + w / 2, 0, [[0, shade(wall, 0.1)], [1, shade(wall, -0.4)]]); g.fillRect(x - w / 2, y - h, w, h);
  g.fillStyle = '#E8EEF8'; g.beginPath(); g.moveTo(x - w * 0.62, y - h + 4); g.lineTo(x, y - h - w * 0.45); g.lineTo(x + w * 0.62, y - h + 4); g.closePath(); g.fill();
  g.fillStyle = 'rgba(120,140,190,0.35)'; g.beginPath(); g.moveTo(x, y - h - w * 0.45); g.lineTo(x + w * 0.62, y - h + 4); g.lineTo(x + w * 0.2, y - h + 4); g.closePath(); g.fill();
  const flick = 0.85 + 0.15 * Math.sin(t * 7 + seed * 3);
  g.fillStyle = `rgba(255,190,100,${flick})`; g.fillRect(x - w * 0.3, y - h * 0.62, w * 0.22, h * 0.3); g.fillRect(x + w * 0.08, y - h * 0.62, w * 0.22, h * 0.3);
  glow(g, x, y - h * 0.47, w * 0.6, '#FFB65C', 0.25 * flick);
}
// the factory (world coords, front facing). alarm 0..1
function factory(g, t, alarm = 0, lit = 1) {
  const cx = 540, gy = 1250;
  // side wings
  for (const sd of [-1, 1]) {
    const wx = cx + sd * 400;
    g.fillStyle = lg(g, wx - 140, 0, wx + 140, 0, [[0, '#7E1820'], [1, '#4A0D12']]); g.fillRect(wx - 140, gy - 200, 280, 200);
    g.fillStyle = '#EDF2FA'; g.beginPath(); g.moveTo(wx - 170, gy - 196); g.lineTo(wx, gy - 330); g.lineTo(wx + 170, gy - 196); g.closePath(); g.fill();
    g.fillStyle = 'rgba(110,130,185,0.4)'; g.beginPath(); g.moveTo(wx, gy - 330); g.lineTo(wx + sd * 170, gy - 196); g.lineTo(wx + sd * 40, gy - 196); g.closePath(); g.fill();
    for (let k = 0; k < 3; k++) { const fl = lit * (0.8 + 0.2 * Math.sin(t * 5 + k + sd)); g.fillStyle = `rgba(255,196,110,${fl})`; rr(g, wx - 100 + k * 75, gy - 150, 46, 64, 8); g.fill(); glow(g, wx - 77 + k * 75, gy - 118, 60, '#FFB65C', 0.22 * fl); }
  }
  // main hall walls
  g.fillStyle = lg(g, cx - 330, 0, cx + 330, 0, [[0, '#A11D27'], [0.5, '#8A1820'], [1, '#520E14']]); g.fillRect(cx - 320, gy - 300, 640, 300);
  g.strokeStyle = 'rgba(40,0,6,0.35)'; g.lineWidth = 3; for (let k = 1; k < 12; k++) { g.beginPath(); g.moveTo(cx - 320, gy - 300 + k * 25); g.lineTo(cx + 320, gy - 300 + k * 25); g.stroke(); }
  // windows rows
  for (let r = 0; r < 2; r++) for (let k = 0; k < 6; k++) {
    if (r === 1 && (k === 2 || k === 3)) continue;
    const wx = cx - 270 + k * 100 + 12, wy = gy - 270 + r * 120; const fl = lit * (0.82 + 0.18 * Math.sin(t * 6 + k * 2 + r));
    g.fillStyle = '#3A1A10'; rr(g, wx - 4, wy - 4, 64, 84, 10); g.fill();
    g.fillStyle = lg(g, 0, wy, 0, wy + 76, [[0, `rgba(255,214,140,${fl})`], [1, `rgba(255,150,70,${fl})`]]); rr(g, wx, wy, 56, 76, 8); g.fill();
    g.strokeStyle = '#3A1A10'; g.lineWidth = 4; g.beginPath(); g.moveTo(wx + 28, wy); g.lineTo(wx + 28, wy + 76); g.moveTo(wx, wy + 38); g.lineTo(wx + 56, wy + 38); g.stroke();
    glow(g, wx + 28, wy + 38, 90, '#FFB65C', 0.2 * fl);
  }
  // doors + wreath
  g.fillStyle = '#3A1A10'; g.beginPath(); g.moveTo(cx - 80, gy); g.lineTo(cx - 80, gy - 120); g.arc(cx, gy - 120, 80, PI, 0); g.lineTo(cx + 80, gy); g.closePath(); g.fill();
  g.fillStyle = lg(g, 0, gy - 200, 0, gy, [[0, `rgba(255,200,120,${0.9 * lit})`], [1, `rgba(255,140,60,${0.9 * lit})`]]);
  g.beginPath(); g.moveTo(cx - 68, gy); g.lineTo(cx - 68, gy - 120); g.arc(cx, gy - 120, 68, PI, 0); g.lineTo(cx + 68, gy); g.closePath(); g.fill();
  g.strokeStyle = '#0E5A3E'; g.lineWidth = 16; circ(g, cx, gy - 150, 34); g.stroke(); g.fillStyle = COL.red; circ(g, cx, gy - 118, 9); g.fill();
  glow(g, cx, gy - 90, 220, '#FFB65C', 0.35 * lit);
  // roof (snow) + gable
  g.fillStyle = '#5E0F15'; g.beginPath(); g.moveTo(cx - 360, gy - 296); g.lineTo(cx, gy - 520); g.lineTo(cx + 360, gy - 296); g.closePath(); g.fill();
  g.fillStyle = lg(g, cx - 380, gy - 520, cx + 380, gy - 280, [[0, '#FFFFFF'], [0.55, '#E6EDF8'], [1, '#B9C6E0']]);
  g.beginPath(); g.moveTo(cx - 392, gy - 284); g.lineTo(cx, gy - 548); g.lineTo(cx + 392, gy - 284); g.lineTo(cx + 360, gy - 270); g.lineTo(cx, gy - 500); g.lineTo(cx - 360, gy - 270); g.closePath(); g.fill();
  // icicles
  g.fillStyle = 'rgba(220,240,255,0.9)'; for (let k = 0; k < 18; k++) { const x = cx - 340 + k * 40, y = gy - 276 + Math.abs(k - 8.5) * -3; g.beginPath(); g.moveTo(x - 6, y); g.lineTo(x, y + 18 + hash(k) * 22); g.lineTo(x + 6, y); g.fill(); }
  // round clock window in the gable
  const cy = gy - 390;
  g.fillStyle = lg(g, 0, cy - 80, 0, cy + 80, [[0, '#FFF0BE'], [1, COL.goldD]]); circ(g, cx, cy, 78); g.fill();
  g.fillStyle = rg(g, cx, cy, 5, 70, [[0, `rgba(255,236,190,${lit})`], [1, `rgba(255,170,80,${lit})`]]); circ(g, cx, cy, 66); g.fill();
  g.strokeStyle = '#5A3A10'; g.lineWidth = 5; for (let k = 0; k < 12; k++) { const a = k / 12 * TAU; g.beginPath(); g.moveTo(cx + Math.cos(a) * 54, cy + Math.sin(a) * 54); g.lineTo(cx + Math.cos(a) * 62, cy + Math.sin(a) * 62); g.stroke(); }
  const hA = -PI / 2 + TAU * (11.9 / 12) + t * 0.02, mA = -PI / 2 + TAU * (57 / 60) + t * 0.5;
  g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(hA) * 32, cy + Math.sin(hA) * 32); g.stroke();
  g.lineWidth = 5; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(mA) * 50, cy + Math.sin(mA) * 50); g.stroke();
  glow(g, cx, cy, 200, '#FFC97A', 0.35 * lit);
  // string lights along the eaves
  const cols = ['#FF4D4D', '#FFD54A', '#4DE39A', '#6FC3FF'];
  for (const sd of [-1, 1]) for (let k = 0; k < 13; k++) { const u = k / 12; const x = cx + sd * u * 372, y = gy - 540 + u * 250 + 10 + Math.sin(u * PI * 6) * 4; const on = 0.55 + 0.45 * Math.sin(t * 4 + k * 1.7 + sd); g.fillStyle = cols[k % 4]; circ(g, x, y, 5); g.fill(); glow(g, x, y, 22, cols[k % 4], 0.7 * on); }
  // chimneys + smoke
  for (const [chx, chy] of [[cx - 200, gy - 470], [cx + 230, gy - 455]]) {
    g.fillStyle = '#6A2A20'; g.fillRect(chx - 22, chy - 60, 44, 90); g.fillStyle = '#F0F4FA'; rr(g, chx - 28, chy - 70, 56, 16, 6); g.fill();
    for (let p = 0; p < 6; p++) { const ph = (t * 0.35 + p / 6) % 1; g.fillStyle = `rgba(210,215,235,${0.32 * (1 - ph)})`; circ(g, chx + ph * 60 + Math.sin(ph * 6 + p) * 10, chy - 80 - ph * 220, 18 + ph * 42); g.fill(); }
  }
  // alarm beacon on the ridge
  const bx = cx, byy = gy - 560;
  g.fillStyle = '#2A2A30'; g.fillRect(bx - 18, byy - 6, 36, 22);
  const on = alarm > 0;
  g.fillStyle = on ? rg(g, bx, byy - 18, 2, 26, [[0, '#FFD0D0'], [0.4, '#FF2A2A'], [1, '#8A0000']]) : '#7A2A2A'; ell(g, bx, byy - 16, 20, 22); g.fill();
  if (on) {
    const ang = t * 7.5;
    g.save(); g.globalCompositeOperation = 'lighter';
    for (const off of [0, PI]) { const a = ang + off; const L = 900; g.fillStyle = rg(g, bx, byy - 16, 10, L, [[0, `rgba(255,40,40,${0.55 * alarm})`], [1, 'rgba(255,40,40,0)']]);
      g.beginPath(); g.moveTo(bx, byy - 16); g.arc(bx, byy - 16, L, a - 0.16, a + 0.16); g.closePath(); g.fill(); }
    g.restore();
    glow(g, bx, byy - 16, 140, '#FF3030', alarm * (0.6 + 0.4 * Math.sin(t * 15)));
  }
  // sign arch
  g.fillStyle = '#5A3418'; g.fillRect(cx - 230, gy - 40, 16, 40); g.fillRect(cx + 214, gy - 40, 16, 40);
}
function drawExterior(g, t, c, o = {}) {
  camT(g, c);
  drawSkyNight(g, t, o);
  if (o.moon) moon(g, o.moon[0], o.moon[1], o.moon[2] || 70);
  snowHills(g, 900, '#2E3A6E', '#1B2550', 3, 90, 5);
  g.fillStyle = 'rgba(230,238,255,0.55)'; for (let i = 0; i < 6; i++) { const x = -400 + i * 380; g.beginPath(); g.moveTo(x - 60, 830 - 40 * hash(i)); g.lineTo(x, 790 - 60 * hash(i)); g.lineTo(x + 50, 830 - 40 * hash(i)); g.closePath(); g.fill(); }
  snowHills(g, 1010, '#CBD6EE', '#9FB0D6', 5, 60, 6);
  // ground snow field
  g.fillStyle = lg(g, 0, 1040, 0, 2100, [[0, '#B9C7E6'], [0.4, '#DCE5F5'], [1, '#EEF3FB']]); g.fillRect(-1200, 1040, 3600, 1600);
  // distant trees + cabins
  for (let i = 0; i < 22; i++) { const x = -300 + i * 80 + hash(i) * 30; if (Math.abs(x - 540) < 470) continue; pine(g, x, 1060 + hash(i + 9) * 30, 110 + hash(i + 3) * 60, '#123F37', true, 0, t, i); }
  cabin(g, 90, 1200, 130, 90, '#6A3A24', t, 1); cabin(g, 990, 1190, 120, 86, '#6A3A24', t, 2);
  factory(g, t, o.alarm || 0, o.lit ?? 1);
  // path + lamp posts
  g.fillStyle = lg(g, 0, 1250, 0, 2000, [[0, 'rgba(150,165,205,0.35)'], [1, 'rgba(170,185,220,0.25)']]); g.beginPath(); g.moveTo(480, 1250); g.lineTo(600, 1250); g.quadraticCurveTo(700, 1600, 760, 2000); g.lineTo(320, 2000); g.quadraticCurveTo(400, 1600, 480, 1250); g.closePath(); g.fill(); g.fillStyle = 'rgba(255,214,150,0.16)'; ell(g, 540, 1300, 160, 40); g.fill();
  for (const [lx, ly, s] of [[400, 1330, 1], [700, 1330, 1], [330, 1560, 1.4], [790, 1560, 1.4]]) { g.fillStyle = '#20232E'; g.fillRect(lx - 4 * s, ly - 120 * s, 8 * s, 120 * s); g.fillStyle = '#FFE2A8'; circ(g, lx, ly - 124 * s, 10 * s); g.fill(); glow(g, lx, ly - 124 * s, 90 * s, '#FFC36B', 0.55); g.fillStyle = 'rgba(255,200,120,0.18)'; ell(g, lx, ly + 4, 70 * s, 18 * s); g.fill(); }
  // foreground trees with lights
  pine(g, 60, 1720, 520, '#0F4A3B', true, 16, t, 41); pine(g, 1030, 1760, 560, '#0F4A3B', true, 18, t, 42);
  pine(g, -60, 1950, 700, '#0C3E32', true, 0, t, 43); pine(g, 1160, 1980, 720, '#0C3E32', true, 0, t, 44);
}

// ---------------- interior: the gift factory hall (world 2000 x 2400) ----------------
const INT = {};
function giftBox(g, x, y, w, h, col, rib, lidUp = 0) {
  g.fillStyle = lg(g, x - w / 2, 0, x + w / 2, 0, [[0, shade(col, 0.15)], [1, shade(col, -0.35)]]); g.fillRect(x - w / 2, y - h, w, h);
  g.fillStyle = shade(col, 0.25); g.fillRect(x - w / 2 - 4, y - h - 10 - lidUp, w + 8, 16);
  g.fillStyle = rib; g.fillRect(x - w * 0.07, y - h - 10 - lidUp, w * 0.14, h + 10 + lidUp); g.fillRect(x - w / 2, y - h * 0.55, w, w * 0.1);
  g.fillStyle = rib; ell(g, x - w * 0.14, y - h - 16 - lidUp, w * 0.16, w * 0.09, -0.4); g.fill(); ell(g, x + w * 0.14, y - h - 16 - lidUp, w * 0.16, w * 0.09, 0.4); g.fill();
}
function buildInterior() {
  INT.back = mk(2000, 1560, (g) => {
    // wall
    g.fillStyle = lg(g, 0, 0, 0, 1560, [[0, '#3A2014'], [0.5, '#6A3A22'], [1, '#4A2816']]); g.fillRect(0, 0, 2000, 1560);
    for (let k = 0; k < 40; k++) { g.fillStyle = `rgba(0,0,0,${0.06 + 0.06 * hash(k)})`; g.fillRect(k * 50, 0, 3, 1560); }
    // windows (night outside)
    for (const wx of [430, 1570]) {
      g.fillStyle = '#2A170C'; g.beginPath(); g.moveTo(wx - 150, 960); g.lineTo(wx - 150, 560); g.arc(wx, 560, 150, PI, 0); g.lineTo(wx + 150, 960); g.closePath(); g.fill();
      g.save(); g.beginPath(); g.moveTo(wx - 128, 940); g.lineTo(wx - 128, 560); g.arc(wx, 560, 128, PI, 0); g.lineTo(wx + 128, 940); g.closePath(); g.clip();
      g.fillStyle = lg(g, 0, 420, 0, 940, [[0, '#0B1538'], [1, '#3A4A86']]); g.fillRect(wx - 140, 400, 280, 560);
      g.fillStyle = '#DDE6F7'; g.beginPath(); g.moveTo(wx - 140, 940); g.lineTo(wx - 140, 860); g.quadraticCurveTo(wx, 820, wx + 140, 870); g.lineTo(wx + 140, 940); g.fill();
      pine(g, wx - 60, 880, 130, '#163F3A'); pine(g, wx + 70, 890, 100, '#163F3A');
      g.restore();
      g.strokeStyle = '#2A170C'; g.lineWidth = 12; g.beginPath(); g.moveTo(wx, 420); g.lineTo(wx, 940); g.moveTo(wx - 128, 700); g.lineTo(wx + 128, 700); g.stroke();
      g.fillStyle = '#EEF3FA'; rr(g, wx - 160, 950, 320, 22, 8); g.fill();
    }
    // shelves with toys (left)
    g.fillStyle = '#3B2112'; g.fillRect(40, 1000, 300, 520);
    for (let r = 0; r < 4; r++) { g.fillStyle = '#7A4A28'; g.fillRect(30, 1010 + r * 130, 320, 16); for (let k = 0; k < 4; k++) { const cols = [COL.red, COL.green2, COL.gold, '#4A7FD9']; giftBox(g, 80 + k * 72, 1010 + r * 130, 54, 50 + hash(r * 4 + k) * 40, cols[(r + k) % 4], k % 2 ? COL.gold : '#FFFFFF'); } }
    // posts & beams
    g.fillStyle = lg(g, 0, 0, 60, 0, [[0, '#5A331C'], [1, '#2E1A0E']]);
    for (const px of [180, 700, 1300, 1820]) { g.save(); g.translate(px, 0); g.fillRect(-30, 0, 60, 1560); g.restore(); }
    g.fillStyle = lg(g, 0, 220, 0, 290, [[0, '#6A3D22'], [1, '#2E1A0E']]); g.fillRect(0, 220, 2000, 70);
    g.strokeStyle = '#3E2414'; g.lineWidth = 34; for (const [a, b] of [[180, 700], [700, 1300], [1300, 1820]]) { g.beginPath(); g.moveTo(a, 290); g.lineTo((a + b) / 2, 60); g.lineTo(b, 290); g.stroke(); }
    // garlands
    for (const [a, b] of [[180, 700], [700, 1300], [1300, 1820]]) { g.strokeStyle = '#0E4A35'; g.lineWidth = 22; g.beginPath(); g.moveTo(a, 300); g.quadraticCurveTo((a + b) / 2, 420, b, 300); g.stroke(); g.strokeStyle = '#16704F'; g.lineWidth = 10; g.stroke(); }
    // floor shadow line
    g.fillStyle = lg(g, 0, 1460, 0, 1560, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,0.4)']]); g.fillRect(0, 1460, 2000, 100);
  });
  INT.floor = mk(2000, 900, (g) => {
    g.fillStyle = lg(g, 0, 0, 0, 900, [[0, '#5A3420'], [1, '#2A160C']]); g.fillRect(0, 0, 2000, 900);
    g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 3;
    for (let k = -20; k <= 40; k++) { g.beginPath(); g.moveTo(1000 + k * 30, 0); g.lineTo(1000 + k * 140, 900); g.stroke(); }
    for (let r = 1; r < 9; r++) { const y = Math.pow(r / 9, 1.6) * 900; g.beginPath(); g.moveTo(0, y); g.lineTo(2000, y); g.stroke(); }
    g.fillStyle = rg(g, 1000, 120, 50, 1100, [[0, 'rgba(255,180,90,0.22)'], [1, 'rgba(255,180,90,0)']]); g.fillRect(0, 0, 2000, 900);
  });
  // big tree
  INT.tree = mk(700, 1000, (g) => {
    const x = 350, y = 960, h = 900;
    g.fillStyle = '#4A2A16'; g.fillRect(x - 30, y - 80, 60, 80);
    g.fillStyle = COL.red; rr(g, x - 90, y - 60, 180, 70, 10); g.fill();
    for (let k = 0; k < 6; k++) { const yy = y - 60 - k * 135, ww = 300 * (1 - k * 0.15), hh = 230;
      g.fillStyle = lg(g, x - ww, 0, x + ww, 0, [[0, '#1B7A55'], [0.5, '#0F5A40'], [1, '#062E21']]);
      g.beginPath(); g.moveTo(x, yy - hh); g.quadraticCurveTo(x + ww * 0.6, yy - hh * 0.3, x + ww, yy); g.quadraticCurveTo(x, yy + 30, x - ww, yy); g.quadraticCurveTo(x - ww * 0.6, yy - hh * 0.3, x, yy - hh); g.fill(); }
    // garland swirls
    g.strokeStyle = COL.gold; g.lineWidth = 6; for (let k = 0; k < 5; k++) { const yy = y - 140 - k * 150, ww = 250 * (1 - k * 0.17); g.beginPath(); g.moveTo(x - ww, yy - 20); g.quadraticCurveTo(x, yy + 40, x + ww, yy - 60); g.stroke(); }
    // ornaments
    const oc = [COL.red2, COL.gold, '#E9EEF6', '#3C7BE0'];
    for (let i = 0; i < 34; i++) { const v = hash2(5, i), u = hash2(i, 6) - 0.5; const yy = y - 120 - v * 700, ww = 270 * (1 - v * 0.9); const xx = x + u * 2 * ww; const c = oc[i % 4]; g.fillStyle = rg(g, xx - 5, yy - 5, 1, 16, [[0, '#FFFFFF'], [0.3, c], [1, shade(c, -0.5)]]); circ(g, xx, yy, 12); g.fill(); }
  });
}
INT.lightsPts = (() => { const pts = []; for (const [a, b] of [[180, 700], [700, 1300], [1300, 1820]]) for (let k = 0; k <= 14; k++) { const u = k / 14; pts.push([lerp(a, b, u), 300 + Math.sin(u * PI) * 120 * 1.0 * (1 - 0) - (1 - Math.sin(u * PI)) * 0 + 10]); } return pts; })();
// countdown board
function countdownBoard(g, t, x, y, secs, alarm, done) {
  g.fillStyle = '#2A170C'; rr(g, x - 300, y - 150, 600, 300, 26); g.fill();
  g.fillStyle = lg(g, 0, y - 136, 0, y + 136, [[0, '#7A4A28'], [1, '#4A2814']]); rr(g, x - 286, y - 136, 572, 272, 18); g.fill();
  g.fillStyle = '#0A0A10'; rr(g, x - 250, y - 60, 500, 170, 14); g.fill();
  txt(g, 'DEADLINE · คืนนี้ 24:00', x, y - 82, { size: 40, weight: 800, fill: COL.gold2 });
  if (done) { txt(g, 'ส่งครบแล้ว ✓', x, y + 66, { size: 80, weight: 800, fill: '#5EF0A8', shadow: 'rgba(80,255,170,0.75)', shadowBlur: 26, shadowY: 0 }); return; }   // after the delivery night
  const s = Math.max(0, secs); const hh = Math.floor(s / 3600), mm = Math.floor(s / 60) % 60, ss = Math.floor(s) % 60;
  const str = `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`;
  const red = alarm > 0 ? (0.75 + 0.25 * Math.sin(t * 12)) : 0.9;
  txt(g, str, x, y + 78, { size: 140, fam: 'Bebas', weight: 400, fill: `rgba(255,${alarm > 0 ? 60 : 200},${alarm > 0 ? 60 : 120},${red})`, ls: 8, shadow: alarm > 0 ? 'rgba(255,40,40,0.9)' : 'rgba(255,200,120,0.6)', shadowBlur: 30, shadowY: 0 });
}
// modes: chaos | calm | dark | orderly
function drawInteriorBack(g, t, c, mode = 'calm', o = {}) {
  if (!INT.back) buildInterior();
  camT(g, c);
  g.fillStyle = '#1A0E08'; g.fillRect(-600, -600, 3200, 3600);
  g.drawImage(INT.back, 0, 0);
  g.drawImage(INT.floor, 0, 1500);
  g.drawImage(INT.tree, 1350, 560);
  const dark = mode === 'dark' ? (o.dark ?? 1) : 0;
  // string lights
  const cols = ['#FF4D4D', '#FFD54A', '#4DE39A', '#6FC3FF', '#FFFFFF'];
  INT.lightsPts.forEach(([x, y], i) => { const on = (0.55 + 0.45 * Math.sin(t * 3.2 + i * 1.9)) * (1 - dark); g.fillStyle = cols[i % 5]; circ(g, x, y, 7); g.fill(); glow(g, x, y, 34, cols[i % 5], 0.75 * on); });
  // tree lights
  for (let i = 0; i < 40; i++) { const v = hash2(8, i), u = hash2(i, 9) - 0.5; const yy = 560 + 960 - 120 - v * 760, ww = 280 * (1 - v * 0.9); const xx = 1350 + 350 + u * 2 * ww; const on = (0.5 + 0.5 * Math.sin(t * 2.5 + i * 2.1)) * (1 - dark); glow(g, xx, yy, 26, cols[i % 4], 0.8 * on); }
  // star on top
  g.fillStyle = lg(g, 0, 560 + 20, 0, 560 + 120, [[0, '#FFF3C4'], [1, COL.goldD]]); star(g, 1700, 600, 52, 22); g.fill(); glow(g, 1700, 600, 160, '#FFD978', 0.6 * (1 - dark * 0.7) + 0.1 * Math.sin(t * 2));
  // moonlight shafts from the windows + dust motes
  if (!dark) { g.save(); g.globalCompositeOperation = 'lighter';
    for (const wx of [430, 1570]) { g.fillStyle = lg(g, wx, 500, wx + 300, 1900, [[0, 'rgba(150,180,255,0.10)'], [1, 'rgba(150,180,255,0)']]); g.beginPath(); g.moveTo(wx - 120, 520); g.lineTo(wx + 120, 520); g.lineTo(wx + 520, 1900); g.lineTo(wx + 120, 1900); g.closePath(); g.fill(); }
    for (let i = 0; i < 46; i++) { const x = (hash(i) * 2000 + t * 12 * (hash(i + 3) - 0.5) * 4 + 2000) % 2000, y = 400 + (hash(i + 7) * 1500 + t * 18) % 1500; g.fillStyle = `rgba(255,236,200,${0.25 * (0.5 + 0.5 * Math.sin(t * 2 + i))})`; circ(g, x, y, 2 + 2 * hash(i + 9)); g.fill(); }
    g.restore(); }
  // countdown board
  countdownBoard(g, t, 1000, 560, o.secs ?? (5 * 3600 + 42 * 60 + 18 - t), mode === 'chaos' ? 1 : 0, o.done);
  // conveyor (mid-ground)
  conveyor(g, t, o.belt ?? 1, mode);
  // alarm beacons
  for (const bx of [700, 1300]) {
    g.fillStyle = '#26262C'; g.fillRect(bx - 22, 330, 44, 24);
    const on = mode === 'chaos';
    g.fillStyle = on ? rg(g, bx, 318, 2, 30, [[0, '#FFD0D0'], [0.4, '#FF2A2A'], [1, '#8A0000']]) : '#5A2020'; ell(g, bx, 318, 24, 26); g.fill();
    if (on) { const a = t * 6 + (bx > 1000 ? PI : 0); g.save(); g.globalCompositeOperation = 'lighter';
      for (const off of [0, PI]) { const aa = a + off; g.fillStyle = rg(g, bx, 318, 10, 1300, [[0, 'rgba(255,40,40,0.5)'], [1, 'rgba(255,40,40,0)']]); g.beginPath(); g.moveTo(bx, 318); g.arc(bx, 318, 1300, aa - 0.2, aa + 0.2); g.closePath(); g.fill(); }
      g.restore(); glow(g, bx, 318, 160, '#FF3030', 0.6 + 0.4 * Math.sin(t * 14)); }
  }
  if (mode === 'chaos') { g.save(); g.globalCompositeOperation = 'multiply'; g.fillStyle = `rgba(255,${165 + 45 * Math.sin(t * 13)},${150 + 45 * Math.sin(t * 13)},1)`; g.fillRect(-600, -600, 3200, 3600); g.restore(); }
  if (dark) { g.fillStyle = `rgba(4,6,14,${0.86 * dark})`; g.fillRect(-600, -600, 3200, 3600); }
  if (mode === 'orderly') { g.save(); g.globalCompositeOperation = 'soft-light'; g.fillStyle = 'rgba(255,214,140,0.35)'; g.fillRect(-600, -600, 3200, 3600); g.restore(); }
}
function conveyor(g, t, speed, mode) {
  const y = 1640;
  g.fillStyle = '#2A2A30'; g.fillRect(-100, y - 10, 2200, 70);
  g.fillStyle = lg(g, 0, y - 30, 0, y, [[0, '#3C3C44'], [1, '#1A1A20']]); g.fillRect(-100, y - 34, 2200, 30);
  g.fillStyle = '#55555E'; for (let k = 0; k < 46; k++) { const x = ((k * 50 + t * 160 * speed) % 2300) - 150; circ(g, x, y + 24, 12); g.fill(); }
  for (const lx of [100, 600, 1100, 1600]) { g.fillStyle = '#1A1A20'; g.fillRect(lx, y + 50, 26, 140); }
  // gifts riding the belt
  const cols = [COL.red, COL.green2, COL.gold, '#4A7FD9', '#E9EEF6'];
  for (let k = 0; k < 9; k++) { const x = ((k * 260 + t * 160 * speed) % 2340) - 170; const w = 90 + hash(k) * 40; giftBox(g, x, y - 34, w, 70 + hash(k + 4) * 40, cols[k % 5], k % 2 ? COL.gold : '#FFFFFF'); }
}
// blurry foreground gift piles for depth
function drawInteriorFront(g, t, c, o = {}) {
  camT(g, c);
  g.save(); g.filter = `blur(${o.blur ?? 10}px)`;
  const cols = [COL.red, COL.green2, COL.gold, '#4A7FD9'];
  const piles = o.piles || [[150, 2300], [1850, 2320]];
  for (const [px, py] of piles) for (let k = 0; k < 6; k++) giftBox(g, px + (k % 3 - 1) * 170 + hash(k + px) * 30, py - Math.floor(k / 3) * 150, 160, 150, cols[(k + px) % 4], k % 2 ? COL.gold : '#FFFFFF');
  g.restore();
}
