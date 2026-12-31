// ---------- shot list (all times = output seconds; every shot is a pure function of t) ----------
const T = {}; VO.parts.forEach(p => { T[p.id] = p.t0; T[p.id + 'e'] = p.t1; });
T.end = VO.total;

// ---- character helpers with automatic lip sync + blink ----
function santa(g, t, o) {
  const L = lip('santa', t); const f = Object.assign({}, o.face || {});
  if (o.talk !== false) { f.o = Math.max(f.o || 0, L.o); f.w = L.talking ? L.w : (f.w ?? 0.4); }
  if (f.blink === undefined) f.blink = blinkAt(t, 3);
  const br = o.still ? 0 : Math.sin(t * 2.3) * 3.5;
  drawSanta(g, Object.assign({}, o, { face: f, bob: (o.bob || 0) + br }));
}
function elf(g, t, who, o) {
  const L = lip(who, t); const f = Object.assign({}, o.face || {});
  if (o.talk !== false) { f.o = Math.max(f.o || 0, L.o); f.w = L.talking ? L.w : (f.w ?? 0.4); }
  if (f.blink === undefined) f.blink = blinkAt(t, who === 'elf1' ? 5 : who === 'elf2' ? 7 : 9);
  const br = o.still ? 0 : Math.sin(t * 2.8 + who.length * 1.7 + (who === 'elf2' ? 1 : who === 'elf3' ? 2 : 0)) * 3;
  drawElf(g, Object.assign({ who }, o, { face: f, bob: (o.bob || 0) + br, hatSway: o.hatSway ?? Math.sin(t * 2 + (who === 'elf2' ? 1.5 : 0)) * 0.3 }));
}
// talking body language: small head bob that follows the voice energy
const talkBob = (spk, t, k = 1) => { const L = lip(spk, t); return L.talking ? Math.sin(t * 9) * 4 * k * L.o : 0; };
// background render (lower resolution -> natural depth-of-field blur)
const BG = mk(540, 960); const BGg = BG.getContext('2d'); const BG2 = mk(540, 960); const BG2g = BG2.getContext('2d');
let RS = 1;   // render scale used by camT
const _camT = camT; camT = function (g, c) { g.setTransform(c.z * RS, 0, 0, c.z * RS, (540 - c.x * c.z) * RS, (960 - c.y * c.z) * RS); if (c.r) { g.translate(c.x, c.y); g.rotate(c.r); g.translate(-c.x, -c.y); } };
function blurBG(g, blur, fn) {
  RS = 0.5; BGg.setTransform(1, 0, 0, 1, 0, 0); BGg.filter = 'none'; BGg.globalAlpha = 1; BGg.globalCompositeOperation = 'source-over';
  fn(BGg); RS = 1;
  let src = BG;
  if (blur > 0) { BG2g.setTransform(1, 0, 0, 1, 0, 0); BG2g.filter = `blur(${blur}px)`; BG2g.drawImage(BG, 0, 0); BG2g.filter = 'none'; src = BG2; }
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.imageSmoothingQuality = 'high'; g.drawImage(src, 0, 0, W, H); g.restore();
}
const shake = (t, amp, sp = 23) => [wob(t, sp, 1) * amp, wob(t, sp, 2) * amp];

// ---------------- the mystery gift (red, gold bow) ----------------
function mysteryGift(g, x, y, s, t, lid = 0, glowA = 1) {
  g.save(); g.translate(x, y); g.scale(s, s);
  softShadow(g, 0, 0, 260, 40, 0.5);
  glow(g, 0, -150, 420, '#FFCF6A', 0.35 * glowA * (0.85 + 0.15 * Math.sin(t * 4)));
  g.fillStyle = lg(g, -200, 0, 200, 0, [[0, '#E8263F'], [0.5, '#C8102E'], [1, '#6E0A17']]); g.fillRect(-190, -300, 380, 300);
  g.fillStyle = lg(g, 0, -300, 0, 0, [[0, 'rgba(255,255,255,0.12)'], [1, 'rgba(0,0,0,0.25)']]); g.fillRect(-190, -300, 380, 300);
  g.fillStyle = lg(g, -40, 0, 40, 0, [[0, COL.goldD], [0.5, COL.gold2], [1, COL.goldD]]); g.fillRect(-34, -300, 68, 300);
  if (lid > 0.001) { // inner glow when open
    glow(g, 0, -300, 520 * clamp(lid * 2), '#FFE7A0', 0.95 * clamp(lid * 3));
  }
  // lid
  if (lid >= 0.999 && mysteryGift.noLid) { g.restore(); return; }
  g.save(); const ly = -300 - lid * 520, lr = lid * 0.9, lx = lid * 180; g.translate(lx, ly); g.rotate(lr);
  g.fillStyle = lg(g, -215, 0, 215, 0, [[0, '#F03A50'], [0.5, '#D0142F'], [1, '#7A0B1C']]); rr(g, -214, -64, 428, 72, 10); g.fill();
  g.fillStyle = lg(g, -40, 0, 40, 0, [[0, COL.goldD], [0.5, COL.gold2], [1, COL.goldD]]); g.fillRect(-34, -64, 68, 72);
  // bow
  g.fillStyle = lg(g, 0, -170, 0, -60, [[0, '#FFF0BE'], [1, COL.goldD]]);
  g.beginPath(); g.moveTo(0, -64); g.bezierCurveTo(-60, -190, -190, -150, -110, -70); g.closePath(); g.fill();
  g.beginPath(); g.moveTo(0, -64); g.bezierCurveTo(60, -190, 190, -150, 110, -70); g.closePath(); g.fill();
  circ(g, 0, -70, 30); g.fill();
  g.restore();
  g.restore();
}
// golden magic particles rising from a point
function magic(g, t, t0, x, y, n, spread, seed = 3) {
  const u = t - t0; if (u < 0) return;
  for (let i = 0; i < n; i++) {
    const life = 1.6 + hash2(seed, i) * 1.4; const ph = ((u + hash2(i, seed) * life) % life) / life; const born = u - ph * life; if (born < -0.01 && u < life) continue;
    const an = -PI / 2 + (hash2(seed + 1, i) - 0.5) * 1.8; const v = spread * (0.4 + hash2(i, seed + 2));
    const px = x + Math.cos(an) * v * ph + Math.sin(ph * 8 + i) * 14, py = y + Math.sin(an) * v * ph;
    sparkle(g, px, py, 6 + 14 * hash(i), i % 3 ? '#FFE9A8' : '#FFFFFF', (1 - ph) * clamp(u * 3), ph * 3 + i);
  }
}
// small running background elf (simplified silhouette in world coords)
function runner(g, t, who, x0, x1, y, s, t0, dur, flip) {
  const u = ((t - t0) / dur) % 1; const uu = u < 0 ? u + 1 : u; const x = lerp(x0, x1, uu);
  drawElf(g, { who, x, y: y - Math.abs(Math.sin(t * 14 + x0)) * 14, s, flip, lean: (flip ? -1 : 1) * 0.12, legs: { phase: t * 14 + x0, stride: 1 }, armL: { t: [-90, -260 + Math.sin(t * 14) * 40], pose: 'mitten' }, armR: { t: [90, -260 - Math.sin(t * 14) * 40], pose: 'mitten' }, face: { o: 0.5, brow: 0.6, blink: 0 }, noShadow: false });
}

// ---------------- desk set (Santa's office corner) ----------------
function deskFront(g, t, x, y, s, o = {}) {
  g.save(); g.translate(x, y); g.scale(s, s);
  // paper stacks (behind the front edge)
  const stacks = o.stacks ?? 1;
  for (let k = 0; k < 4; k++) { const px = [-520, -390, 360, 500][k], h = [260, 180, 300, 210][k] * stacks; g.fillStyle = '#F7F3E8'; for (let j = 0; j < h / 12; j++) { g.fillStyle = j % 2 ? '#F7F3E8' : '#E9E2CF'; g.fillRect(px - 70 + Math.sin(j * 1.7 + k) * 8, -130 - j * 12, 140, 12); } }
  // desk top
  g.fillStyle = lg(g, 0, -140, 0, -90, [[0, '#8A5530'], [1, '#5E3519']]); g.beginPath(); g.moveTo(-700, -90); g.lineTo(-620, -150); g.lineTo(620, -150); g.lineTo(700, -90); g.closePath(); g.fill();
  g.fillStyle = lg(g, 0, -90, 0, 400, [[0, '#6A3D1F'], [1, '#2E1709']]); g.fillRect(-700, -90, 1400, 600);
  g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 4; g.strokeRect(-640, -40, 560, 260); g.strokeRect(80, -40, 560, 260);
  g.fillStyle = COL.gold; circ(g, -360, 90, 12); g.fill(); circ(g, 360, 90, 12); g.fill();
  g.restore();
}
function monitor(g, x, y, s, t, mode) {
  g.save(); g.translate(x, y); g.scale(s, s);
  g.fillStyle = '#20222A'; g.fillRect(-20, 0, 40, 90); rr(g, -110, 80, 220, 24, 10); g.fill();
  g.fillStyle = '#16171D'; rr(g, -260, -320, 520, 330, 18); g.fill();
  g.fillStyle = mode === 'sheets' ? '#E9EEF4' : '#0E1A2E'; rr(g, -244, -304, 488, 298, 10); g.fill();
  g.save(); rr(g, -244, -304, 488, 298, 10); g.clip();
  for (let k = 0; k < 4; k++) sheetWin(g, -120 + k * 70, -190 + k * 34, 300, 200, ['ของขวัญ_v7.xlsx', 'สถานะ_ล่าสุด(2).xlsx', 'final_จริง.xlsx', 'ใครทำ.xlsx'][k], 0.8, 1, k * 5);
  g.restore();
  glow(g, 0, -150, 380, '#BFD8FF', 0.18);
  g.restore();
}

