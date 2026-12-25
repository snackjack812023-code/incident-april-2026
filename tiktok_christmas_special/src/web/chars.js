// ---------- original cast: Santa, three elves, reindeer, sleigh ----------
// All characters draw in local space: origin = ground point between the feet, y up = negative.

// ---- gloved / mitten hand. dir = forearm angle (rad). pose: open|fist|point|wave|hold|palm ----
function hand(g, p, dir, r, pose, col, colD, flip = 1) {
  g.save(); g.translate(p[0], p[1]); g.rotate(dir); g.scale(1, flip);
  const grd = rg(g, -r * 0.3, -r * 0.4, r * 0.1, r * 1.3, [[0, shade(col, 0.25)], [1, colD]]);
  g.fillStyle = grd; g.strokeStyle = rgba('#000000', 0.18); g.lineWidth = r * 0.06;
  const finger = (ang, len, w) => { g.save(); g.rotate(ang); limb(g, [r * 0.55, 0], [r * 0.55 + len, 0], w, w * 0.9); g.fill(); g.stroke(); g.restore(); };
  if (pose === 'fist' || pose === 'hold') {
    rr(g, -r * 0.7, -r * 0.75, r * 1.55, r * 1.5, r * 0.6); g.fill(); g.stroke();
    g.strokeStyle = rgba('#000000', 0.22); g.beginPath(); for (let k = -1; k <= 1; k++) { g.moveTo(r * 0.55, k * r * 0.42); g.lineTo(r * 0.85, k * r * 0.42); } g.stroke();
    g.fillStyle = grd; ell(g, r * 0.1, -r * 0.78, r * 0.55, r * 0.3, -0.3); g.fill();   // thumb
  } else if (pose === 'point') {
    rr(g, -r * 0.7, -r * 0.7, r * 1.4, r * 1.4, r * 0.6); g.fill(); g.stroke();
    finger(-0.05, r * 1.05, r * 0.42);
    g.fillStyle = grd; ell(g, r * 0.2, -r * 0.72, r * 0.5, r * 0.28, -0.4); g.fill();
  } else if (pose === 'mitten' || pose === 'mittenUp') {
    ell(g, r * 0.15, 0, r * 0.95, r * 0.78); g.fill(); g.stroke();
    g.fillStyle = grd; ell(g, -r * 0.1, (pose === 'mittenUp' ? 1 : -1) * r * 0.72, r * 0.42, r * 0.26, (pose === 'mittenUp' ? 0.5 : -0.5)); g.fill(); g.stroke();
  } else {   // open / wave / palm
    const spread = pose === 'wave' ? 0.32 : 0.2;
    for (let k = 0; k < 4; k++) finger((k - 1.5) * spread, r * (k === 0 || k === 3 ? 0.72 : 0.88), r * 0.36);
    g.fillStyle = grd; ell(g, 0, 0, r * 0.82, r * 0.78); g.fill(); g.stroke();
    finger(-1.25, r * 0.6, r * 0.38);   // thumb
  }
  g.restore();
}

// ---- arm: shoulder s -> hand target, returns hand point/dir. sleeve colors, cuff ----
function arm(g, s, target, l1, l2, w0, w1, bend, sleeve, sleeveD, cuff, handCol, handColD, hr, pose, flipHand = 1, hrot = 0) {
  const [e, h] = ik(s, target, l1, l2, bend);
  g.fillStyle = lg(g, s[0] - w0, s[1], s[0] + w0, s[1], [[0, shade(sleeve, 0.12)], [1, sleeveD]]);
  limb(g, s, e, w0, w0 * 0.9); g.fill();
  limb(g, e, h, w0 * 0.9, w1); g.fill();
  const dir = Math.atan2(h[1] - e[1], h[0] - e[0]);
  if (cuff) { g.save(); g.translate(h[0], h[1]); g.rotate(dir); g.fillStyle = lg(g, 0, -w1, 0, w1, [[0, '#FFFFFF'], [1, '#C9D3E0']]); rr(g, -w1 * 0.55, -w1 * 0.62, w1 * 0.6, w1 * 1.24, w1 * 0.3); g.fill(); g.restore(); }
  const hp = [h[0] + Math.cos(dir) * hr * 0.55, h[1] + Math.sin(dir) * hr * 0.55];
  hand(g, hp, dir + hrot, hr, pose, handCol, handColD, flipHand);
  return { e, h: hp, dir };
}

// ---- generic mouth (inside face transform). o open 0..1, w wide 0..1, smile -1..1 ----
function mouth(g, x, y, o, w, smile, sz, lipCol = '#8E2A2A', teeth = true) {
  const mw = sz * (0.62 + w * 0.5 - o * 0.12) * (1 + Math.max(0, smile) * 0.25), mh = sz * (0.06 + o * 0.95);
  const cy = -smile * sz * 0.18;   // corner lift
  g.save(); g.translate(x, y);
  if (mh < sz * 0.12) {   // closed line / smile
    g.strokeStyle = lipCol; g.lineWidth = sz * 0.12; g.lineCap = 'round';
    g.beginPath(); g.moveTo(-mw / 2, cy); g.quadraticCurveTo(0, smile * sz * 0.28 + mh, mw / 2, cy); g.stroke();
  } else {
    g.beginPath(); g.moveTo(-mw / 2, cy);
    g.bezierCurveTo(-mw * 0.3, -mh * 0.45 + cy * 0.3, mw * 0.3, -mh * 0.45 + cy * 0.3, mw / 2, cy);
    g.bezierCurveTo(mw * 0.35, mh * 0.75 + smile * sz * 0.2, -mw * 0.35, mh * 0.75 + smile * sz * 0.2, -mw / 2, cy);
    g.closePath(); g.fillStyle = '#3B0D12'; g.fill();
    g.save(); g.clip();
    g.fillStyle = '#C24555'; ell(g, 0, mh * 0.62, mw * 0.36, mh * 0.42); g.fill();   // tongue
    if (teeth && o > 0.22) { g.fillStyle = '#FBF7EF'; rr(g, -mw * 0.36, -mh * 0.55, mw * 0.72, mh * 0.28, mh * 0.08); g.fill(); }
    g.restore();
    g.strokeStyle = rgba('#5A1A1A', 0.6); g.lineWidth = sz * 0.05; g.stroke();
  }
  g.restore();
}

