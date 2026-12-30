// ---------- presenter performance + shots ----------
// gesture library (right arm; the left arm mirrors x and hrot). l1/l2 shorten the arm to fake foreshortening.
const GEST = {
  rest:    { t: [215, -30], pose: 'relax', hrot: 0 },
  wave:    { t: [310, -440], pose: 'open', hrot: -0.15, l1: 220, l2: 200, wave: 0.2 },
  chest:   { t: [175, -395], pose: 'open', hrot: 0.45, l1: 205, l2: 158 },
  chest2:  { t: [200, -365], pose: 'open', hrot: 0.3, l1: 205, l2: 158 },
  shrug:   { t: [330, -200], pose: 'open', hrot: 1.0 },
  offer:   { t: [330, -385], pose: 'open', hrot: 0.25, l1: 225, l2: 200 },
  pointPh: { t: [290, -640], pose: 'point', hrot: 0.5, l1: 165, l2: 215 },
  pointUp: { t: [320, -650], pose: 'point', hrot: 0, l1: 160, l2: 222 },
  thumbHi: { t: [300, -600], pose: 'thumb', hrot: -0.7, l1: 160, l2: 205 },
};
const gk = (t, side, name, dur) => { const G = GEST[name]; return { t0: t, tg: [G.t[0] * side, G.t[1]], pose: G.pose, hrot: (G.hrot || 0) * side, dur: dur || 0.42, l1: G.l1 || 238, l2: G.l2 || 222, wave: G.wave || 0 }; };
const GR = [gk(0, 1, 'wave'), gk(1.75, 1, 'chest'), gk(2.95, 1, 'chest2'), gk(4.15, 1, 'shrug'), gk(4.95, 1, 'rest'),
  gk(11.35, 1, 'shrug'), gk(13.5, 1, 'chest'), gk(14.3, 1, 'offer'),
  gk(29.3, 1, 'rest'), gk(31.2, 1, 'pointPh'),
  gk(44.25, 1, 'chest'), gk(45.65, 1, 'pointUp'), gk(48.3, 1, 'chest2'), gk(49.4, 1, 'thumbHi')];
const GL = [gk(0, -1, 'rest'), gk(2.95, -1, 'chest2'), gk(4.15, -1, 'shrug'), gk(4.95, -1, 'rest'),
  gk(11.35, -1, 'shrug'), gk(13.5, -1, 'rest'),
  gk(29.3, -1, 'chest'), gk(31.2, -1, 'rest'),
  gk(44.25, -1, 'rest'), gk(48.3, -1, 'chest2'), gk(49.4, -1, 'rest')];
// face keys
const FKS = [
  [0, { smile: 0.75, brow: 0.4, browTilt: 0, lookX: 0, lookY: 0, turn: 0, shrug: 0 }],
  [1.85, { smile: 0.35, brow: 0.5 }], [3.6, { brow: 0.85, browTilt: 0.1, smile: 0.25 }], [4.15, { shrug: 0.45 }], [4.9, { brow: 0.3, browTilt: 0, smile: 0.5, shrug: 0 }],
  [11.3, { smile: 0.3, brow: 0.45, browTilt: 0.65, shrug: 0.45 }], [13.5, { smile: 0.7, brow: 0.4, browTilt: 0, shrug: 0 }], [14.3, { lookX: 0.55, turn: 0.22 }],
  [29.3, { smile: 0.5, brow: 0.3, lookX: 0, turn: 0 }], [31.2, { smile: 0.6, lookX: 0.75, turn: 0.3, brow: 0.45 }], [32.6, { lookX: 0.1, turn: 0.08 }],
  [44.2, { smile: 0.72, brow: 0.4, lookX: 0, turn: 0, lookY: 0 }], [45.65, { lookY: -0.45, lookX: 0.25 }], [46.5, { lookY: 0, lookX: 0 }], [48.3, { smile: 0.8 }], [49.45, { smile: 0.95, brow: 0.5 }],
];
function armAt(t, K) {
  let i = 0; while (i + 1 < K.length && K[i + 1].t0 <= t) i++;
  const cur = K[i], prev = K[Math.max(0, i - 1)]; const u = i === 0 ? 1 : ioS(clamp((t - cur.t0) / cur.dur));
  let hrot = lerp(prev.hrot, cur.hrot, u); const wv = lerp(prev.wave, cur.wave, u); if (wv) hrot += wv * Math.sin(t * TAU * 2.3);
  return { t: lerpPt(prev.tg, cur.tg, u), pose: u < 0.5 ? prev.pose : cur.pose, hrot, l1: lerp(prev.l1, cur.l1, u), l2: lerp(prev.l2, cur.l2, u), active: cur.pose !== 'relax' || u < 1 };
}
function faceAt(t) {
  const out = {};
  for (const p of ['smile', 'brow', 'browTilt', 'lookX', 'lookY', 'turn', 'shrug']) {
    const ks = FKS.filter(k => k[1][p] !== undefined); let i = 0; while (i + 1 < ks.length && ks[i + 1][0] <= t) i++;
    const cur = ks[i], prev = ks[Math.max(0, i - 1)]; const u = i === 0 ? 1 : ioS(clamp((t - cur[0]) / 0.45));
    out[p] = lerp(prev[1][p], cur[1][p], u);
  }
  return out;
}
function presenter(g, t, o) {
  const L = lip(t), en = energy(t), f = faceAt(t);
  const aL = armAt(t, GL), aR = armAt(t, GR);
  const beat = en * 16, wobx = wob(t, 0.6, 1) * 6;
  const hand = (a, side) => ({ t: [a.t[0] + (a.active ? wob(t, 0.9, side + 3) * 6 : 0), a.t[1] - (a.active ? beat : 0) + (a.active ? wob(t, 0.7, side + 7) * 5 : 0)], pose: a.pose, hrot: a.hrot, l1: a.l1, l2: a.l2 });
  drawPresenter(g, {
    x: o.x, y: o.y, s: o.s, lean: wob(t, 0.18, 2) * 0.012 + (o.lean || 0), breath: 0.5 + 0.5 * Math.sin(t * 1.55), shrug: f.shrug,
    head: { x: wobx + f.turn * 10, y: -en * 9 + Math.sin(t * 1.7) * 2, tilt: wob(t, 0.35, 4) * 0.035 + f.turn * 0.04 },
    face: { o: L.o, w: L.w, smile: f.smile * (L.talking ? 0.55 : 1), brow: f.brow + en * 0.25, browTilt: f.browTilt, lookX: f.lookX + wob(t, 0.25, 9) * 0.12, lookY: f.lookY, turn: f.turn, blink: blinkAt(t, 3) },
    L: hand(aL, -1), R: hand(aR, 1), rim: o.rim, rim2: o.rim2,
  });
}

