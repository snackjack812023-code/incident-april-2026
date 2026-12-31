// ---------- TikTok cover 1080x1920 (same presenter, phone and demo screen as the ad) ----------
// Layout follows the earlier covers: title block in the upper half, presenter + phone in the lower half.
// Title, face, phone figures and product label stay inside the 3:4 profile-grid crop (y 240-1680),
// and clear of the play count TikTok prints over its bottom-left corner (about x < 420, y 1510-1640).
// Drawn at 2x and exported at 1x so thin lines and the small app text stay clean.
//   node render.js web/cover.html 30 --stills out/cover 0,10      0 = hook only, 10 = with the New Year price
//   python3 export_cover.py                                       2x stills -> 1080x1920 JPG
const SS = 2;
CANVAS.width = W * SS; CANVAS.height = H * SS;
for (const p of ['shadowBlur', 'shadowOffsetX', 'shadowOffsetY']) {   // canvas shadows ignore the transform: scale them by hand
  const d = Object.getOwnPropertyDescriptor(CanvasRenderingContext2D.prototype, p);
  Object.defineProperty(X, p, { get() { return d.get.call(this) / SS; }, set(v) { d.set.call(this, v * SS); }, configurable: true });
}
const COVER_REC = ['m_final', 83];                                     // last recorded frame: the overview screen after the payment
window.prepareFrame = async function () { await recLoad(...COVER_REC); };

const G_WHITE = [[0, '#FFFFFF'], [0.6, '#FFFFFF'], [1, '#D3E0F2']], G_GOLD = [[0, '#FFF6C8'], [0.45, '#FFD84A'], [0.62, '#F2A900'], [1, '#FFE27A']],
  G_RED = [[0, '#FFA08F'], [0.5, '#FF4D57'], [1, '#DC1F38']];