// ---- eye: sclera, iris, lids. open 0..1, happy 0..1 (arc), look [-1..1] ----
function eye(g, x, y, rx, ry, o, happy, lookX, lookY, iris, irisR, lidCol, side) {
  g.save(); g.translate(x, y);
  if (happy > 0.55) {   // closed happy arc
    g.strokeStyle = '#2A1A14'; g.lineWidth = rx * 0.32; g.lineCap = 'round';
    g.beginPath(); g.moveTo(-rx * 0.9, ry * 0.15); g.quadraticCurveTo(0, -ry * 1.05, rx * 0.9, ry * 0.15); g.stroke(); g.restore(); return;
  }
  const oo = clamp(o) * (1 - happy * 0.6);
  if (oo < 0.08) { g.strokeStyle = '#2A1A14'; g.lineWidth = rx * 0.25; g.lineCap = 'round'; g.beginPath(); g.moveTo(-rx * 0.95, 0); g.quadraticCurveTo(0, ry * 0.35, rx * 0.95, 0); g.stroke(); g.restore(); return; }
  ell(g, 0, 0, rx, ry); g.fillStyle = '#FFFFFF'; g.fill();
  g.save(); ell(g, 0, 0, rx, ry); g.clip();
  g.fillStyle = rg(g, 0, -ry * 0.2, 0, ry * 1.2, [[0, 'rgba(0,0,0,0)'], [1, 'rgba(40,60,110,0.25)']]); g.fillRect(-rx, -ry, 2 * rx, 2 * ry);
  const ix = lookX * rx * 0.42, iy = lookY * ry * 0.35;
  g.fillStyle = rg(g, ix, iy - irisR * 0.3, irisR * 0.1, irisR, [[0, shade(iris, 0.35)], [1, shade(iris, -0.35)]]); circ(g, ix, iy, irisR); g.fill();
  g.fillStyle = '#0D0A0A'; circ(g, ix, iy, irisR * 0.5); g.fill();
  g.fillStyle = '#FFFFFF'; circ(g, ix - irisR * 0.35, iy - irisR * 0.4, irisR * 0.28); g.fill(); circ(g, ix + irisR * 0.3, iy + irisR * 0.3, irisR * 0.12); g.fill();
  // upper lid
  const lid = -ry + (1 - oo) * ry * 2.05;
  g.fillStyle = lidCol; g.beginPath(); g.moveTo(-rx * 1.2, -ry * 1.3); g.lineTo(rx * 1.2, -ry * 1.3); g.lineTo(rx * 1.2, lid); g.quadraticCurveTo(0, lid + ry * 0.35 * oo, -rx * 1.2, lid); g.fill();
  // lower lid (happy squint)
  if (happy > 0) { const ll = ry - happy * ry * 0.9; g.beginPath(); g.moveTo(-rx * 1.2, ry * 1.3); g.lineTo(rx * 1.2, ry * 1.3); g.lineTo(rx * 1.2, ll); g.quadraticCurveTo(0, ll - ry * 0.4, -rx * 1.2, ll); g.fill(); }
  g.restore();
  g.strokeStyle = 'rgba(40,20,10,0.55)'; g.lineWidth = rx * 0.12; g.beginPath(); g.ellipse(0, 0, rx, ry, 0, PI * 1.08 + 0.0, PI * 1.92); g.stroke();
  g.restore();
}