// ---------------------------------- SHOT 1: hook ----------------------------------
function shotHook(g, t) {
  const push = 1 + t * 0.006; g.save(); g.translate(540, 960); g.scale(push, push); g.translate(-540, -960);
  bgStudio(g, t, { sx: 540, sy: 900 });
  goldTitle(g, '2027', 540, 760, 330, { weight: 900, alpha: 0.16 + 0.03 * Math.sin(t * 2), glowBlur: 60, ls: 18 });
  const fl = (i, x, y) => [x + Math.sin(t * 0.9 + i * 1.7) * 12, y + Math.cos(t * 1.1 + i) * 14];
  const items = [['card', 175, 760, COL.gold], ['car', 900, 690, COL.em2], ['bank', 165, 1120, '#7FB4FF'], ['bill', 905, 1080, COL.gold]];
  items.forEach(([k, x, y, c], i) => { const [px, py] = fl(i, x, y); const pop = t > 3.0 && t < 3.6 ? 0.12 * Math.sin((t - 3) / 0.6 * PI) : 0; iconBadge(g, k, px, py, 0.92 + 0.05 * Math.sin(t * 2 + i) + pop, 1, c, Math.sin(t + i) * 0.06); });
  const tags = [['บัตรเครดิต', '฿48,500', 250, 560], ['ผ่อนรถยนต์', '฿315,200', 830, 480], ['สินเชื่อส่วนบุคคล', '฿86,400', 215, 940], ['ผ่อนสินค้า', '฿18,000', 865, 905]];
  tags.forEach(([l, a, x, y], i) => { const [px, py] = fl(i + 5, x, y); amountTag(g, l, a, px, py, 0.82, 0.92); });
  presenter(g, t, { x: 540, y: 1790, s: 1.27 });
  g.restore();
  g.save(); g.font = MO(30, 700); g.letterSpacing = '9px'; g.textAlign = 'center'; g.fillStyle = COL.gold2; g.fillText('NEW YEAR 2027', 540, 236);
  g.font = MO(24, 600); g.letterSpacing = '7px'; g.fillStyle = 'rgba(255,255,255,0.8)'; g.fillText('NEW FINANCIAL START', 540, 276); g.restore();
  g.fillStyle = lg(g, 360, 0, 720, 0, [[0, rgba(COL.gold, 0)], [0.5, rgba(COL.gold, 0.8)], [1, rgba(COL.gold, 0)]]); g.fillRect(360, 292, 360, 2);
  const qa = seg(t, 3.05, 3.3) * (1 - seg(t, 4.85, 5.05));
  if (qa > 0) { const sc = outBack(seg(t, 3.05, 3.4), 2); g.save(); g.translate(540, 420); g.scale(sc, sc); g.globalAlpha = qa;
    glass(g, -250, -62, 500, 124, 34, { c1: COL.gold, c2: COL.gold, fill: lg(g, 0, -62, 0, 62, [[0, 'rgba(48,36,10,0.94)'], [1, 'rgba(22,16,6,0.95)']]) });
    txt(g, 'หนี้ทั้งหมด', -110, 16, { size: 42, weight: 700, fill: '#FFFFFF', fam: 'Kanit' }); txt(g, '฿ ???,???', 108, 18, { size: 48, weight: 800, fill: COL.gold2, fam: 'Kanit' }); g.restore(); }
}