// ================= SHOTS =================
const SHOTS = [];
const shot = (a, b, fn, o = {}) => SHOTS.push(Object.assign({ a, b, fn }, o));

// 1 — aerial dive into the factory (hook)
shot(0, 1.30, (g, t, u) => {
  const e = inC(u);
  const c = { x: 540, y: lerp(1010, 890, ioS(u)), z: lerp(1.0, 2.7, e) };
  drawExterior(g, t, c, { alarm: 1 });
  g.setTransform(1, 0, 0, 1, 0, 0);
  snow(g, t, 90, 1, 3, 140, 0.7); snow(g, t, 26, 2, 9 + e * 10, 260, 0.75, true);
  if (u > 0.8) { g.fillStyle = `rgba(255,220,170,${seg(u, 0.8, 1) * 0.9})`; g.fillRect(0, 0, W, H); }   // rush into the warm window
});
// interior camera helper
const hall = (g, t, c, mode, o = {}) => drawInteriorBack(g, t, c, mode, o);
// 2 — chaos hall wide
shot(1.30, 2.30, (g, t, u) => {
  const c = { x: 1000, y: 1660, z: lerp(0.98, 1.06, ioS(u)) }; const [sx, sy] = shake(t, 6); c.x += sx; c.y += sy;
  hall(g, t, c, 'chaos');
  camT(g, c);
  runner(g, t, 'elf3', 2150, -200, 1960, 0.7, 0.8, 2.2, true);
  runner(g, t, 'elf2', 200, 1800, 1990, 0.72, 0.4, 2.4, false);
  for (let k = 0; k < 5; k++) giftBox(g, 560 + k * 60, 2090 - (k % 2) * 70, 130, 120, [COL.red, COL.green2, COL.gold][k % 3], COL.gold);
  for (let k = 0; k < 5; k++) giftBox(g, 1330 + k * 62, 2100 - (k % 2) * 70, 130, 120, [COL.gold, COL.red, COL.green2][k % 3], '#FFFFFF');
  const arms = Math.sin(t * 10) * 30;
  santa(g, t, { x: 1000, y: 2160, s: 0.8, bob: talkBob('santa', t), face: { brow: -0.8, eye: 1.1, smile: -0.6 }, armL: { t: [-300, -760 + arms], pose: 'open', bend: 1 }, armR: { t: [300, -760 - arms], pose: 'open', bend: -1 } });
  runner(g, t, 'elf1', -250, 2250, 2290, 0.95, 1.0, 1.5, false);
  drawInteriorFront(g, t, c, { blur: 12, piles: [[200, 2560], [1800, 2580]] });
});
// 3 — Santa MCU shouting
shot(2.30, 3.90, (g, t, u) => {
  const c = { x: 1000, y: 1560, z: lerp(2.15, 2.35, u) }; const [sx, sy] = shake(t, 5); c.x += sx; c.y += sy;
  blurBG(g, 3, gb => hall(gb, t, { x: c.x + 60, y: c.y - 160, z: c.z * 0.7 }, 'chaos'));
  camT(g, c);
  const L = lip('santa', t); const gest = Math.sin(t * 7) * 40 * L.o;
  santa(g, t, { x: 1000, y: 2140, s: 0.92, bob: talkBob('santa', t, 1.5), head: { tilt: wob(t, 2, 4) * 0.06 }, face: { brow: -0.9, smile: -0.5, sweat: 1 }, armL: { t: [-290, -640 + gest], pose: 'open', front: true }, armR: { t: [290, -640 - gest], pose: 'open', front: true } });
});
// 4 — Elf 1 with the phone ("sent it in the chat!")
shot(3.90, 5.48, (g, t, u) => {
  const c = { x: 700, y: 1800, z: lerp(2.55, 2.7, u) };
  blurBG(g, 3, gb => hall(gb, t, { x: 760, y: 1500, z: 1.4 }, 'chaos'));
  camT(g, c);
  const lift = outBack(seg(t, 3.95, 4.3));
  elf(g, t, 'elf1', { x: 700, y: 2130, s: 0.95, bob: talkBob('elf1', t, 1.2), head: { tilt: -0.08 + 0.04 * Math.sin(t * 3) }, face: { smile: 0.8, brow: 0.5, lookX: -0.3 },
    armR: { t: [lerp(80, 150, lift), lerp(-190, -400, lift)], pose: 'hold', front: true, bend: lift > 0.5 ? -1 : 1 }, armL: { t: [-95, -205], pose: 'mitten' },
    after: (gg, hp) => { const h = hp.R; if (h) phoneChat(gg, h.h[0] + 30, h.h[1] - 105, 0.42, t, { rot: 0.12 }); } });
});
// 5 — Elf 2 waiting for approval
shot(5.48, 7.05, (g, t, u) => {
  const c = { x: 1250, y: 1830, z: lerp(2.7, 2.55, u) };
  blurBG(g, 3, gb => hall(gb, t, { x: 1350, y: 1500, z: 1.4 }, 'chaos'));
  camT(g, c);
  const shrug = t > 6.2 ? Math.max(0, Math.sin((t - 6.2) * 3.2)) : 0;
  elf(g, t, 'elf2', { x: 1250, y: 2130, s: 0.95, bob: talkBob('elf2', t), head: { tilt: 0.06 * Math.sin(t * 2), dy: -shrug * 6 }, face: { brow: 0.7, browTilt: 0.25, smile: -0.2, lookX: 0.2 * Math.sin(t * 1.5) },
    before: (gg) => { gg.save(); gg.translate(5, -250 - shrug * 20); gg.rotate(-0.08); gg.fillStyle = '#7A4A28'; rr(gg, -78, -96, 156, 196, 12); gg.fill(); gg.fillStyle = '#FFFFFF'; gg.fillRect(-64, -78, 128, 166); gg.fillStyle = '#B0B6C2'; rr(gg, -26, -104, 52, 22, 8); gg.fill();
      gg.fillStyle = '#F2A33A'; gg.font = font(26, 800); gg.textAlign = 'center'; gg.fillText('รออนุมัติ', 0, -40); gg.font = font(40, 400); gg.fillText('⏳', 0, 22); gg.fillStyle = '#C9CED8'; gg.fillRect(-46, 46, 92, 8); gg.fillRect(-46, 62, 70, 8); gg.restore(); },
    armL: { t: [-62, -232 - shrug * 30], pose: 'mitten', front: true }, armR: { t: [72, -226 - shrug * 30], pose: 'mitten', front: true } });
});
// 6 — Elf 3 ("huh... thought the other team did it")
shot(7.05, 8.78, (g, t, u) => {
  const c = { x: 1000, y: 1830, z: lerp(2.5, 2.62, u) };
  blurBG(g, 3, gb => hall(gb, t, { x: 1000, y: 1500, z: 1.4 }, 'chaos'));
  camT(g, c);
  const sh = outBack(seg(t, 7.75, 8.0)) * (1 - seg(t, 8.55, 8.75));
  const huh = outQ(seg(t, 7.15, 7.35)) * (1 - seg(t, 7.6, 7.8));
  elf(g, t, 'elf3', { x: 1000, y: 2130, s: 0.95, bob: talkBob('elf3', t), head: { tilt: 0.18 * huh - 0.06 * sh }, face: { brow: lerp(0.4, 0.9, huh), smile: 0.1, lookX: 0.6 * huh },
    before: (gg) => { if (sh < 0.5) giftBox(gg, 0, -150, 120, 100, COL.green2, COL.gold); },
    armL: { t: [lerp(-60, -170, sh), lerp(-190, -330, sh)], pose: 'mitten', front: sh < 0.5, bend: sh > 0.5 ? 1 : -1 }, armR: { t: [lerp(60, 170, sh), lerp(-195, -330, sh)], pose: 'mitten', front: sh < 0.5, bend: sh > 0.5 ? -1 : 1 },
    after: (gg, hp) => { if (sh >= 0.5 && hp.L) giftBox(gg, hp.L.h[0], hp.L.h[1] + 24, 100, 84, COL.green2, COL.gold); } });
  for (let k = 0; k < 3; k++) { const a = seg(t, 7.3 + k * 0.12, 7.5 + k * 0.12); if (a > 0) txt(g, '?', 1000 + (k - 1) * 90, 2130 - 0.95 * 640 - k * 20 - Math.sin(t * 4 + k) * 8, { size: 70 * outBack(a), weight: 900, fill: COL.gold2, stroke: '#2A1A0A', sw: 8 }); }
});
// 7 — comedy zoom on Santa (music stops) + facepalm sigh
shot(8.78, 10.52, (g, t, u) => {
  const z = t < 8.92 ? 1.7 : t < 9.22 ? lerp(1.7, 2.4, outE(seg(t, 8.92, 8.99))) : lerp(2.4, 3.2, outE(seg(t, 9.22, 9.29)));
  const c = { x: 1000, y: lerp(1560, 1430, seg(z, 1.7, 3.2)), z };
  blurBG(g, 4, gb => hall(gb, t, { x: 1000, y: 1350, z: 1.25 }, 'chaos'));
  camT(g, c);
  const palm = ioS(seg(t, 9.42, 9.62));
  santa(g, t, { x: 1000, y: 2140, s: 0.92, head: { tilt: lerp(0, -0.08, palm) + (palm > 0.9 ? Math.sin(t * 7) * 0.04 : 0), dy: lerp(0, 6, palm) }, face: { brow: lerp(0, 0.6, palm), browTilt: lerp(0, 0.35, palm), eye: lerp(1, 0.12, palm), smile: lerp(-0.2, -0.8, palm), blink: t < 9.4 ? 0 : undefined },
    armL: { t: [lerp(-250, -138, palm), lerp(-320, -770, palm)], pose: 'open', front: palm > 0.3, bend: palm > 0.3 ? 1 : -1 }, armR: { t: [lerp(250, 138, palm), lerp(-320, -770, palm)], pose: 'open', front: palm > 0.3, bend: palm > 0.3 ? -1 : 1 } });
});
// 8 — Santa slumps: "will Christmas survive?"
shot(10.52, 12.65, (g, t, u) => {
  const c = { x: 1000, y: 1700, z: lerp(1.5, 1.25, ioS(u)) };
  blurBG(g, 2, gb => hall(gb, t, { x: 1000, y: 1500, z: 1.0 }, 'chaos', {}));
  camT(g, c);
  elf(g, t, 'elf1', { x: 640, y: 2010, s: 0.62, face: { brow: 0.6, smile: -0.4, lookX: 0.6 }, head: { tilt: 0.08 } });
  elf(g, t, 'elf2', { x: 1370, y: 2000, s: 0.62, flip: true, face: { brow: 0.6, smile: -0.4, lookX: 0.6 } });
  elf(g, t, 'elf3', { x: 1500, y: 2060, s: 0.66, flip: true, face: { brow: 0.4, smile: -0.2, lookX: 0.6 }, head: { tilt: -0.1 } });
  const shakeHead = speaking('santa', t) ? Math.sin(t * 8) * 0.06 : 0;
  santa(g, t, { x: 1000, y: 2170, s: 0.95, lean: 0.04, bob: talkBob('santa', t) + 10, head: { tilt: shakeHead, dy: 10 }, face: { brow: 0.7, browTilt: 0.35, smile: -0.7, eye: 0.85 },
    armL: { t: [-138, -770], pose: 'open', front: true, bend: 1 }, armR: { t: [138, -770], pose: 'open', front: true, bend: -1 } });
  for (let k = 0; k < 4; k++) giftBox(g, 760 + k * 160, 2330 + (k % 2) * 30, 170, 150, [COL.gold, COL.red, COL.green2, COL.red2][k], '#FFFFFF');
  drawInteriorFront(g, t, c, { blur: 10, piles: [[300, 2500], [1750, 2520]] });
});
// ---- scene 2: the real problem ----
function deskScene(g, t, c, o = {}) {
  blurBG(g, 4, gb => hall(gb, t, { x: 520, y: 1150, z: 1.2 }, o.mode || 'calm'));
  camT(g, c);
}
// 9 — Santa at the desk: scrolling, calling
shot(12.65, 15.75, (g, t, u) => {
  const c = { x: 560, y: 1200, z: lerp(1.22, 1.34, ioS(u)) };
  deskScene(g, t, c);
  monitor(g, 860, 1080, 0.85, t, 'sheets');
  const call = ioS(seg(t, 14.5, 14.85));
  const scrollArm = Math.sin(t * 9) * 10 * (1 - call);
  santa(g, t, { x: 470, y: 1640, s: 0.95, noLegs: true, noShadow: true, head: { tilt: lerp(0.12, -0.05, call), dy: 10 }, face: { brow: 0.5, browTilt: 0.2, smile: -0.5, lookX: lerp(0.3, -0.4, call), lookY: lerp(0.7, 0, call) },
    armR: { t: [lerp(90, 150, call), lerp(-520, -760, call) + scrollArm], pose: 'hold', front: true, bend: call > 0.5 ? -1 : 1 }, armL: { t: [-200, -420], pose: 'open' },
    after: (gg, hp) => { const h = hp.R; if (h) phoneChat(gg, h.h[0] + lerp(20, 10, call), h.h[1] - lerp(100, 40, call), lerp(0.55, 0.45, call), t, { rot: lerp(0.1, -0.5, call), scroll: t * 180 }); } });
  deskFront(g, t, 540, 1760, 1);
  g.setTransform(1, 0, 0, 1, 0, 0);
  const notes = [[250, 360, 'มีข้อความใหม่ 47', 'แชทกลุ่ม · ตอนนี้', 12.9], [760, 300, 'งานนี้ถึงไหนแล้ว?', 'เอลฟ์ · 1 นาที', 13.5], [300, 560, 'ใครรับงานนี้?', 'ทีมห่อของ · 2 นาที', 14.1], [740, 520, 'ด่วน! ส่งไฟล์อีกรอบ', 'ฝ่ายรายชื่อ · ตอนนี้', 14.9]];
  notes.forEach(([x, y, s, sub, ta], i) => { const a = seg(t, ta, ta + 0.18); notif(g, x, y + Math.sin(t * 2 + i) * 6, s, sub, 0.85 * outBack(a), a); });
});
// 10 — Santa points at the viewer: "and your company?"
shot(15.75, 17.25, (g, t, u) => {
  const c = { x: 540, y: 1150, z: lerp(1.55, 1.75, outQ(u)) };
  deskScene(g, t, c);
  const pt = outBack(seg(t, 15.85, 16.2));
  santa(g, t, { x: 520, y: 1600, s: 0.95, noLegs: true, noShadow: true, lean: lerp(0, -0.04, pt), head: { tilt: -0.08, dx: 6 }, face: { brow: 0.6, browTilt: -0.45, smile: 0.35, lookX: 0, lookY: 0.15 },
    armR: { t: [lerp(170, 30, pt), lerp(-420, -470, pt)], pose: 'point', front: true, hs: lerp(1, 1.7, pt), hrot: lerp(0, 0.9, pt) }, armL: { t: [-220, -420], pose: 'open' } });
  deskFront(g, t, 540, 1720, 1);
});
// 11 — a gift falls off the belt (dropped work)
shot(17.25, 18.40, (g, t, u) => {
  const c = { x: 1100, y: lerp(1560, 1760, ioS(seg(t, 17.55, 18.2))), z: 2.0 };
  blurBG(g, 2, gb => hall(gb, t, { x: 1100, y: 1400, z: 1.5 }, 'chaos'));
  camT(g, c);
  conveyor(g, t, 1, 'chaos');
  const fall = seg(t, 17.42, 18.3); const gx = 1260 + fall * 120, gy = 1606 + fall * fall * 600;
  g.save(); g.translate(gx, gy); g.rotate(fall * 2.4); giftBox(g, 0, 50, 130, 110, COL.red2, COL.gold); g.restore();
  g.setTransform(1, 0, 0, 1, 0, 0);
  const a = seg(t, 17.36, 17.5); sticker(g, 'stamp', 'งานตกหล่น', 510, 520, -0.07, lerp(1.8, 1, outBack(a)), a);
});
// 12 — blame circle
shot(18.40, 19.88, (g, t, u) => {
  const c = { x: 1000, y: 1830, z: 1.85, r: lerp(-0.03, 0.03, u) };
  blurBG(g, 3, gb => hall(gb, t, { x: 1000, y: 1450, z: 1.3 }, 'chaos'));
  camT(g, c);
  const sw = Math.sin(t * 6);
  elf(g, t, 'elf2', { x: 1000, y: 1990, s: 0.7, face: { brow: -0.6, smile: -0.4, lookX: sw }, armR: { t: [150, -300], pose: 'point', front: true }, armL: { t: [-150, -300], pose: 'point', front: true } });
  elf(g, t, 'elf1', { x: 760, y: 2120, s: 0.78, face: { brow: -0.7, smile: -0.4, lookX: 0.8 }, armR: { t: [170, -320], pose: 'point', front: true } });
  elf(g, t, 'elf3', { x: 1240, y: 2130, s: 0.8, flip: true, face: { brow: -0.5, smile: -0.4, lookX: 0.8 }, armR: { t: [170, -330], pose: 'point', front: true } });
  g.setTransform(1, 0, 0, 1, 0, 0);
  const a = seg(t, 18.48, 18.65); sticker(g, 'note', 'ไม่รู้ว่าใครรับผิดชอบ', 520, 500, 0.05, lerp(1.6, 1, outBack(a)), a);
  for (let k = 0; k < 3; k++) { const aa = seg(t, 18.7 + k * 0.15, 18.9 + k * 0.15); txt(g, '?', 340 + k * 180, 760 - k * 30 + Math.sin(t * 5 + k) * 10, { size: 90 * outBack(aa), weight: 900, fill: '#FFFFFF', stroke: '#C8102E', sw: 10 }); }
});
// 13 — searching papers & spreadsheets
shot(19.88, 21.45, (g, t, u) => {
  const c = { x: 540, y: 1180, z: lerp(1.3, 1.42, u) };
  deskScene(g, t, c);
  const lk = Math.sin(t * 4);
  santa(g, t, { x: 540, y: 1650, s: 0.95, noLegs: true, noShadow: true, head: { tilt: lk * 0.1, dy: 14 }, face: { brow: 0.4, browTilt: 0.3, smile: -0.4, lookX: lk, lookY: 0.4 },
    armR: { t: [160 + lk * 40, -560], pose: 'hold', front: true }, armL: { t: [-200, -420], pose: 'open', front: true },
    after: (gg, hp) => { const h = hp.R; if (!h) return; gg.save(); gg.translate(h.h[0] + 30, h.h[1] - 60); gg.strokeStyle = '#3A2A1A'; gg.lineWidth = 16; gg.beginPath(); gg.moveTo(-20, 50); gg.lineTo(0, 10); gg.stroke(); gg.strokeStyle = COL.gold; gg.lineWidth = 12; circ(gg, 10, -40, 56); gg.stroke(); gg.fillStyle = 'rgba(200,230,255,0.25)'; circ(gg, 10, -40, 50); gg.fill(); gg.restore(); } });
  deskFront(g, t, 540, 1720, 1, { stacks: 1.6 });
  g.setTransform(1, 0, 0, 1, 0, 0);
  for (let k = 0; k < 4; k++) { const a = seg(t, 19.95 + k * 0.18, 20.1 + k * 0.18); sheetWin(g, 230 + k * 170, 1130 + (k % 2) * 70, 400, 280, ['ของขวัญ_final.xlsx', 'สถานะ_ใหม่สุด.xlsx', 'รายชื่อ(2).xlsx', 'final_จริง_v9.xlsx'][k], 0.62 * outBack(a), a, k); }
  const a1 = seg(t, 20.0, 20.15); sticker(g, 'pill', 'ไม่รู้สถานะล่าสุด', 510, 300, -0.04, lerp(1.6, 1, outBack(a1)), a1);
  const a2 = seg(t, 20.75, 20.9); sticker(g, 'stamp', 'ลืมกำหนดส่ง', 520, 470, 0.06, lerp(1.6, 1, outBack(a2)), a2);
});
// 14 — notification flood, wasted days
shot(21.45, 23.40, (g, t, u) => {
  const c = { x: 540, y: 1200, z: lerp(1.15, 1.32, u) }; const [sx, sy] = shake(t, 3 + u * 6); c.x += sx; c.y += sy;
  deskScene(g, t, c, { mode: 'chaos' });
  monitor(g, 820, 1060, 0.9, t, 'sheets');
  const slump = ioS(seg(t, 22.6, 23.0));
  santa(g, t, { x: 470, y: 1600, s: 0.95, noLegs: true, noShadow: true, head: { tilt: lerp(0.05, 0.25, slump), dy: lerp(10, 90, slump) }, face: { brow: 0.7, browTilt: 0.4, smile: -0.7, eye: lerp(0.8, 0.2, slump) },
    armL: { t: [-230, lerp(-560, -380, slump)], pose: 'open', front: true }, armR: { t: [220, lerp(-560, -380, slump)], pose: 'open', front: true } });
  deskFront(g, t, 540, 1720, 1, { stacks: 1.8 });
  g.setTransform(1, 0, 0, 1, 0, 0);
  // spinning clock (days passing)
  g.save(); g.translate(840, 520); g.fillStyle = '#FFFFFF'; circ(g, 0, 0, 90); g.fill(); g.strokeStyle = '#1B1420'; g.lineWidth = 8; circ(g, 0, 0, 90); g.stroke();
  g.lineCap = 'round'; g.lineWidth = 8; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(t * 9) * 40, Math.sin(t * 9) * 40); g.stroke(); g.lineWidth = 5; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(t * 40) * 66, Math.sin(t * 40) * 66); g.stroke(); g.restore();
  const msgs = ['งานนี้ถึงไหนแล้ว?', 'ใครถือไฟล์ล่าสุด?', 'รออนุมัติ...', 'ด่วนที่สุด!!', 'ตามงานรอบที่ 5', 'ส่งแล้วยัง?', 'อัปเดตด่วน!', 'ใครรับผิดชอบ?'];
  msgs.forEach((m, i) => { const ta = 21.5 + i * 0.2; const a = seg(t, ta, ta + 0.14); notif(g, 280 + hash(i * 3) * 520, 300 + i * 120 + hash(i) * 40, m, 'ตามงาน · ตอนนี้', 0.82 * outBack(a), a); });
  const a = seg(t, 21.6, 21.75); sticker(g, 'stamp', 'เสียเวลาตามงานทุกวัน', 510, 1110, -0.05, lerp(1.6, 1, outBack(a)), a);
});