// =================================== SANTA ===================================
// o: {x,y,s,flip,lean,bob,turn, face:{brow,browTilt,eye,happy,lookX,lookY,smile,blush,o,w}, armL/armR:{t:[x,y],pose,front,bend}, legs:{phase,stride,sit}, hat:{flop}, beardJaw}
const SANTA = { coat: '#C8102E', coatD: '#6E0A17', fur: '#FFFFFF', furD: '#C5CEDC', glove: '#16865B', gloveD: '#0A4A31', skin: '#F4C7A6', skinD: '#D8957A', beard: '#FFFFFF', beardD: '#B9C3D3' };
function furBand(g, pts, r, seed) {   // fluffy band along a polyline
  g.save();
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(L / (r * 0.7)));
    for (let k = 0; k <= n; k++) { const u = k / n, x = lerp(a[0], b[0], u), y = lerp(a[1], b[1], u); const rr_ = r * (0.85 + 0.3 * hash2(seed + i, k)); g.fillStyle = rg(g, x - rr_ * 0.35, y - rr_ * 0.4, rr_ * 0.1, rr_ * 1.05, [[0, '#FFFFFF'], [0.6, '#F1F4F9'], [1, '#B7C2D3']]); circ(g, x, y, rr_); g.fill(); }
  }
  g.restore();
}
function drawSanta(g, o) {
  const F = Object.assign({ brow: 0, browTilt: 0, eye: 1, happy: 0, lookX: 0, lookY: 0, smile: 0.2, blush: 0.6, o: 0, w: 0.4 }, o.face || {});
  const tn = o.turn || 0;
  g.save(); g.translate(o.x, o.y + (o.bob || 0)); g.scale((o.flip ? -1 : 1) * o.s, o.s); g.rotate(o.lean || 0);
  if (!o.noShadow) softShadow(g, 0, 0, 270, 40, 0.4);
  const legs = o.legs || {};
  const sit = legs.sit;
  // ---- legs & boots ----
  if (!o.noLegs) {
    const ph = legs.phase || 0, st = legs.stride || 0;
    for (const sd of [-1, 1]) {
      const sw = Math.sin(ph + (sd > 0 ? 0 : PI)) * st, lift = Math.max(0, Math.cos(ph + (sd > 0 ? 0 : PI))) * st * 0.5;
      const fx = sd * 72 + sw * 60 + tn * 20, fy = sit ? 0 : -lift * 50;
      g.fillStyle = lg(g, fx - 40, 0, fx + 40, 0, [[0, '#B50E28'], [1, '#6E0A17']]);
      if (sit) { ell(g, sd * 92, -128, 86, 62); g.fill(); limb(g, [sd * 96, -110], [sd * 104, -70], 84, 80); g.fill(); }
      else { limb(g, [sd * 72 + tn * 10, -175], [fx, fy - 60], 96, 86); g.fill(); }
      g.fillStyle = lg(g, fx, fy - 90, fx, fy, [[0, '#2B2B33'], [1, '#0E0E12']]);
      const bx = sit ? sd * 104 : fx; const fy2 = sit ? 0 : fy;
      rr(g, bx - 46, fy2 - 95, 92, 80, 26); g.fill();
      ell(g, bx + sd * 26, fy2 - 22, 64, 26); g.fill();
      g.fillStyle = 'rgba(255,255,255,0.18)'; ell(g, bx + sd * 30 - 10, fy2 - 34, 26, 7, -0.1); g.fill();
      furBand(g, [[bx - 46, fy2 - 92], [bx + 46, fy2 - 92]], 15, 40 + sd);
    }
  }
  // ---- back arms ----
  const SH = { L: [-158 + tn * 18, -560], R: [158 + tn * 18, -560] };
  const armDef = (k) => Object.assign({ t: k === 'L' ? [-250, -320] : [250, -320], pose: 'open', front: false, bend: k === 'L' ? -1 : 1 }, o['arm' + k] || {});
  const drawArm = k => { const a = armDef(k); return arm(g, SH[k], a.t, 168, 158, 88, 72, a.bend, SANTA.coat, SANTA.coatD, true, SANTA.glove, SANTA.gloveD, 42 * (a.hs || 1), a.pose, a.flipHand || 1, a.hrot || 0); };
  const handPts = {};
  ['L', 'R'].forEach(k => { if (!armDef(k).front) handPts[k] = drawArm(k); });
  // ---- coat body (egg-shaped belly, cylindrical shading) ----
  const bw = 250;
  const coat = () => { g.beginPath();
    g.moveTo(-108 + tn * 12, -632);
    g.bezierCurveTo(-150, -626, -186, -590, -196, -520);
    g.bezierCurveTo(-210, -440, -252, -380, -250, -305);
    g.bezierCurveTo(-248, -235, -226, -180, -204, -150);
    g.lineTo(204, -150);
    g.bezierCurveTo(226, -180, 248, -235, 250, -305);
    g.bezierCurveTo(252, -380, 210, -440, 196, -520);
    g.bezierCurveTo(186, -590, 150, -626, 108 + tn * 12, -632);
    g.closePath(); };
  coat();
  g.fillStyle = lg(g, -bw, 0, bw, 0, [[0, '#B90D27'], [0.28 - tn * 0.1, '#EC3047'], [0.62, SANTA.coat], [1, '#5E0814']]); g.fill();
  g.save(); g.clip();
  g.fillStyle = rg(g, -70 + tn * 40, -420, 10, 260, [[0, 'rgba(255,190,190,0.30)'], [1, 'rgba(255,190,190,0)']]); g.fillRect(-300, -700, 600, 600);
  g.fillStyle = lg(g, 0, -240, 0, -150, [[0, 'rgba(50,0,8,0)'], [1, 'rgba(50,0,8,0.38)']]); g.fillRect(-300, -260, 600, 120);
  g.fillStyle = lg(g, 0, -620, 0, -470, [[0, 'rgba(40,0,6,0.45)'], [1, 'rgba(40,0,6,0)']]); g.fillRect(-300, -640, 600, 180);   // AO under beard
  // belt (follows belly curvature)
  const by = -335;
  g.fillStyle = lg(g, 0, by - 26, 0, by + 26, [[0, '#3A363C'], [0.45, '#141317'], [1, '#050507']]);
  g.beginPath(); g.moveTo(-300, by - 24); g.quadraticCurveTo(0, by - 2, 300, by - 24); g.lineTo(300, by + 24); g.quadraticCurveTo(0, by + 46, -300, by + 24); g.closePath(); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.10)'; g.beginPath(); g.moveTo(-300, by - 22); g.quadraticCurveTo(0, by, 300, by - 22); g.lineTo(300, by - 14); g.quadraticCurveTo(0, by + 8, -300, by - 14); g.fill();
  g.restore();
  // emerald piping along the fur (original detail)
  g.strokeStyle = SANTA.glove; g.lineWidth = 7;
  g.beginPath(); g.moveTo(tn * 30 - 30, -560); g.lineTo(tn * 34 - 30, -186); g.moveTo(tn * 30 + 30, -560); g.lineTo(tn * 34 + 30, -186); g.stroke();
  furBand(g, [[tn * 30, -560], [tn * 34, -178]], 24, 7);
  furBand(g, [[-206, -164], [-80, -152], [80, -152], [206, -164]], 26, 13);
  const by2 = -335;
  // buckle
  const bx0 = tn * 32; g.fillStyle = lg(g, 0, by2 - 34, 0, by2 + 40, [[0, '#FFF0BE'], [0.45, COL.gold], [1, COL.goldD]]);
  rr(g, bx0 - 44, by2 - 28, 88, 66, 12); g.fill(); g.fillStyle = '#141317'; rr(g, bx0 - 27, by2 - 12, 54, 34, 7); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.6)'; rr(g, bx0 - 38, by2 - 24, 28, 8, 4); g.fill();
  // pocket watch chain
  g.strokeStyle = COL.gold; g.lineWidth = 5; g.beginPath(); g.moveTo(bx0 + 48, by2 + 30); g.quadraticCurveTo(bx0 + 100, by2 + 92, bx0 + 150, by2 + 40); g.stroke();
  g.fillStyle = lg(g, 0, by2 + 30, 0, by2 + 70, [[0, '#FFF0BE'], [1, COL.goldD]]); circ(g, bx0 + 153, by2 + 46, 15); g.fill();
  // ---- head ----
  const hd = o.head || {};
  const hx = tn * 26 + (hd.dx || 0), hy = -728 + (hd.dy || 0);
  g.save(); g.translate(hx, hy); g.rotate(hd.tilt || 0); g.scale(1.16, 1.16);
  const jaw = (F.o || 0) * 16;
  // beard (back mass)
  const beardPts = [];
  for (let i = 0; i <= 18; i++) {
    const a = PI * 0.06 + i / 18 * PI * 0.88; const rx = 132, ry = 205 + jaw;
    const r = 1 + 0.07 * Math.sin(i * 2.7 + 1) + 0.05 * hash(i + 3);
    beardPts.push([Math.cos(a) * rx * r + tn * 8 * Math.sin(a), 18 + Math.sin(a) * ry * r]);
  }
  beardPts.push([-118, -10], [-110, -40]); beardPts.unshift([110, -40], [118, -10]);
  g.beginPath(); curve(g, beardPts, true, 0.6);
  g.fillStyle = lg(g, 0, -20, 0, 230, [[0, SANTA.beard], [0.7, '#E7ECF4'], [1, SANTA.beardD]]); g.fill();
  g.save(); g.clip(); g.strokeStyle = 'rgba(150,165,190,0.35)'; g.lineWidth = 3;
  for (let i = 0; i < 16; i++) { const x = -110 + i * 15 + tn * 6; g.beginPath(); g.moveTo(x, 70 + 8 * Math.sin(i)); g.quadraticCurveTo(x + 6 * Math.sin(i * 3), 140, x - 4, 200 + jaw + 10 * hash(i)); g.stroke(); }
  g.restore();
  // face
  const fx = tn * 14;
  g.fillStyle = rg(g, fx - 35, -40, 10, 140, [[0, '#FFE1CC'], [0.6, SANTA.skin], [1, SANTA.skinD]]);
  ell(g, fx, -6, 106, 112); g.fill();
  g.save(); ell(g, fx, -6, 106, 112); g.clip(); g.fillStyle = lg(g, 0, -120, 0, -40, [[0, 'rgba(120,40,30,0.45)'], [1, 'rgba(120,40,30,0)']]); g.fillRect(-120, -130, 240, 100); g.restore();
  // ears
  g.fillStyle = SANTA.skinD; ell(g, fx - 104 + tn * 8, -4, 18, 30, 0.1); g.fill(); ell(g, fx + 104 + tn * 8, -4, 18, 30, -0.1); g.fill();
  // cheeks
  g.fillStyle = rgba('#E26E6E', 0.42 * F.blush + 0.12); circ(g, fx - 62, 26, 32); g.fill(); circ(g, fx + 62, 26, 32); g.fill();
  // eyes
  const ey = -18, ex = 40;
  const bl = F.blink || 0; const eo = F.eye * (1 - bl);
  eye(g, fx - ex + tn * 6, ey, 23, 26, eo, F.happy, F.lookX, F.lookY, '#5B3A26', 14.5, SANTA.skin, -1);
  eye(g, fx + ex + tn * 6, ey, 23, 26, eo, F.happy, F.lookX, F.lookY, '#5B3A26', 14.5, SANTA.skin, 1);
  // brows (bushy)
  for (const sd of [-1, 1]) {
    const tilt = (F.browTilt || 0) * sd + F.brow * -0.0; const lift = -56 - Math.max(0, F.brow) * 14 + Math.max(0, -F.brow) * 6;
    g.save(); g.translate(fx + sd * 44 + tn * 6, lift); g.rotate(sd * (-0.12 - F.brow * 0.28) + tilt);
    g.fillStyle = '#FFFFFF'; g.beginPath(); curve(g, [[-34, 8], [-20, -10], [6, -14], [34, -2], [30, 10], [0, 6], [-24, 14]], true); g.fill();
    g.strokeStyle = 'rgba(150,165,190,0.6)'; g.lineWidth = 3; g.stroke();
    g.restore();
  }
  // mouth (under the mustache)
  mouth(g, fx + tn * 8, 58 + jaw * 0.6, F.o, F.w, F.smile, 46, '#7A2525');
  // nose
  g.fillStyle = rg(g, fx + tn * 16 - 8, 4, 2, 34, [[0, '#FFB8A6'], [1, '#E07A6B']]); ell(g, fx + tn * 16, 14, 27, 24); g.fill();
  g.fillStyle = 'rgba(255,255,255,0.55)'; ell(g, fx + tn * 16 - 9, 5, 9, 6, -0.4); g.fill();
  // mustache
  for (const sd of [-1, 1]) {
    g.save(); g.translate(fx + tn * 12, 38); g.scale(sd, 1);
    g.beginPath(); g.moveTo(0, -6);
    g.bezierCurveTo(26, -18, 70, -14, 98, 6 - F.smile * 8);
    g.bezierCurveTo(112, 18, 108, 36 - F.smile * 6, 90, 30 - F.smile * 8);
    g.bezierCurveTo(66, 30, 40, 26, 0, 14);
    g.closePath();
    g.fillStyle = lg(g, 0, -15, 0, 30, [[0, '#FFFFFF'], [1, '#D4DBE6']]); g.fill();
    g.restore();
  }
  // sweat drop / anime stress vein options
  if (F.sweat) { g.fillStyle = rgba('#9FD4FF', 0.9 * F.sweat); g.beginPath(); g.moveTo(fx + 92, -70); g.quadraticCurveTo(fx + 108, -40, fx + 98, -30); g.quadraticCurveTo(fx + 82, -36, fx + 92, -70); g.fill(); }
  // ---- hat ----
  const flop = (o.hat && o.hat.flop) || 0;
  g.save();
  const tip = [150 + flop * 30, -190 + flop * 10];
  g.beginPath(); g.moveTo(-112, -82); g.bezierCurveTo(-90, -200, 10, -235, 60, -220); g.bezierCurveTo(110, -210, tip[0] - 20, tip[1] - 10, tip[0], tip[1]);
  g.bezierCurveTo(tip[0] - 10, tip[1] + 30, 90, -150, 112, -82); g.closePath();
  g.fillStyle = lg(g, -110, -220, 120, -90, [[0, '#E8263F'], [0.6, SANTA.coat], [1, SANTA.coatD]]); g.fill();
  furBand(g, [[-120, -86], [-40, -100], [40, -100], [120, -86]], 30, 21);
  g.fillStyle = rg(g, tip[0] - 8, tip[1] - 8, 3, 40, [[0, '#FFFFFF'], [1, '#C5CEDC']]); circ(g, tip[0], tip[1] + 6, 36); g.fill();
  g.restore();
  g.restore();   // head
  // ---- front arms ----
  if (o.before) o.before(g);
  ['L', 'R'].forEach(k => { if (armDef(k).front) handPts[k] = drawArm(k); });
  if (o.after) o.after(g, handPts);
  g.restore();
}