// ---------------------------------- SHOT 2: pain ----------------------------------
const BILLS = [
  { x: 210, y: 470, r: -0.22, t: 5.12, amt: '฿9,850', due: 'ครบกำหนด 5 ม.ค.', title: 'ค่างวดรถ', col: '#1B3466' },
  { x: 860, y: 420, r: 0.18, t: 5.3, amt: '฿3,500', due: 'ครบกำหนด 25 ม.ค.', title: 'บัตรเครดิต', col: '#7A2E3A' },
  { x: 160, y: 1280, r: 0.15, t: 5.5, amt: '฿4,320', due: 'ครบกำหนด 15 ม.ค.', title: 'สินเชื่อ', col: '#22536B' },
  { x: 900, y: 1250, r: -0.16, t: 5.7, amt: '฿3,000', due: 'ครบกำหนด 10 ม.ค.', title: 'ผ่อนสินค้า', col: '#5A3A72' },
  { x: 560, y: 300, r: 0.05, t: 6.0, amt: '฿2,000', due: 'ครบกำหนด 28 ม.ค.', title: 'ยืมเงิน', col: '#3A5A2A' },
];
function shotPain(g, t) {
  const u = t - 5.05;
  g.save(); const z = 1.04 + u * 0.01; g.translate(540, 960); g.scale(z, z); g.rotate(Math.sin(t * 0.8) * 0.004); g.translate(-540, -960);
  bgStudio(g, t, { sx: 540, sy: 900, k: 0.85, bk: 0.6 });
  g.fillStyle = rg(g, 540, 960, 300, 1200, [[0, 'rgba(120,10,30,0)'], [1, `rgba(120,10,30,${0.22 + 0.08 * Math.sin(t * 6)})`]]); g.fillRect(0, 0, W, H);
  BILLS.forEach((b, i) => {
    const k = seg(t, b.t, b.t + 0.45); if (k <= 0) return; const e = outBack(k, 1.3);
    const sx = b.x < 540 ? -300 : 1380; const x = lerp(sx, b.x, e) + Math.sin(t * 1.3 + i) * 8, y = lerp(b.y - 200, b.y, e) + Math.cos(t + i) * 8;
    billPaper(g, x, y, 0.82, b.r + (1 - e) * 0.8 * (i % 2 ? 1 : -1), 1, b);
  });
  stickyNote(g, 820, 820 + Math.sin(t * 1.4) * 8, 0.95 * outBack(seg(t, 6.2, 6.6)), 0.12, seg(t, 6.2, 6.4), 'ครบกำหนด|วันไหนนะ?');
  stickyNote(g, 250, 900 + Math.cos(t * 1.2) * 8, 0.95 * outBack(seg(t, 7.0, 7.4)), -0.1, seg(t, 7.0, 7.2), 'จ่ายไปแล้ว|เท่าไหร่?', '#9FE8C8');
  const nums = ['฿9,850', '฿48,500', '16%', '฿86,400', '฿3,000', '18%', '฿315,200', '฿2,000', '฿4,320', '?'];
  nums.forEach((s, i) => { const a = seg(t, 5.4 + i * 0.22, 5.8 + i * 0.22) * 0.75; if (a <= 0) return; const x = 120 + hash(i + 3) * 840 + Math.sin(t * 0.7 + i) * 30, y = 360 + hash(i + 11) * 1080 + Math.cos(t * 0.6 + i * 2) * 26; txt(g, s, x, y, { size: 44 + hash(i) * 30, weight: 800, fill: s === '?' ? COL.gold : 'rgba(255,255,255,0.55)', fam: 'Kanit', alpha: a }); });
  [[5.25, 330, 640], [5.75, 760, 610], [6.6, 470, 1180], [7.4, 690, 1200]].forEach(([t0, x, y]) => { const k = seg(t, t0, t0 + 0.25); if (k <= 0) return; const sc = outBack(k, 3);
    g.save(); g.translate(x, y); g.scale(sc, sc); g.fillStyle = '#E8495A'; g.shadowColor = 'rgba(232,73,90,0.7)'; g.shadowBlur = 24; circ(g, 0, 0, 34); g.fill(); g.shadowColor = 'transparent'; icon(g, 'bell', 0, 0, 40, '#FFFFFF', 9); g.restore(); });
  const ck = seg(t, 8.8, 9.2);
  if (ck > 0) { g.save(); g.translate(540, 1210); g.scale(outBack(ck), outBack(ck)); glow(g, 0, 0, 200, COL.gold, 0.25); glass(g, -90, -90, 180, 180, 90, { c1: COL.gold }); g.strokeStyle = '#FFFFFF'; g.lineWidth = 7; g.lineCap = 'round';
    circ(g, 0, 0, 62); g.stroke(); const a1 = (t - 8.8) * 9, a2 = (t - 8.8) * 0.75; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.sin(a1) * 48, -Math.cos(a1) * 48); g.stroke(); g.lineWidth = 9; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.sin(a2) * 32, -Math.cos(a2) * 32); g.stroke(); g.restore();
    const mo = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.'];
    for (let i = 0; i < 9; i++) { const tt = (t - 9.0) * 3.2 - i * 0.7; if (tt < 0 || tt > 2) continue; const a = Math.sin(tt / 2 * PI); txt(g, mo[i] + ' ' + (2027 + Math.floor(i / 4)), 540 + Math.cos(i * 2.1) * (140 + tt * 160), 1210 + Math.sin(i * 2.1) * (90 + tt * 120), { size: 34, weight: 700, fill: '#FFFFFF', fam: 'Kanit', alpha: a * 0.8 }); }
  }
  g.restore();
  const cards = [['จำวันครบกำหนดไม่ได้', 5.3, 600], ['ไม่รู้ยอดหนี้คงเหลือ', 6.95, 760], ['ไม่รู้ว่าผ่อนไปแล้วเท่าไหร่', 7.75, 920], ['ไม่รู้ว่าจะปลดหนี้ได้เมื่อไหร่', 8.85, 1060]];
  cards.forEach(([s, t0, y], i) => { const k = seg(t, t0, t0 + 0.3); if (k <= 0) return; const e = outBack(k, 1.7); const out = seg(t, 11.0, 11.42);
    painCard(g, s, 540 + (1 - e) * (i % 2 ? 300 : -300) + Math.sin(t * 2 + i) * 3, y, 0.9 * (0.8 + 0.2 * e) * (1 - out * 0.3), k * (1 - out)); });
}