// title lines made of coloured parts. Pass 0 = dark outlines of every line, pass 1 = fills, so an outline never cuts into the line above
function coverTitle(g, lines) {
  for (const pass of [0, 1]) for (const { parts, y, sz } of lines) {
    g.save(); g.translate(540, y); g.font = font(sz, 900); g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round';
    const full = parts.map(p => p[0]).join(''), m = g.measureText(full).width, k = Math.min(1, 980 / m); g.scale(k, k);
    if (pass === 0) { g.shadowColor = 'rgba(0,0,0,0.65)'; g.shadowBlur = 34; g.shadowOffsetY = 12; g.strokeStyle = '#030A1C'; g.lineWidth = sz * 0.2; g.strokeText(full, -m / 2, 0); }
    else { let px = -m / 2; for (const [s, grad] of parts) { g.fillStyle = lg(g, 0, -sz * 0.78, 0, sz * 0.08, grad); g.fillText(s, px, 0); px += g.measureText(s).width; } }
    g.restore();
  }
}
function newYearPill(g, y) {
  g.save(); g.font = MO(36, 800); g.letterSpacing = '6px'; const s = 'HAPPY NEW YEAR 2027'; const w = g.measureText(s).width + 96, h = 76;
  g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 24; g.shadowOffsetY = 8; g.fillStyle = lg(g, 0, y - h / 2, 0, y + h / 2, [[0, '#FFE9A6'], [0.5, '#F2C14E'], [1, '#D69A25']]); rr(g, 540 - w / 2, y - h / 2, w, h, h / 2); g.fill();
  g.shadowColor = 'transparent'; g.fillStyle = '#0A1630'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 543, y + 2); g.restore();
}
// frozen firework: long curved trails that brighten towards the tips, plus a short inner ring
function burst(g, x, y, r, col, seed, a = 1) {
  g.save(); g.globalCompositeOperation = 'lighter'; g.lineCap = 'round'; glow(g, x, y, r * 0.95, col, 0.26 * a); glow(g, x, y, r * 0.22, '#FFF3D0', 0.5 * a);
  for (const [n, r0, r1, w, k] of [[46, 0.20, 1, 2.6, 1], [26, 0.10, 0.55, 2.0, 0.7]]) for (let i = 0; i < n; i++) {
    const an = (i + (hash2(seed + n, i) - 0.5) * 0.7) / n * TAU, R = r * r1 * (0.74 + 0.26 * hash2(i, seed + n)), dx = Math.cos(an), dy = Math.sin(an), drop = 0.11 * R;
    const p0 = [x + dx * r * r0, y + dy * r * r0], p1 = [x + dx * R, y + dy * R + drop];
    g.strokeStyle = lg(g, p0[0], p0[1], p1[0], p1[1], [[0, rgba(col, 0)], [0.55, rgba(col, 0.42 * a * k)], [1, rgba('#FFF3D6', 0.95 * a * k)]]); g.lineWidth = w * (0.6 + 0.6 * hash2(seed, i + 9));
    g.beginPath(); g.moveTo(...p0); g.quadraticCurveTo(x + dx * R * 0.62, y + dy * R * 0.62, p1[0], p1[1]); g.stroke();
    g.fillStyle = rgba('#FFFFFF', 0.95 * a * k); circ(g, p1[0], p1[1], w * (0.7 + 0.6 * hash2(seed + 5, i))); g.fill();
  }
  g.restore();
}
// product label under the lifted card; the price version swaps the Thai descriptor for the New Year price
function productLabel(g, cx, y, price) {
  g.save(); g.font = MO(31, 800); const s = 'DEBT MANAGEMENT SYSTEM'; const w1 = g.measureText(s).width, w = w1 + 142, h = price ? 134 : 124, x = cx - w / 2, tx = x + 114;
  glass(g, x, y - h / 2, w, h, 34, { c1: COL.gold, c2: COL.em2, lw: 3, fill: lg(g, 0, y - h / 2, 0, y + h / 2, [[0, 'rgba(18,40,84,0.98)'], [1, 'rgba(5,14,34,0.99)']]) });
  logoMark(g, x + 60, y, 76);
  if (!price) {
    txt(g, s, tx, y - 7, { size: 31, weight: 800, fill: '#FFFFFF', align: 'left', fam: 'Mont' });
    txt(g, 'ระบบบริหารจัดการหนี้สิน', tx, y + 37, { size: 34, weight: 600, fill: COL.gold2, align: 'left', fam: 'Kanit' });
  } else {
    txt(g, s, tx, y - 18, { size: 31, weight: 800, fill: '#FFFFFF', align: 'left', fam: 'Mont' });
    const a = 'ปกติ ', o = '580', n = 'เหลือ 290 บาท'; g.font = TH(36, 700); const wa = g.measureText(a).width, wo = g.measureText(o).width;
    txt(g, a + o, tx, y + 40, { size: 36, weight: 700, fill: '#E6EDF8', align: 'left', fam: 'Kanit' });
    g.strokeStyle = '#FF5A63'; g.lineWidth = 3.5; g.lineCap = 'round'; g.beginPath(); g.moveTo(tx + wa - 3, y + 37); g.lineTo(tx + wa + wo + 6, y + 18); g.stroke();
    txt(g, n, tx + wa + wo + 24, y + 42, { size: 50, weight: 800, fill: COL.gold2, align: 'left', fam: 'Kanit' });
  }
  g.restore();
}
// same burst badge as the ad's offer scene, figures slightly smaller so the % clears the gold ring
function newYearDeal(g, x, y, sc, rot) {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(sc, sc); glow(g, 0, 0, 210, '#F26D6D', 0.28);
  g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 26; g.shadowOffsetY = 10; g.fillStyle = rg(g, -30, -30, 10, 150, [[0, '#FF8A7A'], [1, '#C8102E']]); star(g, 0, 0, 134, 114, 18); g.fill(); g.shadowColor = 'transparent';
  g.strokeStyle = '#FFE08A'; g.lineWidth = 5; circ(g, 0, 0, 102); g.stroke();
  txt(g, 'ลด', 0, -26, { size: 46, weight: 800, fill: '#FFFFFF', fam: 'Kanit' }); txt(g, '50%', 0, 44, { size: 72, weight: 900, fill: '#FFFFFF', fam: 'Mont' });
  g.restore();
}
// phone with the recorded overview screen; the total-debt card (same pixels) is lifted off the screen so the figure reads at thumbnail size
const CARD = { x: 16, y: 149, w: 358, h: 274, r: 20 };                 // card box in the 390x844 screen
function coverPhone(g, cx, cy, k, rot, pop) {
  g.save(); g.translate(cx, cy); g.rotate(rot);
  phoneMock(g, 0, 0, k, gg => drawRec(gg, COVER_REC[0], COVER_REC[1], 390, 844));
  const im = recImg(...COVER_REC), ox = -195 * k, oy = -445 * k + 46 * k;
  const w = CARD.w * k * pop, h = CARD.h * k * pop, x = ox + (CARD.x + CARD.w / 2) * k - w / 2, y = oy + (CARD.y + CARD.h / 2) * k - h / 2 + 18, r = CARD.r * k * pop;
  g.save(); rr(g, -195 * k, -445 * k, 390 * k, 890 * k, 54 * k); g.clip(); g.fillStyle = lg(g, 0, y + h - 90, 0, y + h - 12, [[0, 'rgba(6,14,30,0)'], [1, '#060E1E']]); g.fillRect(-195 * k, y + h - 90, 390 * k, 900 * k); g.restore();
  g.save(); g.shadowColor = 'rgba(0,0,0,0.65)'; g.shadowBlur = 50; g.shadowOffsetY = 22; g.fillStyle = '#0A2A33'; rr(g, x, y, w, h, r); g.fill(); g.restore();
  g.save(); rr(g, x, y, w, h, r); g.clip(); g.imageSmoothingQuality = 'high'; g.drawImage(im, CARD.x * 3, CARD.y * 3, CARD.w * 3, CARD.h * 3, x, y, w, h); g.restore();
  g.strokeStyle = lg(g, x, y, x + w, y + h, [[0, COL.gold2], [0.5, COL.em2], [1, COL.gold]]); g.lineWidth = 4; rr(g, x, y, w, h, r); g.stroke();
  g.restore();
}