// =================================== ELVES ===================================
const ELF = {
  elf1: { tunic: '#1FA06F', tunicD: '#0B5A3C', collar: '#C8102E', hat: '#1FA06F', hatD: '#0B5A3C', hair: '#D9692B', hairD: '#9B4316', tights: ['#C8102E', '#FFFFFF'], shoe: '#C8102E', freckles: true, hatType: 'bell', iris: '#2F7A4D', chub: 1 },
  elf2: { tunic: '#C8102E', tunicD: '#6E0A17', collar: '#1FA06F', hat: '#C8102E', hatD: '#6E0A17', hair: '#4A2C1A', hairD: '#2A170D', tights: ['#1FA06F', '#FFFFFF'], shoe: '#1FA06F', glasses: true, hatType: 'long', iris: '#5B3A26', chub: 1 },
  elf3: { tunic: '#E0A526', tunicD: '#8C5F0C', collar: '#1FA06F', hat: '#C8102E', hatD: '#6E0A17', hair: '#1D1A1E', hairD: '#000000', tights: ['#C8102E', '#1FA06F'], shoe: '#7A4A26', sleepy: true, hatType: 'beanie', iris: '#3B2A20', chub: 1.18 },
};
const ELF_SKIN = '#F6CBA8', ELF_SKIND = '#DE9F7F';
// o: {who,x,y,s,flip,lean,bob,turn, face:{...}, armL/armR, legs:{phase,stride,jump}}
function drawElf(g, o) {
  const D = ELF[o.who]; const F = Object.assign({ brow: 0, browTilt: 0, eye: 1, happy: 0, lookX: 0, lookY: 0, smile: 0.3, blush: 0.5, o: 0, w: 0.4 }, o.face || {});
  const tn = o.turn || 0, ch = D.chub;
  g.save(); g.translate(o.x, o.y + (o.bob || 0)); g.scale((o.flip ? -1 : 1) * o.s, o.s);
  if (!o.noShadow) softShadow(g, 0, 0, 130 * ch, 22, 0.38);
  g.rotate(o.lean || 0);
  const legs = o.legs || {}; const ph = legs.phase || 0, st = legs.stride || 0;
  // legs: striped tights + curled shoes
  for (const sd of [-1, 1]) {
    const sw = Math.sin(ph + (sd > 0 ? 0 : PI)) * st, lift = Math.max(0, Math.cos(ph + (sd > 0 ? 0 : PI))) * st;
    const hip = [sd * 32 * ch, -150], ft = [sd * 38 * ch + sw * 55, -lift * 38];
    g.save(); limb(g, hip, [ft[0], ft[1] - 12], 30, 26); g.clip();
    for (let k = 0; k < 8; k++) { g.fillStyle = D.tights[k % 2]; g.fillRect(-200, -160 + k * 20, 400, 20); }
    g.restore();
    g.save(); g.translate(ft[0], ft[1] - 8); g.scale(sd, 1);
    g.fillStyle = lg(g, 0, -20, 0, 14, [[0, shade(D.shoe, 0.2)], [1, shade(D.shoe, -0.35)]]);
    g.beginPath(); g.moveTo(-22, -16); g.quadraticCurveTo(20, -22, 46, -12); g.quadraticCurveTo(66, -24, 62, -42); g.quadraticCurveTo(76, -22, 56, 0); g.quadraticCurveTo(10, 12, -24, 6); g.closePath(); g.fill();
    g.fillStyle = COL.gold; circ(g, 62, -44, 6); g.fill();
    g.restore();
  }
  const SH = { L: [-66 * ch + tn * 8, -312], R: [66 * ch + tn * 8, -312] };
  const armDef = k => Object.assign({ t: k === 'L' ? [-96 * ch, -175] : [96 * ch, -175], pose: 'open', front: false, bend: k === 'L' ? -1 : 1 }, o['arm' + k] || {});
  const drawArm = k => { const a = armDef(k); return arm(g, SH[k], a.t, 80, 74, 36, 30, a.bend, D.tunic, D.tunicD, false, ELF_SKIN, ELF_SKIND, 22 * (a.hs || 1), a.pose === 'open' ? 'mitten' : a.pose, a.flipHand || 1, a.hrot || 0); };
  const hp = {};
  ['L', 'R'].forEach(k => { if (!armDef(k).front) hp[k] = drawArm(k); });
  // tunic with zigzag hem
  g.beginPath(); g.moveTo(-58 * ch, -330);
  g.bezierCurveTo(-96 * ch, -300, -118 * ch, -200, -122 * ch, -150);
  const n = 6; for (let i = 0; i <= n; i++) { const x = lerp(-122 * ch, 122 * ch, i / n); g.lineTo(x, i % 2 ? -128 : -150 + (i === 0 || i === n ? 0 : 6)); }
  g.bezierCurveTo(118 * ch, -200, 96 * ch, -300, 58 * ch, -330); g.closePath();
  g.fillStyle = lg(g, -120, -330, 120, -140, [[0, shade(D.tunic, 0.18)], [0.55, D.tunic], [1, D.tunicD]]); g.fill();
  // belt
  g.fillStyle = '#2A1A12'; rr(g, -112 * ch, -212, 224 * ch, 24, 6); g.fill();
  g.fillStyle = COL.gold; rr(g, -16 + tn * 10, -216, 32, 32, 5); g.fill(); g.fillStyle = '#2A1A12'; rr(g, -8 + tn * 10, -208, 16, 16, 3); g.fill();
  // buttons
  g.fillStyle = COL.gold; for (let k = 0; k < 2; k++) { circ(g, tn * 10, -290 + k * 40, 6); g.fill(); }
  // pointed collar
  g.fillStyle = D.collar; g.beginPath();
  for (let i = 0; i <= 6; i++) { const a = PI + i / 6 * PI; const r = i % 2 ? 58 : 82; g.lineTo(tn * 8 + Math.cos(a) * r * ch * 0.95, -318 - Math.sin(a) * -r * 0.38 + 4); }
  g.closePath(); g.fill();
  // head
  const hd = o.head || {};
  g.save(); g.translate(tn * 14 + (hd.dx || 0), -418 + (hd.dy || 0)); g.rotate(hd.tilt || 0);
  // ears
  for (const sd of [-1, 1]) {
    g.save(); g.translate(sd * 84 + tn * 6, 4); g.scale(sd, 1);
    g.fillStyle = lg(g, 0, 0, 60, -40, [[0, ELF_SKIN], [1, ELF_SKIND]]);
    g.beginPath(); g.moveTo(-6, -26); g.quadraticCurveTo(40, -46, 70, -66); g.quadraticCurveTo(48, -10, 2, 26); g.closePath(); g.fill();
    g.fillStyle = rgba('#E79A8C', 0.7); g.beginPath(); g.moveTo(6, -14); g.quadraticCurveTo(36, -34, 56, -52); g.quadraticCurveTo(38, -12, 8, 12); g.closePath(); g.fill();
    g.restore();
  }
  g.fillStyle = rg(g, -28 + tn * 20, -30, 8, 120, [[0, '#FFE4CF'], [0.6, ELF_SKIN], [1, ELF_SKIND]]);
  ell(g, tn * 10, 0, 88 * (ch > 1 ? 1.06 : 1), 94); g.fill();
  // cheeks + freckles
  g.fillStyle = rgba('#EE8A80', 0.35 + 0.3 * F.blush); circ(g, -52 + tn * 10, 30, 20); g.fill(); circ(g, 52 + tn * 10, 30, 20); g.fill();
  if (D.freckles) { g.fillStyle = 'rgba(170,90,50,0.55)'; [[-58, 20], [-48, 30], [-62, 34], [52, 22], [60, 32], [46, 33]].forEach(([x, y]) => { circ(g, x + tn * 10, y, 3); g.fill(); }); }
  // eyes
  const eo = F.eye * (1 - (F.blink || 0)) * (D.sleepy ? 0.62 : 1);
  eye(g, -34 + tn * 14, -8, 22, 26, eo, F.happy, F.lookX, F.lookY, D.iris, 15, ELF_SKIN, -1);
  eye(g, 34 + tn * 14, -8, 22, 26, eo, F.happy, F.lookX, F.lookY, D.iris, 15, ELF_SKIN, 1);
  if (D.glasses) { g.strokeStyle = '#2B2B33'; g.lineWidth = 5; circ(g, -34 + tn * 14, -8, 32); g.stroke(); circ(g, 34 + tn * 14, -8, 32); g.stroke(); g.beginPath(); g.moveTo(-2 + tn * 14, -12); g.lineTo(2 + tn * 14, -12); g.stroke(); g.fillStyle = 'rgba(200,230,255,0.12)'; circ(g, -34 + tn * 14, -8, 30); g.fill(); circ(g, 34 + tn * 14, -8, 30); g.fill(); }
  // brows
  for (const sd of [-1, 1]) {
    g.save(); g.translate(sd * 36 + tn * 14, -48 - Math.max(0, F.brow) * 12 + Math.max(0, -F.brow) * 4); g.rotate(sd * (-0.1 - F.brow * 0.3) + (F.browTilt || 0) * sd);
    g.fillStyle = D.hairD; rr(g, -20, -5, 40, 10, 5); g.fill(); g.restore();
  }
  // nose
  g.fillStyle = rg(g, tn * 18 - 4, 10, 2, 18, [[0, '#FFC8B4'], [1, '#E58F7C']]); ell(g, tn * 18, 16, 14, 12); g.fill();
  // mouth
  mouth(g, tn * 14, 50, F.o, F.w, F.smile, 38, '#8A2D2D');
  // hair
  g.fillStyle = lg(g, 0, -100, 0, -40, [[0, D.hair], [1, D.hairD]]);
  if (o.who === 'elf1') { g.beginPath(); curve(g, [[-84, -40], [-70, -78], [-30, -92], [10, -96], [50, -86], [84, -48], [60, -58], [40, -50], [16, -62], [-6, -52], [-30, -64], [-50, -52]], true); g.fill(); }
  else if (o.who === 'elf2') { g.beginPath(); curve(g, [[-86, -30], [-80, -76], [-36, -96], [30, -96], [78, -72], [86, -30], [64, -64], [-10, -70], [-60, -58]], true); g.fill(); }
  else { g.beginPath(); curve(g, [[-82, -40], [-60, -84], [-10, -98], [40, -92], [80, -50], [30, -66], [10, -80], [-20, -64]], true); g.fill(); }
  // hats
  if (D.hatType === 'bell') {
    const tip = [-20 + (o.hatSway || 0) * 30, -250];
    g.beginPath(); g.moveTo(-90, -62); g.quadraticCurveTo(-60, -170, tip[0], tip[1]); g.quadraticCurveTo(40, -170, 92, -62); g.closePath();
    g.fillStyle = lg(g, -90, -200, 90, -60, [[0, shade(D.hat, 0.2)], [1, D.hatD]]); g.fill();
    g.fillStyle = D.collar; rr(g, -96, -78, 192, 30, 14); g.fill();
    g.fillStyle = lg(g, 0, tip[1] - 16, 0, tip[1] + 16, [[0, '#FFE9A3'], [1, COL.goldD]]); circ(g, tip[0], tip[1], 15); g.fill();
  } else if (D.hatType === 'long') {
    const sw = (o.hatSway || 0) * 24;
    g.beginPath(); g.moveTo(-92, -58); g.bezierCurveTo(-80, -190, 40, -210, 120 + sw, -150); g.bezierCurveTo(150 + sw, -130, 150 + sw, -96, 130 + sw, -86); g.bezierCurveTo(110, -130, 60, -130, 92, -58); g.closePath();
    g.fillStyle = lg(g, -90, -200, 120, -60, [[0, shade(D.hat, 0.2)], [1, D.hatD]]); g.fill();
    furBand(g, [[-98, -66], [0, -80], [98, -66]], 20, 31);
    g.fillStyle = '#FFFFFF'; circ(g, 128 + sw, -80, 20); g.fill();
  } else {
    g.save(); g.beginPath(); g.rect(-130, -220, 260, 160); g.clip();
    ell(g, 0, -78, 94, 92); g.fillStyle = lg(g, -90, 0, 90, 0, [[0, shade(D.hat, 0.15)], [1, D.hatD]]); g.fill(); g.clip();
    g.fillStyle = '#FFFFFF'; for (let k = 0; k < 3; k++) g.fillRect(-120, -150 + k * 26, 240, 11);
    g.fillStyle = 'rgba(0,0,0,0.18)'; g.fillRect(40, -220, 100, 170);
    g.restore();
    g.fillStyle = lg(g, 0, -86, 0, -50, [[0, shade(D.hat, -0.1)], [1, shade(D.hat, -0.4)]]); rr(g, -100, -84, 200, 32, 15); g.fill();
    g.fillStyle = rg(g, -8, -186, 2, 40, [[0, '#FFFFFF'], [1, '#C9D3E0']]); circ(g, (o.hatSway || 0) * 10, -176, 34); g.fill();
  }
  g.restore();
  if (o.before) o.before(g);
  ['L', 'R'].forEach(k => { if (armDef(k).front) hp[k] = drawArm(k); });
  if (o.after) o.after(g, hp);
  g.restore();
}