// ---------------------------------- SHOT 3: presenter + suction into the palm orb ----------------------------------
const ORB = [912, 1165];
function shotPresenter2(g, t) {
  const u = t - 11.42;
  bgStudio(g, t, { sx: 520, sy: 900 });
  const suck = ioC(seg(t, 14.55, 15.6));
  BILLS.forEach((b, i) => {
    const a0 = i / BILLS.length * TAU + u * 0.25; const R = 420 + (i % 2) * 90;
    let x = 540 + Math.cos(a0) * R, y = 880 + Math.sin(a0) * R * 0.75;
    const ang = a0 + suck * 5, rr_ = (1 - suck) * R; if (suck > 0) { x = lerp(x, ORB[0] + Math.cos(ang) * rr_ * 0.6, suck); y = lerp(y, ORB[1] + Math.sin(ang) * rr_ * 0.5, suck); }
    billPaper(g, x, y, 0.55 * (1 - suck * 0.85), b.r + u * 0.2 + suck * 6, 0.55 * (1 - seg(t, 15.35, 15.62)), b);
  });
  ['฿9,850', '฿48,500', '฿86,400', '16%', '฿3,000', '฿2,000'].forEach((s, i) => { const a0 = i * 1.3 + u * 0.3; let x = 540 + Math.cos(a0) * 300, y = 760 + Math.sin(a0) * 380; x = lerp(x, ORB[0], suck); y = lerp(y, ORB[1], suck);
    txt(g, s, x, y, { size: 44 * (1 - suck * 0.7), weight: 800, fill: 'rgba(255,255,255,0.45)', fam: 'Kanit', alpha: 1 - seg(t, 15.3, 15.6) }); });
  presenter(g, t, { x: lerp(540, 450, ioS(seg(t, 13.4, 14.3))), y: 1790, s: 1.24 });
  // the orb rises from the open palm, swallows the bills, then flashes into the reveal
  const ca = seg(t, 14.45, 14.95);
  if (ca > 0) {
    const pulse = 1 + 0.12 * Math.sin(t * 12), oy = ORB[1] + (1 - outBack(ca, 1.5)) * 90;
    glow(g, ORB[0], oy, (150 + suck * 260) * pulse, COL.em2, 0.5 * ca); glow(g, ORB[0], oy, (56 + suck * 110) * pulse, '#FFFFFF', 0.7 * ca);
    rays(g, ORB[0], oy, 520 * suck, 18, suck, t * 0.8, COL.gold);
    g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = rgba(COL.gold2, 0.6 * ca); g.lineWidth = 3;
    for (let k = 0; k < 2; k++) { g.beginPath(); g.ellipse(ORB[0], oy, 74 + k * 18, 22 + k * 6, t * (1.6 + k) + k, 0, TAU); g.stroke(); }
    g.restore();
  }
  const fl = seg(t, 15.5, 15.75); if (fl > 0) { g.fillStyle = `rgba(230,255,245,${fl * 0.9})`; g.fillRect(0, 0, W, H); }
}

// ---------------------------------- SHOT 4: reveal ----------------------------------
const PHONE_DEMO = { cx: 540, cy: 846, k: 1.24 };
function shotReveal(g, t) {
  bgStudio(g, t, { sx: 540, sy: 760, k: 1.1, bk: 1.2 });
  rays(g, 540, 560, 900, 24, (1 - seg(t, 15.75, 17.2)) * 0.9 + 0.12, t * 0.12, COL.gold);
  const fl = 1 - seg(t, 15.75, 16.1); if (fl > 0) { g.fillStyle = `rgba(230,255,245,${fl * 0.85})`; g.fillRect(0, 0, W, H); }
  const toDemo = ioC(seg(t, 18.85, 19.55));
  const ta = seg(t, 15.85, 16.2) * (1 - toDemo);
  if (ta > 0) {
    const sc = lerp(1.25, 1, outC(seg(t, 15.85, 16.5)));
    g.save(); g.globalAlpha = ta; g.translate(540, 0);
    logoMark(g, 0, 330, 104 * outBack(seg(t, 15.85, 16.25), 2));
    goldTitle(g, 'DEBT MANAGEMENT', 0, 530, 86, { scale: sc, maxw: 960, shine: seg(t, 16.3, 17.3) });
    goldTitle(g, 'SYSTEM', 0, 622, 64, { scale: sc, ls: 30, grad: [[0, '#FFFFFF'], [1, '#CFE9FF']], glowCol: 'rgba(52,211,153,0.7)' });
    txt(g, 'ระบบบริหารจัดการหนี้สิน', 0, 712, { size: 46, weight: 600, fill: '#DCE8F7', fam: 'Kanit', alpha: seg(t, 17.55, 17.95) });
    g.restore();
  }
  const lapIn = outC(seg(t, 16.15, 17.0)), phIn = outC(seg(t, 16.45, 17.25));
  const la = lapIn * (1 - toDemo);
  if (la > 0) laptopMock(g, 520, 1080 + (1 - lapIn) * 260, 0.56, gg => drawRec(gg, 'd_reveal', tmap(t, [[16.25, 19.9, 0, 109]]), 1440, 900), { alpha: la });
  if (phIn > 0) {
    const p0 = { cx: 845, cy: 1160 + (1 - phIn) * 300, k: 0.56 };
    const cx = lerp(p0.cx, PHONE_DEMO.cx, toDemo), cy = lerp(p0.cy, PHONE_DEMO.cy, toDemo), k = lerp(p0.k, PHONE_DEMO.k, toDemo);
    const fr = t < 19.2 ? ['m_reveal', tmap(t, [[16.5, 19.3, 0, 83]])] : ['m_main', 0];
    phoneMock(g, cx, cy, k, gg => drawRec(gg, fr[0], fr[1], 390, 844), { alpha: phIn });
  }
}

