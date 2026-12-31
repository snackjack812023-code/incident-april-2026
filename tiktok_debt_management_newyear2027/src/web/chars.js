// ---------- original presenter: Thai man ~30, navy blazer, white shirt, emerald tie ----------
// Body space: origin = waist centre, y up = negative. Head space: origin between the eyes.
const PR = {
  skin: '#E0A67F', skinL: '#F3C7A4', skinD: '#BE825E', skinDD: '#93593D',
  hair: '#15141A', hairL: '#2B3143', hairG: '#55617E',
  suit: '#1B3466', suitL: '#2E5299', suitD: '#0F1F45', suitDD: '#081129',
  shirt: '#F4F6F9', shirtD: '#C3CDDB',
  tie: '#0E8F68', tieL: '#1DBB8A', tieD: '#075640',
  gold: '#E8BB52', goldL: '#FFE6A0', goldD: '#9A721E',
  lip: '#B0645A', lipD: '#7E3D38', mouth: '#34121A', teeth: '#F6F2EA', tongue: '#BD5C66',
  iris: '#36210F', brow: '#17110F'
};

// ---- human hand. origin = wrist, +x = towards fingertips. pose: open|relax|point|fist|thumb|palm ----
function hHand(g, p, dir, r, pose = 'relax', flip = 1, spread = 0) {
  g.save(); g.translate(p[0], p[1]); g.rotate(dir); g.scale(1, flip);
  const fill = rg(g, r * 0.35, -r * 0.35, r * 0.05, r * 1.7, [[0, PR.skinL], [0.5, PR.skin], [1, PR.skinD]]);
  const line = 'rgba(92,46,24,0.30)';
  g.lineJoin = 'round'; g.lineCap = 'round'; g.lineWidth = Math.max(1, r * 0.045); g.strokeStyle = line;
  const finger = (y0, ang, len, w, curl) => {
    g.save(); g.translate(r * 0.9, y0); g.rotate(ang);
    g.fillStyle = fill;
    if (curl >= 0.75) { rr(g, -w * 0.55, -w * 0.52, w * 1.05, w * 1.04, w * 0.5); g.fill(); g.stroke(); }
    else {
      const L = len * (1 - curl * 0.6);
      limb(g, [0, 0], [L, 0], w, w * 0.84); g.fill(); g.stroke();
      g.strokeStyle = 'rgba(92,46,24,0.16)'; g.beginPath(); g.moveTo(L * 0.52, -w * 0.28); g.quadraticCurveTo(L * 0.56, 0, L * 0.52, w * 0.28); g.stroke();
      g.fillStyle = 'rgba(255,236,220,0.35)'; ell(g, L - w * 0.12, -w * 0.06, w * 0.2, w * 0.24); g.fill();
    }
    g.restore();
  };
  const curls = { open: [0, 0, 0, 0], palm: [0, 0, 0, 0], relax: [0.35, 0.42, 0.5, 0.55], point: [0, 1, 1, 1], fist: [1, 1, 1, 1], thumb: [1, 1, 1, 1] }[pose] || [0.3, 0.3, 0.3, 0.3];
  const sp = (pose === 'open' || pose === 'palm' ? 0.09 : 0.04) + spread;
  const F = [[-0.34, -1.5 * sp, 0.92, 0.25], [-0.11, -0.5 * sp, 1.02, 0.255], [0.12, 0.5 * sp, 0.95, 0.245], [0.33, 1.5 * sp, 0.74, 0.22]];
  // thumb behind fingers for fist-like poses is drawn after the palm
  const thumbOut = pose === 'open' || pose === 'palm' || pose === 'relax';
  if (thumbOut) { g.save(); g.translate(r * 0.3, -r * 0.4); g.rotate(pose === 'relax' ? -0.55 : -0.85); g.fillStyle = fill; limb(g, [0, 0], [r * 0.72, 0], r * 0.32, r * 0.25); g.fill(); g.stroke(); g.restore(); }
  // palm
  g.fillStyle = fill; g.beginPath();
  g.moveTo(-r * 0.05, -r * 0.4); g.quadraticCurveTo(r * 0.35, -r * 0.52, r * 0.95, -r * 0.47); g.quadraticCurveTo(r * 1.08, 0, r * 0.95, r * 0.45);
  g.quadraticCurveTo(r * 0.4, r * 0.56, -r * 0.05, r * 0.42); g.quadraticCurveTo(-r * 0.16, 0, -r * 0.05, -r * 0.4); g.closePath(); g.fill(); g.stroke();
  for (let i = 0; i < 4; i++) finger(F[i][0] * r, F[i][1], F[i][2] * r, F[i][3] * r * 1.0, curls[i]);
  if (!thumbOut) {
    g.save(); g.fillStyle = fill;
    if (pose === 'thumb') { g.translate(r * 0.42, -r * 0.42); g.rotate(-1.45); limb(g, [0, 0], [r * 0.8, 0], r * 0.33, r * 0.27); }
    else { g.translate(r * 0.25, -r * 0.42); g.rotate(0.55); limb(g, [0, 0], [r * 0.62, 0], r * 0.31, r * 0.26); }
    g.fill(); g.stroke(); g.restore();
  }
  // knuckle shading
  g.fillStyle = 'rgba(120,60,30,0.10)'; ell(g, r * 0.62, 0, r * 0.3, r * 0.42); g.fill();
  g.restore();
}