// ---- scene 3: the Christmas miracle ----
// 15 — lights out, the mystery gift appears
shot(23.40, 25.62, (g, t, u) => {
  const c = { x: 1000, y: lerp(1720, 1760, u), z: lerp(1.0, 1.18, ioS(u)) };
  const dark = seg(t, 23.4, 23.62);
  blurBG(g, 1, gb => hall(gb, t, { x: c.x, y: c.y, z: c.z }, dark > 0 ? 'dark' : 'chaos', { dark }));
  camT(g, c);
  const spot = seg(t, 23.92, 24.0);
  if (spot > 0) {
    g.save(); g.globalCompositeOperation = 'lighter';
    g.fillStyle = lg(g, 1000, 300, 1000, 2100, [[0, `rgba(255,236,190,${0.0})`], [0.2, `rgba(255,236,190,${0.18 * spot})`], [1, `rgba(255,236,190,${0.3 * spot})`]]);
    g.beginPath(); g.moveTo(940, 200); g.lineTo(1060, 200); g.lineTo(1320, 2100); g.lineTo(680, 2100); g.closePath(); g.fill();
    g.restore();
    g.fillStyle = `rgba(255,230,170,${0.25 * spot})`; ell(g, 1000, 2060, 330, 70); g.fill();
    // dust in the beam
    for (let i = 0; i < 40; i++) { const yy = 300 + ((hash(i) * 1800 + t * 40) % 1800), xx = lerp(960, 1040, hash(i + 3)) + (yy - 200) / 1900 * (hash(i + 5) - 0.5) * 600; sparkle(g, xx, yy, 3 + 4 * hash(i + 9), '#FFF3D0', 0.5 * spot * (0.5 + 0.5 * Math.sin(t * 3 + i))); }
    mysteryGift(g, 1000, 2060, 0.7 * outBack(seg(t, 23.92, 24.25)), t, 0, spot);
  }
  // Santa silhouette turning
  const turn = ioS(seg(t, 24.3, 24.8));
  g.save(); g.globalAlpha = 1;
  santa(g, t, { x: 560, y: 2200, s: 1.05, turn: lerp(-0.4, 0.5, turn), face: { brow: 0.8, eye: 1.15, smile: -0.1, lookX: lerp(-0.6, 0.9, turn) }, armL: { t: [-250, -330], pose: 'open' }, armR: { t: [250, -330], pose: 'open' } });
  g.restore();
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = `rgba(5,8,20,${0.45 * dark * (1 - spot * 0.4)})`; g.fillRect(0, 0, W, H);
});
// 16 — Santa walks to the gift
shot(25.62, 26.30, (g, t, u) => {
  const c = { x: lerp(820, 960, u), y: 1720, z: 1.5 };
  blurBG(g, 3, gb => hall(gb, t, { x: c.x, y: 1500, z: 1.1 }, 'dark', { dark: 1 }));
  camT(g, c);
  g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = rg(g, 1250, 1900, 50, 700, [[0, 'rgba(255,220,150,0.35)'], [1, 'rgba(255,220,150,0)']]); g.fillRect(400, 1000, 1600, 1400); g.restore();
  mysteryGift(g, 1250, 2120, 0.75, t, 0, 1);
  const ph = (t - 25.62) * 12;
  santa(g, t, { x: lerp(600, 930, u), y: 2160, s: 0.95, turn: 0.6, lean: 0.05, bob: -Math.abs(Math.sin(ph)) * 16, legs: { phase: ph, stride: 1.1 }, still: true, face: { brow: 0.6, smile: 0.25, lookX: 1, eye: 1.12 }, armL: { t: [-200 + Math.sin(ph) * 60, -330], pose: 'open' }, armR: { t: [250 - Math.sin(ph) * 40, -400], pose: 'open', front: true } });
});
// 17 — Santa pulls the ribbon: golden reveal + TASK MANAGEMENT SYSTEM
shot(26.30, 27.72, (g, t, u) => {
  const c = { x: 900, y: lerp(1790, 1730, ioS(u)), z: lerp(1.16, 1.1, u) };
  blurBG(g, 3, gb => hall(gb, t, { x: 950, y: 1500, z: 0.95 }, 'dark', { dark: 1 }));
  camT(g, c);
  const lid = outC(seg(t, 26.42, 26.85));
  rays(g, 1050, 1880, 1500, 22, lid, t * 0.25);
  // Santa at the left of the box: reaches for the bow, then leans back in wonder
  const back = outBack(seg(t, 26.42, 26.7));
  santa(g, t, { x: lerp(700, 650, back), y: 2170, s: 0.86, turn: 0.55, lean: lerp(0.06, -0.06, back), still: true,
    face: { brow: lerp(0.5, 0.9, back), eye: lerp(1.0, 1.25, back), smile: lerp(0.3, 0.6, back), o: lerp(0, 0.55, back), w: 0.3, lookX: 1 },
    armR: { t: [lerp(330, 345, back), lerp(-420, -745, back)], pose: back > 0.3 ? 'open' : 'fist', front: true, bend: -1 }, armL: { t: [lerp(-150, -260, back), lerp(-330, -720, back)], pose: 'open' } });
  g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = rg(g, 820, 1600, 20, 560, [[0, `rgba(255,210,120,${0.3 * lid})`], [1, 'rgba(255,210,120,0)']]); g.fillRect(200, 900, 1200, 1500); g.restore();
  mysteryGift(g, 1060, 2100, 0.85, t, lid, 1);
  magic(g, t, 26.45, 1060, 1850, 60, 900);
  g.setTransform(1, 0, 0, 1, 0, 0);
  const ta = seg(t, 26.75, 27.0);
  if (ta > 0) {
    bigTitle(g, 'TASK MANAGEMENT', 510, 470, { size: 128, fam: 'Bebas', ls: 6, scale: lerp(1.25, 1, outC(ta)), alpha: ta, glow: 'rgba(255,200,90,0.9)', shine: seg(t, 26.9, 27.5), maxw: 860, sw: 0 });
    bigTitle(g, 'SYSTEM', 510, 600, { size: 128, fam: 'Bebas', ls: 22, scale: lerp(1.25, 1, outC(seg(t, 26.85, 27.1))), alpha: seg(t, 26.85, 27.1), glow: 'rgba(255,200,90,0.9)', shine: seg(t, 27.0, 27.6), sw: 0 });
  }
  const fl = Math.max(0, 1 - Math.abs(t - 26.5) / 0.12); if (fl > 0) { g.fillStyle = `rgba(255,236,190,${0.75 * fl})`; g.fillRect(0, 0, W, H); }
});
// ---- scene 4: system transformation ----
function dashBG(g, t) {
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = rg(g, 540, 900, 50, 1300, [[0, '#2A2410'], [0.5, '#141022'], [1, '#07060F']]); g.fillRect(0, 0, W, H);
  rays(g, 540, 980, 1500, 18, 0.35, t * 0.1);
  bokeh(g, t, 26, 4, ['#FFD978', '#FF8A5A', '#6BE3A1'], 20, 70, 0.22);
  magic(g, t, 0, 540, 1700, 40, 1500, 9);
}
// 18 — dashboard (simulated), owner -> status/priority -> due/progress
shot(27.72, 31.40, (g, t, u) => {
  dashBG(g, t);
  const b = outC(seg(t, 27.72, 28.2));
  // camera: full -> status column -> due/progress
  const k1 = ioS(seg(t, 28.75, 29.1)), k2 = ioS(seg(t, 30.2, 30.55));
  const sc = lerp(lerp(0.98, 1.14, k1), 1.22, k2) * lerp(0.92, 1, b);   // status view kept left of the TikTok icon rail (x < 960)
  const cx = lerp(lerp(540, 465, k1), 420, k2), cy = lerp(lerp(940, 990, k1), 1000, k2);
  const hl = { owner: win(t, 27.75, 28.75, 0.15, 0.2), status: win(t, 28.84, 30.15, 0.15, 0.2), prio: win(t, 29.3, 30.15, 0.15, 0.2), due: win(t, 30.3, 31.4, 0.15, 0.1), prog: win(t, 30.5, 31.4, 0.15, 0.1) };
  dashboard(g, cx, cy, sc, t, { hl, build: b, progAnim: seg(t, 27.9, 28.6) });
  const dx = (x) => cx + x * sc, dy = (y) => cy + y * sc;
  callout(g, 'ผู้รับผิดชอบ', dx(-240), dy(-640), seg(t, 27.8, 28.05) * (1 - seg(t, 28.7, 28.8)), '#0F6B4C');
  callout(g, 'สถานะ', dx(300), dy(-640), seg(t, 28.9, 29.15) * (1 - seg(t, 30.1, 30.2)), '#F2A33A');
  callout(g, 'ความสำคัญ', dx(-60), dy(-640), seg(t, 29.35, 29.6) * (1 - seg(t, 30.1, 30.2)), '#C8102E');
  callout(g, 'กำหนดส่ง', dx(130), dy(-640), seg(t, 30.35, 30.6), '#C8102E');
  callout(g, 'ความคืบหน้า', dx(310), dy(-560), seg(t, 30.55, 30.8), '#3D8BE0');
});
// 19 — scattered items get pulled into one flow: TASK -> ... -> DONE
shot(31.40, 32.62, (g, t, u) => {
  dashBG(g, t);
  const pull = ioC(seg(t, 31.4, 31.85));
  const items = ['💬', '📄', '📝', '📊', '📞', '✉️', '📌', '🗂️'];
  items.forEach((e, i) => { const a0 = i / items.length * TAU + 0.3; const r0 = 620; const x = 540 + Math.cos(a0) * r0 * (1 - pull), y = 900 + Math.sin(a0) * r0 * 1.3 * (1 - pull); txt(g, e, x, y, { size: 90 * (1 - pull * 0.7), weight: 400, alpha: 1 - seg(pull, 0.8, 1) }); });
  flowChain(g, t, 510, 470, 190, seg(t, 31.62, 32.45));
});
// 20 — orderly factory, Santa sips coffee
shot(32.62, 34.25, (g, t, u) => {
  blurBG(g, 1.5, gb => hall(gb, t, { x: 1040, y: lerp(1625, 1610, u), z: lerp(0.86, 0.9, u) }, 'orderly'));
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = 'rgba(255,214,150,0.06)'; g.fillRect(0, 0, W, H);
  // rug under the chair
  g.fillStyle = rg(g, 380, 1800, 40, 520, [[0, '#9E1B2C'], [0.8, '#6E0A17'], [1, 'rgba(110,10,23,0)']]); ell(g, 380, 1810, 520, 120); g.fill();
  g.strokeStyle = rgba(COL.gold, 0.6); g.lineWidth = 6; ell(g, 380, 1810, 440, 96); g.stroke();
  // mid-ground: sleigh being loaded + elves with clear roles
  drawSleigh(g, { x: 870, y: 1060, s: 0.55 }, 'back');
  drawSleigh(g, { x: 870, y: 1060, s: 0.55 }, 'front');
  const roles = [['elf1', 200, 1050, 0.42, 'ห่อของ', 0], ['elf2', 440, 1035, 0.4, 'ตรวจรายชื่อ', 0], ['elf3', 680, 1060, 0.44, 'โหลดของ', 0]];
  roles.forEach(([w, x, y, s, r], i) => {
    const busy = Math.sin(t * 7 + i * 2);
    elf(g, t, w, { x, y, s, flip: i === 2, face: { smile: 0.85, happy: 0.35 }, talk: false,
      armL: { t: [-80, -260 + busy * 25], pose: 'mitten', front: true }, armR: { t: [80, -260 - busy * 25], pose: 'mitten', front: true },
      after: (gg, hp) => { if (i !== 1 && hp.R) giftBox(gg, hp.R.h[0] - (i === 2 ? 30 : -10), hp.R.h[1] + 10, 120, 100, [COL.red, COL.gold, COL.green2][i], '#FFFFFF'); } });
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.font = font(26, 800); const tw_ = g.measureText('✓ ' + r).width + 36;
    g.fillStyle = '#16A36A'; rr(g, x - tw_ / 2, y - s * 700 - 46, tw_, 46, 23); g.fill(); g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 3; g.stroke();
    txt(g, '✓ ' + r, x, y - s * 700 - 14, { size: 26, weight: 800, fill: '#FFFFFF' });
  });
  // foreground: Santa in an emerald armchair with a mug
  const sip = win(t, 32.75, 33.35, 0.18, 0.18);
  const laugh = speaking('santa', t);
  armchair(g, 380, 1770, 0.95, 'back');
  santa(g, t, { x: 380, y: 1760, s: 0.74, legs: { sit: true }, bob: laugh ? -Math.abs(Math.sin(t * 14)) * 10 : 0, head: { tilt: laugh ? -0.12 : lerp(0.04, -0.1, sip) }, face: { happy: laugh ? 1 : lerp(0.25, 0.9, sip), smile: 0.9, brow: 0.3, blush: 0.8 },
    armR: { t: [lerp(190, 70, sip), lerp(-420, -660, sip)], pose: 'hold', front: true }, armL: { t: [-250, -380], pose: 'open' },
    after: (gg, hp) => { const h = hp.R; if (h) mug(gg, h.h[0] + 4, h.h[1] - 10, 1, t); } });
  armchair(g, 380, 1770, 0.95, 'front');
  // blurred foreground gifts (depth)
  g.save(); g.filter = 'blur(10px)'; giftBox(g, 930, 1930, 260, 230, COL.red, COL.gold); giftBox(g, 60, 1960, 240, 210, COL.green2, COL.gold); g.restore();
});
function armchair(g, x, y, s, part) {
  g.save(); g.translate(x, y); g.scale(s, s);
  const vel = (a, b) => lg(g, a, 0, b, 0, [[0, '#23A06C'], [0.55, '#137A50'], [1, '#08402A']]);
  if (part === 'back') {
    softShadow(g, 0, 10, 380, 60, 0.55);
    g.fillStyle = vel(-260, 260); g.beginPath(); g.moveTo(-250, -150); g.lineTo(-262, -560); g.quadraticCurveTo(-258, -760, 0, -780); g.quadraticCurveTo(258, -760, 262, -560); g.lineTo(250, -150); g.closePath(); g.fill();
    g.strokeStyle = COL.gold; g.lineWidth = 7; g.stroke();
    g.fillStyle = 'rgba(0,0,0,0.22)'; for (let r = 0; r < 3; r++) for (let c = 0; c < 4 - (r % 2); c++) { circ(g, -150 + c * 100 + (r % 2) * 50, -620 + r * 120, 9); g.fill(); }
    g.fillStyle = lg(g, 0, -230, 0, -120, [[0, '#1E9464'], [1, '#0A4D33']]); rr(g, -280, -235, 560, 150, 50); g.fill();
    g.fillStyle = COL.goldD; rr(g, -250, -95, 34, 95, 8); g.fill(); rr(g, 216, -95, 34, 95, 8); g.fill();
  } else {
    for (const sd of [-1, 1]) {
      g.fillStyle = vel(sd * 300 - 80, sd * 300 + 80); rr(g, sd * 300 - 72, -380, 144, 330, 56); g.fill();
      g.fillStyle = lg(g, 0, -420, 0, -330, [[0, '#2BB57B'], [1, '#0E5E3E']]); ell(g, sd * 300, -380, 86, 56); g.fill();
      g.strokeStyle = COL.gold; g.lineWidth = 6; ell(g, sd * 300, -380, 50, 30); g.stroke();
    }
    g.fillStyle = vel(-300, 300); rr(g, -300, -110, 600, 90, 30); g.fill();
    g.fillStyle = COL.gold; g.fillRect(-300, -112, 600, 6);
  }
  g.restore();
}
function mug(g, x, y, s, t) {
  g.save(); g.translate(x, y); g.scale(s, s);
  g.fillStyle = lg(g, -40, 0, 40, 0, [[0, '#FFFFFF'], [1, '#C9D3E0']]); rr(g, -38, -50, 76, 92, 14); g.fill();
  g.fillStyle = COL.red; g.fillRect(-38, -16, 76, 16); g.strokeStyle = '#DCE3EC'; g.lineWidth = 10; g.beginPath(); g.arc(44, -2, 22, -PI / 2, PI / 2); g.stroke();
  for (let k = 0; k < 3; k++) { const ph = (t * 0.6 + k / 3) % 1; g.strokeStyle = `rgba(255,255,255,${0.4 * (1 - ph)})`; g.lineWidth = 5; g.beginPath(); g.moveTo(-14 + k * 14, -60 - ph * 60); g.quadraticCurveTo(-4 + k * 14 + Math.sin(ph * 6) * 10, -80 - ph * 60, -14 + k * 14, -100 - ph * 60); g.stroke(); }
  g.restore();
}
// 21 — Santa laughs (close)
shot(34.25, 35.35, (g, t, u) => {
  const c = { x: 1000, y: 1500, z: lerp(2.1, 2.2, u) };
  blurBG(g, 4, gb => hall(gb, t, { x: 1150, y: 1300, z: 1.3 }, 'orderly'));
  camT(g, c);
  const b = Math.abs(Math.sin(t * 13));
  santa(g, t, { x: 1000, y: 2180, s: 0.95, bob: -b * 12, head: { tilt: -0.12 + b * 0.04, dy: -b * 6 }, face: { happy: 1, smile: 1, brow: 0.4, blush: 1 },
    armR: { t: [150, -470 + b * 20], pose: 'hold', front: true }, armL: { t: [-180, -380 - b * 20], pose: 'open', front: true },
    after: (gg, hp) => { const h = hp.R; if (h) mug(gg, h.h[0] + 4, h.h[1] - 10, 1, t); } });
});
// 22 — "should've used a system long ago!"
shot(35.35, 37.85, (g, t, u) => {
  const c = { x: 1000, y: 1520, z: lerp(2.0, 2.2, ioS(u)) };
  blurBG(g, 4, gb => hall(gb, t, { x: 850, y: 1300, z: 1.3 }, 'orderly'));
  camT(g, c);
  const L = lip('santa', t); const gest = Math.sin(t * 5) * 30 * L.o;
  const wink = win(t, 37.35, 37.8, 0.08, 0.12);
  santa(g, t, { x: 1000, y: 2180, s: 0.95, turn: 0.15, bob: talkBob('santa', t), head: { tilt: 0.05 * Math.sin(t * 2) }, face: { smile: 0.8, brow: 0.35, happy: wink * 0.0, eye: 1 - wink * 0.0, blush: 0.9, blink: wink },
    armR: { t: [170, -470 + gest], pose: 'hold', front: true }, armL: { t: [-230, -600 - gest], pose: 'open', front: true },
    after: (gg, hp) => { const h = hp.R; if (h) mug(gg, h.h[0] + 4, h.h[1] - 10, 1, t); } });
});
// 23 — CHRISTMAS SAVED
shot(37.85, 39.00, (g, t, u) => {
  const c = { x: 1000, y: 1700, z: lerp(1.05, 1.15, u) };
  hall(g, t, c, 'orderly');
  camT(g, c);
  [['elf1', 700, 2050], ['elf2', 1000, 2020], ['elf3', 1300, 2060]].forEach(([w, x, y], i) => { const j = Math.max(0, Math.sin((t - 37.9) * 9 + i * 1.3)) * 60;
    elf(g, t, w, { x, y: y - j, s: 0.72, face: { smile: 1, o: 0.55, happy: 0.6, brow: 0.5 }, armL: { t: [-150, -480], pose: 'mitten', front: true }, armR: { t: [150, -480], pose: 'mitten', front: true }, talk: false }); });
  g.setTransform(1, 0, 0, 1, 0, 0);
  const a = seg(t, 37.9, 38.15);
  bigTitle(g, 'CHRISTMAS SAVED', 510, 560, { size: 150, fam: 'Bebas', ls: 4, scale: lerp(1.6, 1, outBack(a)), alpha: a, glow: 'rgba(255,200,90,0.8)', maxw: 880, sw: 10, stroke: '#2A0508', shine: seg(t, 38.1, 38.7) });
  const ca = seg(t, 38.15, 38.35);
  g.save(); g.translate(510, 700); g.scale(outBack(ca), outBack(ca)); g.fillStyle = '#22B573'; circ(g, 0, 0, 62); g.fill(); g.strokeStyle = '#FFFFFF'; g.lineWidth = 14; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(-28, 2); g.lineTo(-6, 26); g.lineTo(32, -22); g.stroke(); g.restore();
  confetti(g, t, 37.95, 510, 700, 90, 950, 1);
});