// ---------------------------------- SHOT 5: demo ----------------------------------
const DEMO_MAP = [[19.55, 20.05, 0, 15], [20.05, 20.5, 15, 34], [20.5, 20.95, 34, 60], [20.95, 21.6, 60, 116], [21.6, 22.3, 116, 150], [22.3, 22.65, 150, 162],
  [22.65, 23.3, 162, 206], [23.3, 24.9, 206, 254], [24.9, 25.2, 254, 262], [25.2, 25.95, 262, 290], [25.95, 26.25, 290, 318], [26.25, 26.7, 318, 334],
  [26.7, 26.85, 348, 362], [26.85, 27.4, 362, 380], [27.4, 28.2, 380, 403], [28.2, 29.42, 403, 432]];
// zoom keys: [t, zoom, focusU, focusV] (focus in app CSS px)
const ZK = [[19.55, 1, 195, 422], [23.2, 1.06, 195, 410], [23.65, 1.42, 195, 352], [24.75, 1.45, 195, 352], [25.15, 1, 195, 422], [25.4, 1.05, 195, 420], [26.6, 1.08, 195, 420], [27.0, 1.22, 195, 372], [29.42, 1.25, 195, 372]];
function phoneCam(t) {
  let i = 0; while (i + 1 < ZK.length && ZK[i + 1][0] <= t) i++; const a = ZK[i], b = ZK[Math.min(i + 1, ZK.length - 1)];
  const u = b === a ? 0 : ioS(clamp((t - a[0]) / (b[0] - a[0]))); const z = lerp(a[1], b[1], u), fu = lerp(a[2], b[2], u), fv = lerp(a[3], b[3], u);
  const { cx, cy, k } = PHONE_DEMO; const F0 = [cx - 195 * k + fu * k, cy - 445 * k + (46 + fv) * k]; const kz = k * z; const m = clamp((z - 1) / 0.4);
  const F = [lerp(F0[0], 540, m), lerp(F0[1], 900, m)];
  return { cx: F[0] + 195 * kz - fu * kz, cy: F[1] + 445 * kz - (46 + fv) * kz, k: kz };
}
const STEPS = [[19.6, 22.25, '1', 'เพิ่มรายการหนี้'], [22.25, 23.65, '2', 'บันทึกการชำระเงิน'], [23.65, 25.15, '3', 'ดูยอดหนี้คงเหลือ'], [25.15, 26.65, '4', 'ตรวจสอบวันครบกำหนด'], [26.65, 29.42, '5', 'วางแผนปลดหนี้']];
const BENEFITS = [[24.0, 25.15, 'เห็นความคืบหน้า'], [25.75, 26.7, 'ลดโอกาสลืมกำหนดชำระ'], [27.9, 29.42, 'วางแผนการชำระได้ง่ายขึ้น']];
function stepTag(g, t) {
  const s = STEPS.find(x => t >= x[0] && t < x[1]); if (!s) return;
  const k = outBack(seg(t, s[0], s[0] + 0.22), 1.6), out = seg(t, s[1] - 0.1, s[1]);
  g.save(); g.translate(540, 236); g.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k); g.globalAlpha = seg(t, s[0], s[0] + 0.12) * (1 - out);
  g.font = TH(46, 700); const w = g.measureText(s[3]).width + 140;
  glass(g, -w / 2, -46, w, 92, 46, { c1: COL.gold, c2: COL.em2 });
  g.fillStyle = lg(g, 0, -28, 0, 28, [[0, '#FFE08A'], [1, '#E5A626']]); circ(g, -w / 2 + 50, 0, 28); g.fill();
  txt(g, s[2], -w / 2 + 50, 13, { size: 36, weight: 800, fill: '#1A1204', fam: 'Mont' });
  txt(g, s[3], -w / 2 + 92, 16, { size: 46, weight: 700, fill: '#FFFFFF', align: 'left', fam: 'Kanit' });
  g.restore();
}
function shotDemo(g, t) {
  bgStudio(g, t, { sx: 540, sy: 840, k: 0.95, bk: 0.7, grid: 0.6 });
  const cam = phoneCam(t), fi = tmap(t, DEMO_MAP);
  phoneMock(g, cam.cx, cam.cy, cam.k, gg => drawRec(gg, 'm_main', fi, 390, 844));
  stepTag(g, t);
  BENEFITS.forEach(([a, b, s]) => { const k = seg(t, a, a + 0.25); if (k <= 0 || t > b) return; benefitChip(g, s, 540, 1215, 0.92 * outBack(k, 1.8), k * (1 - seg(t, b - 0.12, b))); });
  if (t >= 26.65) smallNote(g, '*ประมาณการตามสมมติฐาน ไม่ใช่การรับประกันผล', 540, 1350, seg(t, 26.65, 26.9));
  else smallNote(g, 'ภาพหน้าจอจากระบบเดโม · ข้อมูลจำลอง', 540, 1350, 1 - seg(t, 26.5, 26.65));
}