// ---- sleeve + cuff + hand. returns elbow / wrist ----
function prArm(g, s, target, side, pose, o = {}) {
  const l1 = o.l1 || 238, l2 = o.l2 || 222;
  let e, h;
  if (o.bend !== undefined) [e, h] = ik(s, target, l1, l2, o.bend);
  else { const A = ik(s, target, l1, l2, 1), B = ik(s, target, l1, l2, -1); const sc = q => q[0][1] + 0.45 * side * q[0][0]; [e, h] = sc(A) >= sc(B) ? A : B; }
  const w0 = 86, w1 = 64, rim = o.rim || PR.tie;
  const du = [e[0] - s[0], e[1] - s[1]], Lu = Math.hypot(...du) || 1, s2 = [s[0] + du[0] / Lu * 38, s[1] + du[1] / Lu * 38];
  // outline pass (union of both segments; starts below the shoulder so it never cuts across the torso)
  g.fillStyle = 'rgba(2,6,18,0.62)';
  limb(g, s2, e, w0 + 6, w0 * 0.88 + 6); g.fill(); limb(g, e, h, w0 * 0.86 + 6, w1 + 6); g.fill();
  // fill pass
  g.fillStyle = lg(g, s[0] - 70 * side, s[1], s[0] + 50 * side, s[1] + 60, [[0, PR.suitL], [0.6, PR.suit], [1, PR.suitD]]);
  limb(g, s, e, w0, w0 * 0.88); g.fill();
  g.fillStyle = lg(g, e[0], e[1], h[0], h[1], [[0, PR.suitL], [1, PR.suit]]);
  limb(g, e, h, w0 * 0.86, w1); g.fill();
  circ(g, e[0], e[1], w0 * 0.43); g.fill();
  // elbow folds
  const dir = Math.atan2(h[1] - e[1], h[0] - e[0]);
  g.save(); g.translate(e[0], e[1]); g.rotate(dir); g.strokeStyle = 'rgba(3,10,30,0.45)'; g.lineWidth = 2.4; g.lineCap = 'round';
  for (const k of [-1, 1]) { g.beginPath(); g.moveTo(-10, k * 14); g.quadraticCurveTo(6, k * 22, 22, k * 16); g.stroke(); }
  g.restore();
  // rim light along the outer edges
  for (const [a, b, wa, wb] of [[s2, e, w0, w0 * 0.88], [e, h, w0 * 0.86, w1]]) {
    const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1; let nx = -dy / L, ny = dx / L; if (nx * side < 0) { nx = -nx; ny = -ny; }
    g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = rgba(side > 0 ? rim : (o.rim2 || PR.gold), side > 0 ? 0.6 : 0.38); g.lineWidth = 3; g.lineCap = 'round';
    g.beginPath(); g.moveTo(a[0] + nx * (wa / 2 - 3), a[1] + ny * (wa / 2 - 3)); g.lineTo(b[0] + nx * (wb / 2 - 3), b[1] + ny * (wb / 2 - 3)); g.stroke(); g.restore();
  }
  // shirt cuff
  g.save(); g.translate(h[0], h[1]); g.rotate(dir);
  g.fillStyle = lg(g, 0, -w1 / 2, 0, w1 / 2, [[0, '#FFFFFF'], [1, PR.shirtD]]); rr(g, -6, -w1 * 0.44, 20, w1 * 0.88, 6); g.fill();
  if (o.link !== false) { g.fillStyle = PR.gold; circ(g, 7, w1 * 0.18 * side, 3.2); g.fill(); }
  g.restore();
  const hp = [h[0] + Math.cos(dir) * 14, h[1] + Math.sin(dir) * 14];
  hHand(g, hp, dir + (o.hrot || 0), o.hr || 60, pose, o.flip ?? -side, o.spread || 0);
  return { e, h: hp, dir };
}