window.renderFrame = function (v) {
  const g = X, t = 31.0, V = Math.round(v || 0);
  g.setTransform(SS, 0, 0, SS, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none';
  bgStudio(g, t, { sx: 600, sy: 1180, k: 1.05, bk: 1.15, nb: 0, dust: 0, hy: 1700 });
  g.save(); g.beginPath(); g.rect(0, 0, W, 900); g.clip(); goldDust(g, t, 90, 3, 0.7); g.restore();   // dust only around the title, never beside the face
  bokeh(g, t, 15, 41, [COL.gold, COL.em2, '#7FB4FF'], 10, 40, 0.24, [0, 900, W, 640], 0);
  burst(g, 150, 250, 250, COL.gold, 3, 0.85); burst(g, 930, 215, 270, COL.em2, 7, 0.8); burst(g, 545, 90, 190, '#FFE9B0', 11, 0.6); burst(g, 1000, 640, 170, COL.gold, 19, 0.7); burst(g, 70, 700, 150, COL.em2, 23, 0.6);
  // left = scattered bills (warm red light), right = one clear total (emerald light)
  glow(g, 40, 1230, 460, '#FF4D57', 0.20); glow(g, 830, 1330, 620, COL.em, 0.32); glow(g, 318, 1180, 420, '#3F86D0', 0.30);
  const bill = (i, x, y, s, r) => billPaper(g, x, y, s, r, 1, BILLS[i]);
  if (V < 10) bill(2, 70, 1322, 0.60, 0.13); bill(1, 104, 1062, 0.70, -0.13);
  const armL = { t: [92, -524], pose: 'point', hrot: 0.28, bend: -1, l1: 238, l2: 222, rim2: '#5B8BE0' };
  const pr = { x: 318, y: 2050, s: 1.12, breath: 0.5, shrug: 0.05, lean: -0.01 };
  drawPresenter(g, { ...pr, clean: true, rFirst: true, head: { x: 4, y: 0, tilt: 0.05 }, face: { o: 0.42, w: 0.5, smile: 0.55, brow: 0.95, browTilt: 0.12, eye: 1.08, lookX: 0.15, turn: 0.18, blink: 0, clean: true },
    L: armL, R: { t: [215, -30], pose: 'relax' } });
  coverPhone(g, 790, 1444, 1.10, 0.05, 1.20);
  // the pointing arm once more, now in front of the phone (same pose as above)
  g.save(); g.translate(pr.x, pr.y); g.scale(pr.s, pr.s); g.rotate(pr.lean); prArm(g, [-222, -484 - 2 - pr.shrug * 22], armL.t, -1, armL.pose, armL); g.restore();
  // the strip below the grid crop fades out and carries the brand and the demo note
  g.fillStyle = lg(g, 0, 1560, 0, 1730, [[0, 'rgba(3,8,20,0)'], [0.6, 'rgba(3,8,20,0.80)'], [1, 'rgba(3,8,20,0.97)']]); g.fillRect(0, 1560, W, H - 1560);
  newYearPill(g, 300);
  coverTitle(g, [{ parts: [['ปีใหม่แล้ว', G_WHITE]], y: 484, sz: 140 }, { parts: [['รู้หรือยังว่า', G_GOLD]], y: 656, sz: 150 }, { parts: [['มี', G_WHITE], ['หนี้', G_RED], ['เท่าไหร่?', G_WHITE]], y: 872, sz: 178 }]);
  productLabel(g, 734, 1604, V >= 10);
  if (V >= 10) newYearDeal(g, 112, 1340, 0.80, -0.14);
  g.save(); g.font = MO(28, 700); g.letterSpacing = '11px'; g.textAlign = 'center'; g.fillStyle = 'rgba(255,255,255,0.88)'; g.fillText('SMARTFLOW SYSTEMS', 545, 1772); g.restore();
  txt(g, 'ภาพหน้าจอจากระบบเดโม · ข้อมูลจำลอง', 540, 1828, { size: 26, weight: 500, fill: '#A9B8CE', fam: 'Kanit' });
  vignette(g, 0.30, 0.6); grain(g, 0.5, 0.03);
};