// ---------------------------------- SHOT 6: presenter + dashboard ----------------------------------
function shotPresenter3(g, t) {
  bgStudio(g, t, { sx: 470, sy: 900 });
  const zk = ioC(seg(t, 31.55, 32.35));
  const k = lerp(0.93, 1.16, zk), cx = lerp(764, 716, zk), cy = lerp(880, 975, zk);
  const fr = t < 31.8 ? ['m_main', 432] : ['m_final', tmap(t, [[31.8, 34.6, 0, 84]])];
  phoneMock(g, cx, cy, k, gg => drawRec(gg, fr[0], fr[1], 390, 844));
  presenter(g, t, { x: 300, y: 1800, s: 1.1 });
  const ba = seg(t, 32.65, 32.9); if (ba > 0) benefitChip(g, 'รู้ยอดหนี้ของตัวเอง', 560, 300, 0.95 * outBack(ba, 1.8), ba * (1 - seg(t, 34.0, 34.12)));
  smallNote(g, 'ภาพหน้าจอจากระบบเดโม · ข้อมูลจำลอง', cx, 410, 1);
}

// ---------------------------------- SHOT 7: countdown + offer ----------------------------------
function badge50(g, x, y, sc, rot, glowA = 0.35) {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc); glow(g, 0, 0, 220, '#F26D6D', glowA);
  g.fillStyle = rg(g, -30, -30, 10, 150, [[0, '#FF8A7A'], [1, '#C8102E']]); star(g, 0, 0, 132, 112, 18); g.fill();
  g.strokeStyle = '#FFE08A'; g.lineWidth = 5; circ(g, 0, 0, 98); g.stroke();
  txt(g, 'ลด', 0, -26, { size: 40, weight: 800, fill: '#FFFFFF', fam: 'Kanit' }); txt(g, '50%', 0, 46, { size: 78, weight: 900, fill: '#FFFFFF', fam: 'Mont' });
  g.restore();
}
function shotOffer(g, t) {
  bgStudio(g, t, { sx: 540, sy: 820, k: 1.05, bk: 1.3, dust: 80 });
  const push = 1 + 0.025 * ioS(seg(t, 37.3, 44.32)); g.save(); g.translate(540, 1000); g.scale(push, push); g.translate(-540, -1000);
  // countdown dial 3-2-1
  const dA = seg(t, 34.12, 34.4) * (1 - seg(t, 36.1, 36.35));
  if (dA > 0) {
    const ds = 1 + seg(t, 36.1, 36.35) * 0.45, prog = clamp((t - 34.3) / 1.85);
    g.save(); g.translate(540, 760); g.scale(ds, ds); g.globalAlpha = dA; glow(g, 0, 0, 400, COL.gold, 0.12);
    for (let i = 0; i < 60; i++) { const a = i / 60 * TAU - PI / 2, major = i % 5 === 0, r0 = major ? 234 : 248, r1 = 266, lit = i / 60 < prog;
      g.strokeStyle = lit ? rgba(COL.gold2, 0.95) : 'rgba(255,255,255,0.18)'; g.lineWidth = major ? 6 : 3; g.lineCap = 'round';
      g.beginPath(); g.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); g.lineTo(Math.cos(a) * r1, Math.sin(a) * r1); g.stroke(); }
    g.strokeStyle = rgba(COL.gold, 0.35); g.lineWidth = 2; circ(g, 0, 0, 292); g.stroke();
    const ha = prog * TAU - PI / 2; g.fillStyle = '#FFF4D0'; g.shadowColor = COL.gold; g.shadowBlur = 20; circ(g, Math.cos(ha) * 280, Math.sin(ha) * 280, 9); g.fill(); g.shadowColor = 'transparent';
    g.restore();
    g.save(); g.globalAlpha = dA; g.font = MO(30, 700); g.letterSpacing = '10px'; g.textAlign = 'center'; g.fillStyle = COL.gold2; g.fillText('COUNTDOWN TO 2027', 545, 400); g.restore();
  }
  [[34.3, '3'], [34.95, '2'], [35.6, '1']].forEach(([t0, s]) => { const u = t - t0; if (u < 0 || u > 0.62) return; const k = outBack(clamp(u / 0.2), 2); const a = 1 - seg(u, 0.45, 0.62);
    g.save(); g.translate(540, 760); g.globalAlpha = a; goldTitle(g, s, 0, 120, 340 * k, { weight: 900 }); g.restore(); });
  // 2027 burst
  const b = seg(t, 36.15, 36.45);
  [[36.15, 260, 520, 3, COL.gold], [36.35, 820, 450, 7, COL.em2], [36.6, 540, 330, 11, '#FFF2C0'], [37.0, 180, 360, 13, COL.em2], [37.2, 900, 300, 17, COL.gold], [42.0, 230, 420, 19, COL.gold], [42.2, 860, 380, 23, COL.em2], [42.5, 540, 300, 29, COL.gold]].forEach(([t0, x, y, sd, c]) => firework(g, t, t0, x, y, sd, c, 280));
  if (b > 0) {
    const sc = lerp(1.6, 1, outBack(b, 1.4)), y = lerp(760, 470, ioC(seg(t, 37.2, 37.8))), s2 = lerp(1, 0.62, ioC(seg(t, 37.2, 37.8)));
    rays(g, 540, y, 700, 22, (1 - seg(t, 36.2, 38)) * 0.8, t * 0.2, COL.gold);
    g.save(); g.translate(540, y); g.scale(s2, s2);
    goldTitle(g, 'HAPPY NEW YEAR', 0, -150, 72, { ls: 16, scale: sc, grad: [[0, '#FFFFFF'], [1, '#FFE9B0']] });
    goldTitle(g, '2027', 0, 120, 300, { weight: 900, scale: sc, shine: seg(t, 36.5, 37.5), glowBlur: 70 });
    g.restore();
  }
  confettiGold(g, t, 36.2, 110, 4);
  // product + price card
  const pa = seg(t, 37.3, 37.7);
  if (pa > 0) {
    g.save(); g.globalAlpha = pa; const yo = (1 - outC(pa)) * 80;
    g.font = MO(40, 800); const tw = Math.min(700, g.measureText('DEBT MANAGEMENT SYSTEM').width), gx = 540 - (62 + 18 + tw) / 2;
    logoMark(g, gx + 31, 735 + yo, 62); txt(g, 'DEBT MANAGEMENT SYSTEM', gx + 80 + tw / 2, 748 + yo, { size: 40, weight: 800, fill: '#FFFFFF', fam: 'Mont', maxw: 700 });
    glass(g, 120, 820 + yo, 840, 540, 44, { c1: COL.gold, c2: COL.em2 });
    // regular price: shown, struck when the discount lands, then shrinks
    const sh = ioC(seg(t, 40.15, 40.55)), ps = lerp(1, 0.72, sh), py = lerp(1000, 978, sh) + yo;
    txt(g, 'ราคาปกติ', 540, lerp(900, 905, sh) + yo, { size: 40, weight: 600, fill: '#A9B8CE', fam: 'Kanit' });
    g.save(); g.translate(540, py); g.scale(ps, ps); g.globalAlpha *= seg(t, 37.95, 38.3) * lerp(1, 0.7, sh);
    txt(g, '580 บาท', 0, 0, { size: 92, weight: 800, fill: '#FFFFFF', fam: 'Kanit' });
    const st = ioC(seg(t, 39.95, 40.18)); if (st > 0) { g.strokeStyle = '#F26D6D'; g.lineWidth = 10; g.lineCap = 'round'; g.beginPath(); g.moveTo(-170, -24); g.lineTo(lerp(-170, 172, st), -24 - st * 6); g.stroke(); }
    g.restore();
    // special price
    const lp = seg(t, 41.6, 41.9); if (lp > 0) txt(g, 'ราคาพิเศษ', 540, 1105 + yo, { size: 42, weight: 700, fill: COL.em2, fam: 'Kanit', alpha: lp });
    const sp = seg(t, 42.0, 42.3);
    if (sp > 0) {
      const k = outBack(sp, 1.6);
      g.save(); g.translate(540, 1262 + yo); g.scale(k, k); rays(g, 0, -40, 420, 16, sp * (1 - seg(t, 43.1, 44.3)) * 0.7, t * 0.3, COL.gold);
      goldTitle(g, '290', -70, 0, 170, { weight: 900, shine: seg(t, 42.4, 43.3), glowBlur: 50 });
      txt(g, 'บาท', 150, -8, { size: 70, weight: 800, fill: COL.gold2, fam: 'Kanit' });
      g.restore();
    }
    g.restore();
  }
  // -50%: slams into the card, then flies to the corner
  const sIn = seg(t, 39.95, 40.12);
  if (sIn > 0) {
    const fly = ioC(seg(t, 41.25, 41.7)); const shake = t < 40.5 ? Math.sin((t - 39.95) * 70) * 10 * (1 - seg(t, 40.12, 40.5)) : 0;
    const sc = lerp(2.3, 1.25, outC(sIn)) * lerp(1, 0.66, fly) + (t > 40.12 && t < 41.25 ? 0.03 * Math.sin((t - 40.12) * 8) : 0);
    g.save(); g.globalAlpha = sIn; badge50(g, lerp(540, 840, fly) + shake, lerp(1215, 900, fly), sc, lerp(-0.08, -0.12, fly), 0.45 - fly * 0.1); g.restore();
    const sw = seg(t, 40.1, 40.6); if (sw > 0 && sw < 1) { g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = rgba('#FFD0C0', 0.6 * (1 - sw)); g.lineWidth = 8 * (1 - sw); circ(g, 540, 1215, 170 + sw * 260); g.stroke(); g.restore(); }
  }
  g.restore();
  confettiGold(g, t, 42.05, 120, 9);
}