// ---- head (head space) ----
const FACE = [[-96, -72], [-101, -22], [-99, 28], [-90, 72], [-70, 108], [-40, 132], [0, 141], [40, 132], [70, 108], [90, 72], [99, 28], [101, -22], [96, -72], [80, -118], [45, -141], [0, -147], [-45, -141], [-80, -118]];
function prEye(g, x, y, side, open, smile, lookX, lookY) {
  // side: -1 viewer-left eye, +1 viewer-right eye; inner corner faces the centre
  const rw = 23, up = 12.5 * open, lo = 8.5 * open * (1 - smile * 0.45);
  const ix = x - 22 * side, ox = x + 23 * side;           // inner / outer corners
  const iy = y + 2, oy = y - 1.5;
  g.save();
  if (open > 0.12) {
    g.beginPath(); g.moveTo(ix, iy); g.bezierCurveTo(ix + 9 * side, y - up * 1.1, ox - 12 * side, y - up * 1.15, ox, oy);
    g.bezierCurveTo(ox - 10 * side, y + lo * 1.1, ix + 9 * side, y + lo * 1.1, ix, iy); g.closePath();
    g.fillStyle = '#F2ECE5'; g.fill(); g.save(); g.clip();
    const cx = x + lookX * 6, cy = y + lookY * 3 - 1;
    g.fillStyle = rg(g, cx, cy, 2, 10, [[0, '#5A3A22'], [0.7, PR.iris], [1, '#1E120A']]); circ(g, cx, cy, 10.6); g.fill();
    g.fillStyle = '#0B0705'; circ(g, cx, cy, 5); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.95)'; circ(g, cx - 3.2, cy - 3.4, 2.5); g.fill(); circ(g, cx + 3.4, cy + 2.6, 1.1); g.fill();
    g.fillStyle = 'rgba(60,30,20,0.25)'; g.fillRect(x - 30, y - 16, 60, 7 * open);   // lid shadow on the eyeball
    g.restore();
    // upper lid line + lash weight at the outer corner
    g.strokeStyle = '#1A0F0B'; g.lineCap = 'round'; g.lineWidth = 3.2;
    g.beginPath(); g.moveTo(ix, iy); g.bezierCurveTo(ix + 9 * side, y - up * 1.1, ox - 12 * side, y - up * 1.15, ox, oy); g.stroke();
    g.lineWidth = 2.2; g.beginPath(); g.moveTo(ox - 6 * side, oy - 2.5); g.lineTo(ox + 4 * side, oy - 4.5); g.stroke();
    // crease
    g.strokeStyle = 'rgba(120,64,40,0.40)'; g.lineWidth = 1.8; g.beginPath(); g.moveTo(ix + 4 * side, y - up - 5); g.quadraticCurveTo(x, y - up * 1.25 - 8, ox - 2 * side, oy - 7); g.stroke();
    // lower lid
    g.strokeStyle = 'rgba(120,64,40,0.35)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(ix + 3 * side, iy + 1); g.quadraticCurveTo(x, y + lo * 1.25 + 1, ox - 3 * side, oy + 1); g.stroke();
  } else {
    g.strokeStyle = '#1A0F0B'; g.lineWidth = 3; g.lineCap = 'round';
    g.beginPath(); g.moveTo(ix, iy); g.quadraticCurveTo(x, y + 4 - smile * 6, ox, oy); g.stroke();
  }
  g.restore();
}
function prBrow(g, x, y, side, raise, tilt, clean) {
  const ry = y - raise * 8, inner = tilt * 6;            // tilt>0 = worried (inner end up)
  g.save(); g.fillStyle = PR.brow; g.beginPath();
  const P_ = (px, py) => [x + px * side, ry + py];
  const pts = [P_(-24, 3 - inner), P_(-26, -7 - inner), P_(0, -15 - inner * 0.5), P_(26, -15), P_(42, -6), P_(26, -8), P_(0, -5 - inner * 0.5)];
  g.moveTo(...pts[0]); curve(g, pts, true, 0.35); g.fill();
  g.globalAlpha = 0.35; g.strokeStyle = PR.brow; g.lineWidth = 1.4;
  if (!clean) for (let k = 0; k < 6; k++) { const u = k / 5; const a = P_(-20 + u * 52, -4 - inner * (1 - u)); g.beginPath(); g.moveTo(a[0], a[1] + 3); g.lineTo(a[0] + 6 * side, a[1] - 5); g.stroke(); }
  g.restore();
}
function prMouth(g, x, y, o, w, smile) {
  const mw = 50 + w * 16 - o * 6, op = o * 30, lift = smile * 7;
  g.save(); g.translate(x, y);
  const L = [-mw / 2, -lift], R = [mw / 2, -lift];
  if (op > 1.2) {
    g.beginPath(); g.moveTo(L[0], L[1]); g.bezierCurveTo(-mw * 0.25, -op * 0.25 - 2, mw * 0.25, -op * 0.25 - 2, R[0], R[1]);
    g.bezierCurveTo(mw * 0.3, op * 1.05, -mw * 0.3, op * 1.05, L[0], L[1]); g.closePath();
    g.fillStyle = PR.mouth; g.fill(); g.save(); g.clip();
    g.fillStyle = PR.teeth; rr(g, -mw * 0.36, -op * 0.25 - 4, mw * 0.72, Math.min(op * 0.42 + 2, 11), 3); g.fill();
    if (op > 12) { g.fillStyle = 'rgba(246,242,234,0.7)'; rr(g, -mw * 0.26, op * 0.78 - 5, mw * 0.52, 6, 3); g.fill(); }
    g.fillStyle = PR.tongue; ell(g, 0, op * 0.85, mw * 0.28, op * 0.32); g.fill();
    g.restore();
  }
  // upper lip
  g.fillStyle = PR.lip; g.beginPath(); g.moveTo(L[0] - 1, L[1]);
  g.bezierCurveTo(-mw * 0.28, -op * 0.25 - 9, -mw * 0.08, -op * 0.25 - 10, 0, -op * 0.25 - 7);
  g.bezierCurveTo(mw * 0.08, -op * 0.25 - 10, mw * 0.28, -op * 0.25 - 9, R[0] + 1, R[1]);
  g.bezierCurveTo(mw * 0.25, -op * 0.25 - 1, -mw * 0.25, -op * 0.25 - 1, L[0] - 1, L[1]); g.fill();
  // lower lip
  g.fillStyle = lg(g, 0, op * 0.9, 0, op * 0.9 + 13, [[0, PR.lip], [1, PR.lipD]]); g.beginPath(); g.moveTo(L[0] + 2, L[1] + 1);
  g.bezierCurveTo(-mw * 0.28, op * 1.02 + 1, mw * 0.28, op * 1.02 + 1, R[0] - 2, R[1] + 1);
  g.bezierCurveTo(mw * 0.3, op * 1.05 + 12, -mw * 0.3, op * 1.05 + 12, L[0] + 2, L[1] + 1); g.fill();
  g.fillStyle = 'rgba(255,220,205,0.35)'; ell(g, -mw * 0.06, op * 1.05 + 5, mw * 0.16, 2.6); g.fill();
  // seam line when closed
  if (op <= 1.2) { g.strokeStyle = 'rgba(70,20,20,0.75)'; g.lineWidth = 2.4; g.lineCap = 'round'; g.beginPath(); g.moveTo(L[0], L[1]); g.quadraticCurveTo(0, 2 + smile * 3, R[0], R[1]); g.stroke(); }
  // smile folds
  if (smile > 0.35) { g.strokeStyle = `rgba(140,76,50,${(smile - 0.35) * 0.6})`; g.lineWidth = 2; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * (mw / 2 + 4), -lift - 6); g.quadraticCurveTo(s * (mw / 2 + 10), -lift + 2, s * (mw / 2 + 5), -lift + 9); g.stroke(); } }
  // shadow under the lower lip
  g.fillStyle = 'rgba(120,60,40,0.18)'; ell(g, 0, op * 1.05 + 20, mw * 0.32, 5); g.fill();
  g.restore();
}
function prHead(g, f, rim = PR.tie, rim2 = PR.gold) {
  const tx = (f.turn || 0) * 15, sm = f.smile || 0;
  // ears
  for (const s of [-1, 1]) {
    const ex = s * 98 + tx * 0.25 * (s === Math.sign(f.turn || 0) ? -1.2 : 0.6);
    g.fillStyle = lg(g, ex - 16 * s, 0, ex + 14 * s, 0, [[0, PR.skinD], [1, PR.skin]]); ell(g, ex, 22, 15, 29, s * 0.12); g.fill();
    g.fillStyle = 'rgba(140,70,45,0.45)'; ell(g, ex + 2 * s, 24, 7, 17, s * 0.12); g.fill();
  }
  // neck shadow behind the jaw is drawn by the body; face
  const pts = FACE.map(([x, y]) => [x + tx * 0.35 * (1 - Math.abs(x) / 110), y]);
  g.beginPath(); curve(g, pts, true, 0.5);
  g.fillStyle = rg(g, -30 + tx, -36, 10, 235, [[0, PR.skinL], [0.5, PR.skin], [0.9, PR.skinD], [1, PR.skinDD]]); g.fill();
  g.save(); g.clip();
  // form shading: shadow side, under-cheekbone, jaw, forehead + chin highlights, eye sockets
  g.fillStyle = lg(g, 25, 0, 108, 0, [[0, 'rgba(120,60,34,0)'], [1, 'rgba(120,60,34,0.22)']]); g.fillRect(20, -160, 100, 320);
  for (const sx of [-1, 1]) { g.fillStyle = rg(g, sx * 72 + tx * 0.4, 78, 2, 40, [[0, 'rgba(150,80,50,0.16)'], [1, 'rgba(150,80,50,0)']]); g.fillRect(sx * 72 - 45 + tx * 0.4, 30, 90, 100); }
  g.fillStyle = lg(g, 0, 96, 0, 152, [[0, 'rgba(140,72,44,0)'], [1, 'rgba(140,72,44,0.30)']]); g.fillRect(-120, 96, 240, 60);
  g.fillStyle = rg(g, -18 + tx * 0.6, -84, 4, 70, [[0, 'rgba(255,232,212,0.30)'], [1, 'rgba(255,232,212,0)']]); g.fillRect(-100, -150, 170, 140);
  g.fillStyle = rg(g, tx, 126, 2, 26, [[0, 'rgba(255,228,206,0.22)'], [1, 'rgba(255,228,206,0)']]); g.fillRect(-40 + tx, 100, 80, 50);
  for (const sx of [-1, 1]) { g.fillStyle = rg(g, sx * 41 + tx, -8, 4, 34, [[0, 'rgba(130,64,38,0.16)'], [1, 'rgba(130,64,38,0)']]); g.fillRect(sx * 41 - 40 + tx, -48, 80, 70); }
  // cheeks (warm) + smile cheek lift
  for (const sx of [-1, 1]) { g.fillStyle = rg(g, sx * 56 + tx, 58 - sm * 5, 2, 26, [[0, `rgba(214,112,92,${0.13 + sm * 0.1})`], [1, 'rgba(214,112,92,0)']]); g.fillRect(sx * 56 - 30 + tx, 28 - sm * 5, 60, 60); }
  g.restore();
  // thin rim lights on the face contour (scene colours)
  g.save(); g.beginPath(); curve(g, pts, true, 0.5); g.globalCompositeOperation = 'lighter'; g.lineWidth = 3;
  g.save(); g.beginPath(); g.rect(55, -200, 120, 400); g.clip(); g.beginPath(); curve(g, pts, true, 0.5); g.strokeStyle = rgba(rim, 0.42); g.stroke(); g.restore();
  g.save(); g.beginPath(); g.rect(-175, -200, 120, 400); g.clip(); g.beginPath(); curve(g, pts, true, 0.5); g.strokeStyle = rgba(rim2, 0.3); g.stroke(); g.restore();
  g.restore();
  // brows
  prBrow(g, -42 + tx, -30, -1, f.brow || 0, f.browTilt || 0, f.clean);
  prBrow(g, 42 + tx, -30, 1, (f.brow || 0) + (f.browR || 0), f.browTilt || 0, f.clean);
  // eyes
  const open = clamp((f.eye ?? 1) * (1 - (f.blink || 0)));
  prEye(g, -41 + tx, 2, -1, open, sm, f.lookX || 0, f.lookY || 0);
  prEye(g, 41 + tx, 2, 1, open, sm, f.lookX || 0, f.lookY || 0);
  // nose
  const nx = tx * 1.15;
  g.strokeStyle = 'rgba(150,82,52,0.35)'; g.lineWidth = 2.4; g.lineCap = 'round';
  g.beginPath(); g.moveTo(nx - 9, -8); g.quadraticCurveTo(nx - 12, 22, nx - 13, 40); g.stroke();
  g.fillStyle = rg(g, nx + 1, 36, 1, 12, [[0, 'rgba(255,228,206,0.38)'], [1, 'rgba(255,228,206,0)']]); g.fillRect(nx - 14, 22, 30, 30);
  g.strokeStyle = 'rgba(130,66,40,0.55)'; g.lineWidth = 2.2;
  g.beginPath(); g.moveTo(nx - 19, 50); g.quadraticCurveTo(nx - 22, 59, nx - 11, 60); g.stroke();
  g.beginPath(); g.moveTo(nx + 19, 50); g.quadraticCurveTo(nx + 22, 59, nx + 11, 60); g.stroke();
  g.fillStyle = 'rgba(70,28,20,0.65)'; ell(g, nx - 8, 58, 4.4, 2.6, 0.2); g.fill(); ell(g, nx + 8, 58, 4.4, 2.6, -0.2); g.fill();
  g.fillStyle = 'rgba(140,70,45,0.20)'; ell(g, nx, 66, 15, 4); g.fill();
  // mouth
  prMouth(g, tx * 1.05, 90, f.o || 0, f.w ?? 0.45, sm);
  // hair
  const HX = (x, y) => [x + tx * 0.2 * (y < -100 ? 1 : 0.5), y];
  const hair = [[-102, 10], [-109, -42], [-114, -96], [-106, -144], [-80, -180], [-34, -202], [18, -207], [66, -196], [98, -170], [113, -124], [112, -66], [104, 10], [96, -8], [95, -54], [86, -84], [62, -98], [28, -102], [-6, -104], [-40, -100], [-70, -90], [-89, -70], [-96, -38], [-97, -4]].map(p => HX(...p));
  g.beginPath(); g.moveTo(...hair[0]); for (let i = 1; i < hair.length; i++) g.lineTo(...hair[i]); g.closePath();
  g.save(); g.beginPath(); curve(g, hair, true, 0.42);
  g.fillStyle = lg(g, -40, -210, 40, -60, [[0, PR.hairL], [0.5, PR.hair], [1, '#0B0A0E']]); g.fill(); g.clip();
  // volume / gloss / strands
  g.globalCompositeOperation = 'lighter';
  g.fillStyle = rg(g, -30, -175, 4, 90, [[0, rgba(PR.hairG, 0.45)], [1, rgba(PR.hairG, 0)]]); g.fillRect(-140, -260, 280, 200);
  g.globalCompositeOperation = 'source-over';
  g.strokeStyle = 'rgba(120,135,170,0.20)'; g.lineWidth = 2;
  for (let k = 0; k < 9; k++) { const x0 = -84 + k * 20; g.beginPath(); g.moveTo(x0 + 34, -186 + Math.abs(k - 4) * 4); if (f.clean && k > 4) g.quadraticCurveTo(x0 + 14, -166, x0 + 6, -140 + (k - 5) * 6); else g.quadraticCurveTo(x0 + 6, -160, x0 - 10, -118 + Math.abs(k - 4) * 2); g.stroke(); }
  g.strokeStyle = 'rgba(0,0,0,0.45)'; g.lineWidth = 2.2; g.beginPath(); g.moveTo(f.clean ? 58 : 52, f.clean ? -138 : -108); g.quadraticCurveTo(60, f.clean ? -164 : -152, 46, -194); g.stroke();   // side part
  // rim on hair
  g.globalCompositeOperation = 'lighter'; g.fillStyle = lg(g, 96, 0, 118, 0, [[0, rgba(rim, 0)], [1, rgba(rim, 0.4)]]); g.fillRect(90, -230, 40, 250); g.globalCompositeOperation = 'source-over';
  g.restore();
  // swept fringe lock
  g.fillStyle = lg(g, -60, -150, 20, -100, [[0, PR.hairL], [1, PR.hair]]);
  g.beginPath(); g.moveTo(-92, -72); g.quadraticCurveTo(-70, -150, 18, -156); g.quadraticCurveTo(58, -152, 74, -116); g.quadraticCurveTo(24, -126, -18, -106); g.quadraticCurveTo(-60, -94, -92, -72); g.fill();
  g.strokeStyle = 'rgba(140,155,190,0.22)'; g.lineWidth = 2; g.beginPath(); g.moveTo(-70, -100); g.quadraticCurveTo(-30, -140, 40, -136); g.stroke();
}