// =================================== REINDEER ===================================
// side view (flying/galloping). o: {x,y,s,phase,flip, scarf}
function drawDeerSide(g, o) {
  g.save(); g.translate(o.x, o.y); g.scale((o.flip ? -1 : 1) * o.s, o.s);
  const ph = o.phase || 0; const body = '#8A5A36', bodyD = '#4E2F18', belly = '#E8D2B0';
  // legs (gallop)
  const legs = [[-70, 0], [-50, PI * 0.35], [60, PI], [80, PI * 1.35]];
  for (const [lx, off] of legs) {
    const a = Math.sin(ph + off) * 0.7; const k = Math.max(0, Math.sin(ph + off + 1)) * 0.9;
    const p0 = [lx, 30], p1 = [lx + Math.sin(a) * 55, 30 + Math.cos(a) * 55], p2 = [p1[0] + Math.sin(a - k) * 50, p1[1] + Math.cos(a - k) * 50];
    g.strokeStyle = bodyD; g.lineWidth = 15; g.lineCap = 'round'; g.beginPath(); g.moveTo(...p0); g.lineTo(...p1); g.lineTo(...p2); g.stroke();
    g.fillStyle = '#231A14'; circ(g, p2[0], p2[1], 8); g.fill();
  }
  // body
  g.fillStyle = lg(g, 0, -40, 0, 60, [[0, shade(body, 0.15)], [1, bodyD]]); ell(g, 0, 10, 112, 50, -0.04); g.fill();
  g.fillStyle = rgba(belly, 0.8); ell(g, 0, 38, 80, 18); g.fill();
  // tail
  g.fillStyle = belly; ell(g, -112, -6, 16, 10, -0.6); g.fill();
  // neck + head
  g.fillStyle = lg(g, 80, -60, 140, 20, [[0, shade(body, 0.1)], [1, bodyD]]);
  g.beginPath(); g.moveTo(70, -20); g.quadraticCurveTo(110, -70, 140, -96); g.lineTo(170, -78); g.quadraticCurveTo(130, -30, 112, 20); g.closePath(); g.fill();
  g.save(); g.translate(158, -98); g.rotate(0.18 + Math.sin(ph) * 0.05);
  g.fillStyle = lg(g, -20, -30, 40, 30, [[0, shade(body, 0.2)], [1, bodyD]]); ell(g, 6, 0, 36, 26); g.fill();
  g.fillStyle = belly; ell(g, 36, 10, 24, 16, 0.2); g.fill();
  g.fillStyle = '#2A1C14'; circ(g, 56, 8, 9); g.fill(); g.fillStyle = 'rgba(255,255,255,0.5)'; circ(g, 53, 5, 3); g.fill();
  g.fillStyle = '#1A1210'; circ(g, 14, -8, 5); g.fill(); g.fillStyle = '#fff'; circ(g, 12, -10, 2); g.fill();
  g.fillStyle = bodyD; ell(g, -18, -18, 14, 7, -0.6); g.fill();
  // antlers
  g.strokeStyle = '#D9C29A'; g.lineWidth = 6; g.lineCap = 'round';
  g.beginPath(); g.moveTo(-6, -22); g.quadraticCurveTo(-18, -70, -40, -84); g.moveTo(-14, -50); g.lineTo(-38, -56); g.moveTo(-22, -66); g.lineTo(-8, -88);
  g.moveTo(6, -24); g.quadraticCurveTo(4, -66, 20, -82); g.moveTo(5, -50); g.lineTo(24, -60); g.stroke();
  g.restore();
  // harness + bell
  g.strokeStyle = COL.red; g.lineWidth = 12; g.beginPath(); g.moveTo(96, -30); g.quadraticCurveTo(60, 10, 40, 56); g.stroke();
  g.strokeStyle = COL.gold; g.lineWidth = 4; g.beginPath(); g.moveTo(96, -30); g.quadraticCurveTo(60, 10, 40, 56); g.stroke();
  g.fillStyle = lg(g, 0, 0, 0, 30, [[0, '#FFE9A3'], [1, COL.goldD]]); circ(g, 70, 20, 11); g.fill();
  if (o.scarf) { g.fillStyle = COL.green2; g.beginPath(); g.moveTo(118, -60); g.lineTo(150, -76); g.lineTo(154, -60); g.lineTo(124, -44); g.fill(); g.fillStyle = COL.red; g.fillRect(126, -58, 10, 8); }
  g.restore();
}
// front 3/4 reindeer bust for the ending lineup. o: {x,y,s,blink,smile,tilt,look}
function drawDeerFront(g, o) {
  g.save(); g.translate(o.x, o.y); g.scale(o.s, o.s); g.rotate(o.tilt || 0);
  const body = '#8A5A36', bodyD = '#4E2F18', belly = '#EBD6B4';
  // neck/chest
  g.fillStyle = lg(g, -90, -60, 90, 200, [[0, shade(body, 0.15)], [1, bodyD]]); ell(g, 0, 140, 110, 140); g.fill();
  g.fillStyle = belly; ell(g, 0, 160, 66, 100); g.fill();
  // scarf (knitted green/red)
  g.fillStyle = COL.green; rr(g, -100, 40, 200, 56, 26); g.fill();
  g.fillStyle = COL.red; for (let k = 0; k < 5; k++) { rr(g, -88 + k * 40, 52, 18, 32, 6); g.fill(); }
  g.fillStyle = COL.green; rr(g, 40, 70, 44, 120, 18); g.fill();
  // antlers
  g.strokeStyle = '#DCC6A0'; g.lineWidth = 14; g.lineCap = 'round';
  for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(sd * 40, -120); g.quadraticCurveTo(sd * 80, -210, sd * 150, -250); g.moveTo(sd * 66, -175); g.lineTo(sd * 120, -170); g.moveTo(sd * 92, -212); g.lineTo(sd * 92, -270); g.moveTo(sd * 52, -150); g.lineTo(sd * 30, -210); g.stroke();
    g.fillStyle = COL.gold; circ(g, sd * 150, -250, 9); g.fill(); circ(g, sd * 92, -270, 8); g.fill(); }
  // ears
  for (const sd of [-1, 1]) { g.fillStyle = body; ell(g, sd * 98, -96, 46, 20, sd * 0.5); g.fill(); g.fillStyle = '#E9A994'; ell(g, sd * 98, -96, 30, 10, sd * 0.5); g.fill(); }
  // head
  g.fillStyle = rg(g, -30, -100, 10, 150, [[0, shade(body, 0.25)], [1, bodyD]]); ell(g, 0, -60, 92, 96); g.fill();
  g.fillStyle = belly; ell(g, 0, 0, 64, 50); g.fill();
  // nose (dark, not glowing)
  g.fillStyle = rg(g, -8, -16, 2, 34, [[0, '#4A3A32'], [1, '#17110E']]); ell(g, 0, -8, 32, 24); g.fill(); g.fillStyle = 'rgba(255,255,255,0.45)'; ell(g, -10, -16, 9, 5, -0.3); g.fill();
  mouth(g, 0, 30, o.o || 0, 0.4, o.smile ?? 0.6, 34, '#5A2A20', false);
  eye(g, -38, -80, 18, 22, 1 - (o.blink || 0), o.happy || 0, o.lookX || 0, 0, '#3A2618', 13, body, -1);
  eye(g, 38, -80, 18, 22, 1 - (o.blink || 0), o.happy || 0, o.lookX || 0, 0, '#3A2618', 13, body, 1);
  g.restore();
}
// sleigh side view. o:{x,y,s,flip}. drawn in two passes: back (sack) and front (body)
function drawSleigh(g, o, pass) {
  g.save(); g.translate(o.x, o.y); g.scale((o.flip ? -1 : 1) * o.s, o.s);
  if (pass === 'back') {
    // sack of presents
    g.fillStyle = lg(g, -170, -190, -40, -40, [[0, '#B88B5A'], [1, '#6E4A25']]); g.beginPath(); curve(g, [[-200, -40], [-210, -150], [-160, -215], [-100, -200], [-70, -130], [-80, -40]], true); g.fill();
    const boxes = [[-150, -210, 46, COL.green2, COL.gold], [-112, -226, 38, COL.red2, COL.snow], [-182, -186, 34, COL.gold, COL.red]];
    for (const [bx, by, s, c, rib] of boxes) { g.fillStyle = c; rr(g, bx - s / 2, by - s / 2, s, s, 5); g.fill(); g.fillStyle = rib; g.fillRect(bx - 4, by - s / 2, 8, s); g.fillRect(bx - s / 2, by - 4, s, 8); }
  } else {
    // runner
    g.strokeStyle = lg(g, -220, 0, 220, 0, [[0, COL.goldD], [0.5, COL.gold2], [1, COL.goldD]]); g.lineWidth = 12; g.lineCap = 'round';
    g.beginPath(); g.moveTo(-230, 30); g.lineTo(190, 30); g.quadraticCurveTo(260, 30, 250, -30); g.quadraticCurveTo(240, -60, 215, -48); g.stroke();
    g.lineWidth = 8; g.beginPath(); g.moveTo(-150, 30); g.lineTo(-150, -10); g.moveTo(110, 30); g.lineTo(110, -10); g.stroke();
    // body
    g.beginPath(); g.moveTo(-240, -10); g.lineTo(-250, -120); g.quadraticCurveTo(-246, -150, -210, -140); g.lineTo(-60, -110); g.quadraticCurveTo(40, -60, 150, -80);
    g.quadraticCurveTo(220, -96, 214, -40); g.quadraticCurveTo(200, -6, 150, -10); g.closePath();
    g.fillStyle = lg(g, 0, -150, 0, 0, [[0, '#E8263F'], [0.6, COL.red], [1, COL.redD]]); g.fill();
    g.strokeStyle = COL.gold; g.lineWidth = 7; g.stroke();
    // gold scroll ornament
    g.lineWidth = 5; g.beginPath(); g.moveTo(-200, -40); g.bezierCurveTo(-150, -90, -80, -20, -30, -60); g.bezierCurveTo(10, -90, 60, -30, 110, -46); g.stroke();
    g.fillStyle = COL.gold; star(g, 150, -44, 16, 7); g.fill();
  }
  g.restore();
}