// ---------------------------------- SHOT 8: CTA + end card ----------------------------------
function shotCTA(g, t) {
  bgStudio(g, t, { sx: 540, sy: 900, bk: 1.1 });
  [[44.6, 200, 420, 31, COL.gold], [45.3, 880, 360, 37, COL.em2], [50.2, 220, 360, 41, COL.gold], [50.6, 860, 330, 43, COL.em2]].forEach(([t0, x, y, sd, c]) => firework(g, t, t0, x, y, sd, c, 240));
  const end = ioC(seg(t, 48.35, 48.95));
  presenter(g, t, { x: 540, y: lerp(1840, 1880, end), s: lerp(1.15, 1.0, end) });
  // headline (L21-L22)
  const ha = seg(t, 44.45, 44.75) * (1 - seg(t, 48.3, 48.55));
  if (ha > 0) { g.save(); g.globalAlpha = ha; txt(g, 'สนใจระบบนี้?', 540, 300, { size: 74, weight: 800, fill: '#FFFFFF', fam: 'Kanit' });
    txt(g, 'คอมเมนต์คำว่า', 540, 388, { size: 52, weight: 600, fill: '#DCE8F7', fam: 'Kanit' }); g.restore(); }
  // comment bar types the keyword, then "sends" it
  const typed = [...'ปลดหนี้']; const tk = Math.floor(clamp((t - 46.35) / 0.55) * typed.length); const shown = typed.slice(0, tk).join('');
  const ca = seg(t, 45.75, 46.05) * (1 - seg(t, 48.2, 48.5));
  if (ca > 0) {
    const done = seg(t, 46.95, 47.15); if (done > 0) glow(g, 540, 525, 470, COL.gold, 0.28 * done * ca * (0.8 + 0.2 * Math.sin(t * 6)));
    commentBar(g, 540, 525, outBack(seg(t, 45.75, 46.1), 1.6), shown, Math.floor(t * 3) % 2 === 0 || tk < typed.length, ca);
    const press = seg(t, 47.35, 47.55); if (press > 0 && press < 1) { g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = rgba(COL.em2, 0.8 * (1 - press)); g.lineWidth = 6; circ(g, 870, 525, 44 + press * 50); g.stroke(); g.restore(); }
    for (let i = 0; i < 6; i++) { const u = t - 47.45 - i * 0.09; if (u < 0 || u > 1.2) continue; const x = 870 + Math.sin(i * 2.4 + u * 3) * 40, y = 470 - u * 260; const a = (1 - u / 1.2) * ca;
      g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(0.5 + u * 0.3, 0.5 + u * 0.3); g.fillStyle = i % 2 ? COL.gold : COL.em2; rr(g, -26, -20, 52, 36, 12); g.fill(); g.beginPath(); g.moveTo(-8, 16); g.lineTo(-14, 30); g.lineTo(4, 16); g.fill(); g.restore(); }
  }
  // end card
  const ea = seg(t, 48.55, 48.95);
  if (ea > 0) {
    g.save(); g.globalAlpha = ea;
    txt(g, 'เริ่มต้นปีใหม่', 540, 300, { size: 84, weight: 800, fam: 'Kanit', grad: [[0, '#FFF3C4'], [0.6, '#FFD45A'], [1, '#E9A21C']], shadow: 'rgba(242,193,78,0.45)', shadowBlur: 30, shadowY: 0 });
    txt(g, 'ด้วยแผนจัดการหนี้ที่ชัดเจน', 540, 396, { size: 56, weight: 700, fill: '#FFFFFF', fam: 'Kanit' });
    logoMark(g, 540, 520, 86);
    txt(g, 'DEBT MANAGEMENT SYSTEM', 540, 615, { size: 38, weight: 800, fill: '#FFFFFF', fam: 'Mont', maxw: 800 });
    const ck = seg(t, 49.0, 49.35); if (ck > 0) { g.save(); g.globalAlpha *= ck; g.translate(540, 742); g.font = TH(40, 600); const t1 = 'สนใจระบบ คอมเมนต์คำว่า', t2 = ' "ปลดหนี้"'; const w1 = g.measureText(t1).width; g.font = TH(44, 800); const w2 = g.measureText(t2).width; const w = w1 + w2 + 70;
      glass(g, -w / 2, -48, w, 96, 48, { c1: COL.gold, c2: COL.em2 }); txt(g, t1, -w / 2 + 35, 14, { size: 40, weight: 600, fill: '#FFFFFF', align: 'left', fam: 'Kanit' }); txt(g, t2, -w / 2 + 35 + w1, 15, { size: 44, weight: 800, fill: COL.gold2, align: 'left', fam: 'Kanit' }); g.restore(); }
    g.restore();
    const sf = seg(t, 49.6, 50.1);
    if (sf > 0) { g.save(); g.globalAlpha = sf; g.font = MO(30, 700); g.letterSpacing = '12px'; g.textAlign = 'center'; g.fillStyle = 'rgba(255,255,255,0.92)'; g.fillText('SMARTFLOW SYSTEMS', 546, 858);
      g.fillStyle = lg(g, 380, 0, 700, 0, [[0, rgba(COL.gold, 0)], [0.5, rgba(COL.gold, 0.9)], [1, rgba(COL.gold, 0)]]); g.fillRect(380, 880, 320, 2); g.restore(); }
  }
}