// ---- full presenter ----
// o: {x,y,s, lean, breath, shrug, head:{x,y,tilt}, face:{...}, L:{t:[x,y],pose,...}, R:{...}, rim, rim2}
function drawPresenter(g, o) {
  g.save(); g.translate(o.x, o.y); g.scale(o.s, o.s); g.rotate(o.lean || 0);
  const br = (o.breath || 0) * 4, sh = (o.shrug || 0) * 22;
  const rim = o.rim || PR.tie, rim2 = o.rim2 || PR.gold;
  // ---- torso (blazer) ----
  const body = [[-196, 80], [-204, -120], [-222, -320], [-236, -440], [-262, -476 - sh * 0.6], [-244, -522 - br - sh], [-168, -548 - br - sh], [-84, -574 - br - sh * 0.5], [0, -580 - br], [84, -574 - br - sh * 0.5], [168, -548 - br - sh], [244, -522 - br - sh], [262, -476 - sh * 0.6], [236, -440], [222, -320], [204, -120], [196, 80]];
  g.beginPath(); curve(g, body, false, 0.45); g.closePath();
  g.fillStyle = lg(g, -260, 0, 260, 0, [[0, PR.suitDD], [0.18, PR.suitD], [0.42, PR.suit], [0.6, PR.suitL], [0.82, PR.suit], [1, PR.suitDD]]); g.fill();
  g.save(); g.clip();
  g.fillStyle = lg(g, 0, -600, 0, 80, [[0, 'rgba(255,255,255,0.05)'], [0.5, 'rgba(0,0,0,0)'], [1, 'rgba(0,0,0,0.35)']]); g.fillRect(-300, -620, 600, 720);
  g.globalCompositeOperation = 'lighter';
  g.fillStyle = lg(g, 205, 0, 262, 0, [[0, rgba(rim, 0)], [1, rgba(rim, 0.30)]]); g.fillRect(200, -560, 80, 660);
  g.globalCompositeOperation = 'source-over';
  g.restore();
  g.beginPath(); curve(g, body, false, 0.45); g.strokeStyle = 'rgba(2,6,18,0.6)'; g.lineWidth = 3; g.stroke();
  g.save(); g.globalCompositeOperation = 'lighter'; g.lineWidth = 3;
  g.save(); g.beginPath(); g.rect(150, -700, 200, 800); g.clip(); g.beginPath(); curve(g, body, false, 0.45); g.strokeStyle = rgba(rim, 0.7); g.stroke(); g.restore();
  g.save(); g.beginPath(); g.rect(-350, -700, 200, 800); g.clip(); g.beginPath(); curve(g, body, false, 0.45); g.strokeStyle = rgba(rim2, 0.45); g.stroke(); g.restore();
  g.restore();
  // ---- neck ----
  const hx = (o.head && o.head.x) || 0, hy = (o.head && o.head.y) || 0;
  g.fillStyle = lg(g, 0, -660, 0, -560, [[0, PR.skinDD], [0.35, PR.skinD], [1, PR.skin]]);
  g.beginPath(); g.moveTo(-46 + hx * 0.5, -650 + hy); g.lineTo(46 + hx * 0.5, -650 + hy); g.lineTo(50, -566 - br); g.lineTo(-50, -566 - br); g.closePath(); g.fill();
  // ---- shirt V + collar + tie ----
  const V = [[-56, -586 - br], [56, -586 - br], [7, -168], [-7, -168]];
  g.fillStyle = lg(g, -50, 0, 50, 0, [[0, PR.shirtD], [0.5, PR.shirt], [1, PR.shirtD]]); g.beginPath(); V.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fill();
  g.save(); g.beginPath(); V.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.clip();
  // tie blade + knot
  g.fillStyle = lg(g, -30, 0, 30, 0, [[0, PR.tieD], [0.45, PR.tie], [0.6, PR.tieL], [1, PR.tieD]]);
  g.beginPath(); g.moveTo(-14, -534 - br); g.lineTo(14, -534 - br); g.lineTo(27, -300); g.lineTo(22, -150); g.lineTo(-22, -150); g.lineTo(-27, -300); g.closePath(); g.fill();
  if (o.clean) g.clip();   // the still cover keeps the stripes inside the tie
  g.strokeStyle = 'rgba(6,60,44,0.55)'; g.lineWidth = 5; for (let k = 0; k < 9; k++) { const y0 = -520 + k * 44; g.beginPath(); g.moveTo(-30, y0); g.lineTo(30, y0 - 26); g.stroke(); }
  g.fillStyle = lg(g, -20, 0, 20, 0, [[0, PR.goldD], [0.5, PR.goldL], [1, PR.goldD]]); rr(g, -26, -402, 52, 7, 3); g.fill();   // tie bar
  g.restore();
  g.fillStyle = lg(g, -20, -570, 20, -536, [[0, PR.tieL], [1, PR.tieD]]);
  g.beginPath(); g.moveTo(-21, -572 - br); g.lineTo(21, -572 - br); g.lineTo(14, -534 - br); g.lineTo(-14, -534 - br); g.closePath(); g.fill();
  // collar wings
  for (const s of [-1, 1]) {
    g.fillStyle = lg(g, 0, -600, s * 40, -510, [[0, '#FFFFFF'], [1, PR.shirtD]]);
    g.beginPath(); g.moveTo(s * 50, -600 - br); g.lineTo(s * 8, -566 - br); g.lineTo(s * 36, -512 - br); g.lineTo(s * 64, -556 - br); g.closePath(); g.fill();
    g.strokeStyle = 'rgba(120,135,160,0.45)'; g.lineWidth = 1.6; g.stroke();
  }
  // ---- lapels ----
  for (const s of [-1, 1]) {
    const lp = [[s * 58, -594 - br], [s * 104, -572 - br - sh * 0.5], [s * 96, -528 - br], [s * 120, -500], [s * 140, -470], [s * 8, -160], [s * 6, -168]].map(([x, y]) => [x, y]);
    g.beginPath(); g.moveTo(s * 56, -588 - br); g.lineTo(s * 100, -574 - br - sh * 0.5); g.lineTo(s * 94, -526 - br); g.lineTo(s * 116, -508); g.lineTo(s * 136, -470); g.lineTo(s * 9, -160); g.lineTo(s * 7, -168); g.closePath();
    g.fillStyle = lg(g, s * 10, -560, s * 130, -300, [[0, PR.suitL], [0.5, PR.suit], [1, PR.suitD]]); g.fill();
    g.strokeStyle = 'rgba(150,180,240,0.22)'; g.lineWidth = 2.2; g.beginPath(); g.moveTo(s * 136, -470); g.lineTo(s * 9, -160); g.stroke();
    g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 2; g.beginPath(); g.moveTo(s * 94, -526 - br); g.lineTo(s * 116, -508); g.stroke();
  }
  // pocket + pocket square + pin + button
  if (!o.clean) {   // on the still cover the product label sits here
  g.strokeStyle = 'rgba(0,0,0,0.4)'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(112, -318); g.lineTo(188, -326); g.stroke();
  g.fillStyle = lg(g, 120, -350, 180, -320, [[0, '#FFFFFF'], [1, '#DDE3EC']]); g.beginPath(); g.moveTo(124, -320); g.lineTo(136, -346); g.lineTo(150, -326); g.lineTo(164, -350); g.lineTo(180, -326); g.closePath(); g.fill();
  g.fillStyle = PR.gold; g.beginPath(); g.moveTo(150, -326); g.lineTo(164, -350); g.lineTo(170, -334); g.closePath(); g.fill();
  }
  g.fillStyle = rg(g, -118, -434, 1, 9, [[0, PR.goldL], [1, PR.goldD]]); circ(g, -116, -432, 7); g.fill();
  g.fillStyle = rg(g, -2, -146, 1, 11, [[0, '#2A3F70'], [1, '#08102A']]); circ(g, 0, -142, 9); g.fill();
  g.strokeStyle = 'rgba(0,0,0,0.35)'; g.lineWidth = 2; g.beginPath(); g.moveTo(-6, -130); g.quadraticCurveTo(-40, -40, -110, 80); g.moveTo(6, -130); g.quadraticCurveTo(40, -40, 110, 80); g.stroke();
  // ---- head ----
  g.save(); g.translate(hx, -748 + hy - br * 0.8); g.rotate((o.head && o.head.tilt) || 0);
  // jaw shadow on neck
  g.fillStyle = rg(g, 0, 140, 4, 60, [[0, 'rgba(70,30,18,0.45)'], [1, 'rgba(70,30,18,0)']]); g.fillRect(-70, 104, 140, o.clean ? 100 : 80);
  prHead(g, o.face || {}, rim, rim2);
  g.restore();
  // ---- arms ----
  const SL = [-222, -484 - br - sh], SR = [222, -484 - br - sh];
  const L = o.L || { t: [-200, -10], pose: 'relax' }, R = o.R || { t: [200, -10], pose: 'relax' };
  const drawL = () => prArm(g, SL, L.t, -1, L.pose, Object.assign({ rim, rim2 }, L));
  const drawR = () => prArm(g, SR, R.t, 1, R.pose, Object.assign({ rim, rim2 }, R));
  if (o.rFirst) { drawR(); drawL(); } else { drawL(); drawR(); }
  g.restore();
}