// ---- scene 5: Christmas giveaway ----
// 24 — sleigh over the North Pole at night (moon + aurora)
shot(39.00, 40.40, (g, t, u) => {
  const c = { x: 540, y: lerp(820, 860, u), z: 1.0 };
  drawExterior(g, t, c, { alarm: 0, moon: [820, 330, 90] });
  g.setTransform(1, 0, 0, 1, 0, 0);
  const sx = lerp(1250, -250, u), sy = 560 + Math.sin(u * PI) * -80;
  // sparkle trail
  for (let i = 0; i < 40; i++) { const k = i / 40; sparkle(g, sx + 200 + k * 700, sy + 40 + Math.sin(k * 8 + t * 2) * 20 + k * 60, 10 * (1 - k), '#FFF3C4', (1 - k) * 0.9, t * 3 + i); }
  const ss = 0.42;
  for (let r = 0; r < 2; r++) for (let k = 0; k < 2; k++) drawDeerSide(g, { x: sx - 170 - r * 150 * ss * 2.2, y: sy - 20 + k * 30 - r * 10, s: ss * 0.9, phase: t * 10 + r + k, flip: true });
  drawSleigh(g, { x: sx + 120, y: sy + 30, s: ss, flip: true }, 'back');
  santa(g, t, { x: sx + 110, y: sy + 30, s: ss * 0.55, noLegs: true, noShadow: true, face: { smile: 0.9, happy: 0.5 }, armR: { t: [200, -800], pose: 'wave', front: true } });
  drawSleigh(g, { x: sx + 120, y: sy + 30, s: ss, flip: true }, 'front');
  snow(g, t, 60, 5, 3, 110, 0.6);
});
// 25 — close tracking: Santa waves from the sleigh
shot(40.40, 41.45, (g, t, u) => {
  g.setTransform(1, 0, 0, 1, 0, 0);
  camT(g, { x: 540 + (t - 40.4) * 60, y: 600, z: 1.0 }); drawSkyNight(g, t); g.setTransform(1, 0, 0, 1, 0, 0);
  moon(g, 830, 330, 80, 0.8);
  // moonlit cloud sea (moves right = we fly left)
  for (let L = 0; L < 3; L++) {
    const yb = 1500 + L * 150, sp = 300 + L * 350, col = ['#3B3F78', '#4B4A86', '#5E5A94'][L];
    g.fillStyle = col; g.beginPath(); g.moveTo(-50, H + 50);
    for (let i = 0; i <= 14; i++) { const x = -100 + i * 100; const off = (t * sp) % 200; g.lineTo(x + off - 100, yb - 50 * (0.6 + 0.4 * Math.sin(i * 1.7 + L * 3))); }
    g.lineTo(1200, H + 50); g.closePath(); g.fill();
    g.fillStyle = rgba('#C9D2FF', 0.12); ell(g, 540, yb - 30, 700, 40); g.fill();
  }
  for (let i = 0; i < 9; i++) { const x = ((hash(i) * 1700 + t * 900) % 1700 + 1700) % 1700 - 300; g.fillStyle = 'rgba(210,220,250,0.12)'; ell(g, x, 1150 + hash(i + 4) * 500, 280, 50); g.fill(); }
  const bob = Math.sin(t * 3) * 14;
  // reins
  g.strokeStyle = '#5A2A14'; g.lineWidth = 5; g.beginPath(); g.moveTo(560, 1080 + bob); g.quadraticCurveTo(470, 1040 + bob, 400, 990 + bob * 0.6); g.stroke();
  drawDeerSide(g, { x: 330, y: 1000 + bob * 0.6, s: 1.3, phase: t * 9, flip: true, scarf: true });
  drawSleigh(g, { x: 730, y: 1200 + bob, s: 0.85, flip: true }, 'back');
  const wv = Math.sin(t * 10) * 50;
  santa(g, t, { x: 735, y: 1170 + bob, s: 0.5, noLegs: true, noShadow: true, turn: -0.2, face: { smile: 1, happy: 0.3, brow: 0.4, lookX: -0.2 }, armR: { t: [280 + wv, -820], pose: 'wave', front: true }, armL: { t: [-250, -420], pose: 'fist' } });
  drawSleigh(g, { x: 730, y: 1200 + bob, s: 0.85, flip: true }, 'front');
  snow(g, t, 40, 6, 4, 60, 0.6, false, -700);
  snow(g, t, 14, 7, 14, 120, 0.6, true, -1200);
});
// 26 — a gift flies in and pops: FREE!
shot(41.45, 42.55, (g, t, u) => {
  dashBG(g, t);
  const fly = outC(seg(t, 41.45, 41.72)); const pop = outC(seg(t, 41.74, 42.0));
  g.setTransform(1, 0, 0, 1, 0, 0);
  rays(g, 540, 900, 1500, 24, pop, t * 0.3, '#FFE08A');
  mysteryGift(g, lerp(1300, 540, fly), lerp(1500, 1250, fly), 0.8, t, pop, 1);
  confetti(g, t, 41.76, 540, 1000, 110, 1100, 4);
  const a = seg(t, 41.74, 41.92);
  bigTitle(g, 'แจกฟรี!', 510, 760, { size: 230, fam: 'Kanit', weight: 900, scale: lerp(2.2, 1, outBack(a)), alpha: a, rot: -0.04, stroke: '#7A0B1C', sw: 26, glow: 'rgba(255,60,60,0.8)', shine: seg(t, 41.95, 42.5) });
});
// 27 — the system rises out of the gift
shot(42.55, 45.35, (g, t, u) => {
  dashBG(g, t);
  const up = outC(seg(t, 42.55, 43.15));
  g.setTransform(1, 0, 0, 1, 0, 0);
  bigTitle(g, 'แจกฟรี! ระบบติดตามงาน', 510, 270, { size: 84, fam: 'Kanit', weight: 900, alpha: seg(t, 42.6, 42.85), maxw: 860, stroke: '#2A0508', sw: 12 });
  bigTitle(g, 'TASK MANAGEMENT SYSTEM', 510, 380, { size: 92, fam: 'Bebas', ls: 4, alpha: seg(t, 43.4, 43.65), scale: lerp(1.2, 1, outC(seg(t, 43.4, 43.7))), glow: 'rgba(255,200,90,0.8)', maxw: 880, sw: 0, shine: seg(t, 43.7, 44.4) });
  magic(g, t, 42.55, 510, 1640, 50, 1000, 6);
  dashboard(g, 510, lerp(1500, 905, up), lerp(0.5, 0.68, up), t, { build: seg(t, 42.7, 43.4), progAnim: seg(t, 42.9, 43.6) });
  mysteryGift.noLid = true; mysteryGift(g, 510, 1840, 0.62, t, 1, 1); mysteryGift.noLid = false;
});
// 28 — New Year fireworks over the factory
function firework(g, t, t0, x, y, col, n = 40, r = 260) {
  const u = t - t0; if (u < 0 || u > 1.8) return;
  if (u < 0.35) { const k = u / 0.35; g.fillStyle = '#FFF3C4'; circ(g, x, lerp(y + 600, y, outQ(k)), 5); g.fill(); return; }
  const v = u - 0.35; const a = 1 - seg(v, 0.6, 1.45);
  for (let i = 0; i < n; i++) { const an = i / n * TAU; const rr_ = r * outC(clamp(v / 0.7)); const px = x + Math.cos(an) * rr_, py = y + Math.sin(an) * rr_ + v * v * 90;
    sparkle(g, px, py, 9, col, a, an); g.strokeStyle = rgba(col, 0.35 * a); g.lineWidth = 3; g.beginPath(); g.moveTo(x + Math.cos(an) * rr_ * 0.6, y + Math.sin(an) * rr_ * 0.6 + v * v * 60); g.lineTo(px, py); g.stroke(); }
  glow(g, x, y, r * 1.2, col, 0.25 * a);
}
shot(45.35, 46.60, (g, t, u) => {
  const c = { x: 540, y: lerp(900, 960, u), z: lerp(1.08, 1.0, u) };
  drawExterior(g, t, c, { alarm: 0, moon: [170, 260, 60] });
  g.setTransform(1, 0, 0, 1, 0, 0);
  firework(g, t, 45.3, 300, 420, '#FFD54A'); firework(g, t, 45.55, 780, 330, '#FF5A6A', 44, 300); firework(g, t, 45.85, 560, 560, '#6BE3A1', 36, 220); firework(g, t, 46.1, 860, 600, '#7FC8FF', 36, 220);
  snow(g, t, 50, 8, 3, 100, 0.5);
});
// 29 — new year: all tasks done, calendar flips
shot(46.60, 49.10, (g, t, u) => {
  const c = { x: 1000, y: 1700, z: lerp(1.15, 1.25, u) };
  blurBG(g, 2, gb => hall(gb, t, { x: 1000, y: 1500, z: 1.0 }, 'orderly', { done: true }));
  camT(g, c);
  [['elf1', 700, 2050], ['elf3', 1300, 2060]].forEach(([w, x, y], i) => { const j = Math.max(0, Math.sin((t - 46.6) * 7 + i * 1.5)) * 40; elf(g, t, w, { x, y: y - j, s: 0.7, face: { smile: 1, happy: 0.5 }, armL: { t: [-150, -470], pose: 'mitten', front: true }, armR: { t: [150, -470], pose: 'mitten', front: true }, talk: false }); });
  santa(g, t, { x: 1000, y: 2150, s: 0.82, face: { smile: 1, happy: 0.4, blush: 0.9 }, armR: { t: [220, -800], pose: 'hold', front: true }, armL: { t: [-240, -360], pose: 'open' }, after: (gg, hp) => { const h = hp.R; if (h) mug(gg, h.h[0] + 4, h.h[1] - 10, 1, t); } });
  g.setTransform(1, 0, 0, 1, 0, 0);
  // desk calendar 24 ธ.ค. -> 1 ม.ค.
  const flip = seg(t, 47.4, 47.75);
  g.save(); g.translate(250, 520); g.rotate(-0.05);
  g.fillStyle = '#2A2A30'; rr(g, -130, -150, 260, 300, 24); g.fill();
  const page = (s1, s2, col) => { g.fillStyle = '#FFFFFF'; rr(g, -116, -120, 232, 256, 18); g.fill(); g.fillStyle = col; rr(g, -116, -120, 232, 70, 18); g.fill(); g.fillRect(-116, -80, 232, 30); txt(g, s2, 0, -68, { size: 34, weight: 800, fill: '#FFFFFF' }); txt(g, s1, 0, 80, { size: 120, fam: 'Bebas', weight: 400, fill: '#1B1420' }); };
  if (flip < 0.5) { page('24', 'ธ.ค.', COL.red); g.save(); g.scale(1, 1 - flip * 2); g.restore(); }
  else page('1', 'ม.ค.', COL.green);
  if (flip > 0 && flip < 1) { g.save(); g.scale(1, Math.abs(Math.cos(flip * PI))); g.fillStyle = 'rgba(255,255,255,0.9)'; rr(g, -116, -120, 232, 256, 18); g.fill(); g.restore(); }
  g.restore();
  const ha = seg(t, 47.8, 48.05); bigTitle(g, 'HAPPY NEW YEAR', 640, 430, { size: 100, fam: 'Bebas', ls: 4, alpha: ha, scale: lerp(1.3, 1, outBack(ha)), maxw: 560, sw: 8, glow: 'rgba(255,200,90,0.7)' });
  confetti(g, t, 47.8, 640, 450, 70, 800, 7);
});
// 30 — CTA: Santa points down to the comments
shot(49.10, 51.20, (g, t, u) => {
  const c = { x: 1000, y: 1500, z: lerp(1.8, 1.95, u) };
  blurBG(g, 4, gb => hall(gb, t, { x: 1000, y: 1300, z: 1.2 }, 'orderly', { done: true }));
  camT(g, c);
  const pt = outBack(seg(t, 49.3, 49.6));
  santa(g, t, { x: 1000, y: 2160, s: 0.95, turn: 0.1, head: { tilt: 0.06, dy: 4 }, face: { smile: 1, brow: 0.5, lookY: 0.4, blush: 0.9 }, armR: { t: [lerp(200, 260, pt), lerp(-380, -170, pt)], pose: 'point', front: true }, armL: { t: [-230, -380], pose: 'open' } });
  g.setTransform(1, 0, 0, 1, 0, 0);
  const a = seg(t, 49.35, 49.6);
  bigTitle(g, 'คอมเมนต์ “Merry Christmas” 🎄', 510, 330, { size: 70, fam: 'Kanit', weight: 900, alpha: a, scale: lerp(1.3, 1, outBack(a)), maxw: 880, stroke: '#2A0508', sw: 12 });
  bigTitle(g, 'เพื่อรับระบบฟรี', 510, 440, { size: 76, fam: 'Kanit', weight: 900, alpha: seg(t, 49.6, 49.85), fill: '#FFFFFF', stroke: '#C8102E', sw: 14 });
});
// 31 — CTA: comment box typing "Merry Christmas 🎄"
shot(51.20, 53.80, (g, t, u) => {
  const c = { x: 1000, y: 1650, z: 1.2 };
  blurBG(g, 5, gb => hall(gb, t, { x: 1000, y: 1400, z: 1.1 }, 'orderly', { done: true }));
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = 'rgba(10,8,20,0.35)'; g.fillRect(0, 0, W, H);
  camT(g, c);
  elf(g, t, 'elf1', { x: 700, y: 2250, s: 0.8, face: { smile: 1, happy: 0.3 }, armR: { t: [150, -200], pose: 'point', front: true }, talk: false });
  elf(g, t, 'elf3', { x: 1320, y: 2270, s: 0.82, flip: true, face: { smile: 1, happy: 0.3 }, armR: { t: [150, -200], pose: 'point', front: true }, talk: false });
  g.setTransform(1, 0, 0, 1, 0, 0);
  bigTitle(g, 'คอมเมนต์ “Merry Christmas” 🎄', 510, 330, { size: 70, fam: 'Kanit', weight: 900, maxw: 880, stroke: '#2A0508', sw: 12 });
  bigTitle(g, 'เพื่อรับระบบฟรี', 510, 440, { size: 76, fam: 'Kanit', weight: 900, fill: '#FFFFFF', stroke: '#C8102E', sw: 14, scale: 1 + 0.04 * Math.sin(t * 6) });
  const full = 'Merry Christmas 🎄'; const chars = [...full]; const n = Math.floor(clamp(seg(t, 51.5, 52.9)) * chars.length);
  commentBox(g, 510, 1150, 1.0 * outBack(seg(t, 51.2, 51.45)), chars.slice(0, n).join(''), Math.floor(t * 3) % 2 === 0);
  const sent = seg(t, 53.1, 53.3); if (sent > 0) { g.save(); g.globalAlpha = sent; txt(g, '✓ ส่งแล้ว', 510, 1260, { size: 40, weight: 800, fill: '#7CFFB8' }); g.restore(); }
  confetti(g, t, 53.15, 510, 1150, 50, 700, 9);
});
// 32 — ending card
shot(53.80, 58.10, (g, t, u) => {
  const c = { x: 1500, y: 1450, z: lerp(1.25, 1.18, u) };
  blurBG(g, 2, gb => hall(gb, t, c, 'calm', { done: true }));
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = lg(g, 0, 0, 0, H, [[0, 'rgba(6,10,30,0.6)'], [0.42, 'rgba(6,10,30,0.15)'], [1, 'rgba(6,10,30,0.5)']]); g.fillRect(0, 0, W, H);
  bokeh(g, t, 30, 11, ['#FFD978', '#FF7A6A', '#7DE8B0'], 16, 60, 0.3);
  const wave = Math.sin(t * 7);
  const Y = -160;   // lineup lifted above the subtitle band
  drawDeerFront(g, { x: 905, y: 1290 + Y, s: 0.6, blink: blinkAt(t, 21), happy: 0.2, smile: 0.8, tilt: 0.05 * Math.sin(t * 1.5) });
  elf(g, t, 'elf2', { x: 265, y: 1560 + Y, s: 0.6, face: { smile: 1, happy: 0.2 }, armR: { t: [130, -420 + wave * 30], pose: 'mittenUp', front: true }, talk: false });
  elf(g, t, 'elf3', { x: 790, y: 1600 + Y, s: 0.62, flip: true, face: { smile: 1, happy: 0.3 }, talk: false });
  santa(g, t, { x: 525, y: 1640 + Y, s: 0.58, face: { smile: 1, blush: 0.9 }, armR: { t: [260 + wave * 40, -820], pose: 'wave', front: true }, armL: { t: [-240, -360], pose: 'open' } });
  elf(g, t, 'elf1', { x: 125, y: 1660 + Y, s: 0.58, face: { smile: 1, happy: 0.4 }, armR: { t: [130, -430 - wave * 30], pose: 'mittenUp', front: true }, talk: false });
  // foreground gifts (soft focus)
  g.save(); g.filter = 'blur(6px)';
  [[120, 1700, 230, 200, COL.red, COL.gold], [330, 1760, 200, 170, COL.green2, COL.snow], [700, 1740, 240, 210, COL.gold, COL.red], [930, 1690, 200, 180, COL.red2, COL.gold]].forEach(b => giftBox(g, ...b));
  g.restore();
  snow(g, t, 80, 12, 3, 90, 0.7); snow(g, t, 16, 13, 12, 140, 0.55, true);
  const a1 = seg(t, 53.95, 54.4), a2 = seg(t, 54.3, 54.75), a3 = seg(t, 54.9, 55.35), a4 = seg(t, 55.6, 56.1);
  bigTitle(g, 'MERRY CHRISTMAS', 510, 300, { size: 104, fam: 'Cinzel', weight: 900, alpha: a1, scale: lerp(1.15, 1, outC(a1)), maxw: 880, sw: 0, glow: 'rgba(255,200,90,0.9)', shine: seg(t, 54.4, 55.2) });
  bigTitle(g, '& HAPPY NEW YEAR', 510, 400, { size: 64, fam: 'Cinzel', weight: 700, alpha: a2, scale: lerp(1.15, 1, outC(a2)), maxw: 820, sw: 0, glow: 'rgba(255,200,90,0.7)' });
  g.save(); g.globalAlpha = a3; g.strokeStyle = rgba(COL.gold, 0.8); g.lineWidth = 3; g.beginPath(); g.moveTo(230, 450); g.lineTo(790, 450); g.stroke(); g.restore();
  txt(g, 'เริ่มต้นปีใหม่', 510, 522, { size: 54, weight: 700, alpha: a3, fill: '#FFFFFF', shadow: 'rgba(0,0,0,0.6)' });
  txt(g, 'ด้วยการทำงานที่เป็นระบบ', 510, 592, { size: 54, weight: 700, alpha: a3, fill: '#FFFFFF', shadow: 'rgba(0,0,0,0.6)' });
  g.save(); g.globalAlpha = a4; g.fillStyle = 'rgba(10,14,30,0.6)'; rr(g, 230, 640, 560, 80, 40); g.fill(); g.strokeStyle = rgba(COL.gold, 0.9); g.lineWidth = 3; rr(g, 230, 640, 560, 80, 40); g.stroke(); g.restore();
  txt(g, 'SMARTFLOW SYSTEMS', 510, 694, { size: 44, weight: 800, alpha: a4, ls: 6, grad: [[0, '#FFF3C4'], [1, COL.gold]] });
});