const SHOTS = [
  { a: 0, b: 5.05, fn: shotHook },
  { a: 5.05, b: 11.42, fn: shotPain },
  { a: 11.42, b: 15.75, fn: shotPresenter2 },
  { a: 15.75, b: 19.55, fn: shotReveal },
  { a: 19.55, b: 29.42, fn: shotDemo },
  { a: 29.42, b: 34.12, fn: shotPresenter3 },
  { a: 34.12, b: 44.32, fn: shotOffer },
  { a: 44.32, b: 60, fn: shotCTA },
];
// recorded frames needed at time t
function needFrames(t) {
  const n = [];
  if (t >= 15.75 && t < 19.55) { if (t >= 16.1) n.push(['d_reveal', tmap(t, [[16.25, 19.9, 0, 109]])]); if (t >= 16.4) n.push(t < 19.2 ? ['m_reveal', tmap(t, [[16.5, 19.3, 0, 83]])] : ['m_main', 0]); }
  else if (t >= 19.55 && t < 29.42) n.push(['m_main', tmap(t, DEMO_MAP)]);
  else if (t >= 29.42 && t < 34.12) n.push(t < 31.8 ? ['m_main', 432] : ['m_final', tmap(t, [[31.8, 34.6, 0, 84]])]);
  return n;
}
