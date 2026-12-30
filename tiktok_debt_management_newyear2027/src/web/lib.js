// ---------- core helpers (pure functions of time; no state between frames) ----------
const W = 1080, H = 1920;
const CANVAS = document.getElementById('c'); window.CANVAS = CANVAS;
const X = CANVAS.getContext('2d');
const PI = Math.PI, TAU = Math.PI * 2;

const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const lerp = (a, b, u) => a + (b - a) * u;
const inv = (a, b, v) => clamp((v - a) / (b - a));
const seg = (t, a, b) => clamp((t - a) / (b - a));
const sstep = u => u * u * (3 - 2 * u);
const inQ = u => u * u, outQ = u => 1 - (1 - u) * (1 - u), ioQ = u => u < .5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u);
const outC = u => 1 - Math.pow(1 - u, 3), inC = u => u * u * u, ioC = u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const outE = u => u >= 1 ? 1 : 1 - Math.pow(2, -10 * u);
const ioS = u => 0.5 - 0.5 * Math.cos(PI * u);
const outBack = (u, s = 1.70158) => 1 + (s + 1) * Math.pow(u - 1, 3) + s * Math.pow(u - 1, 2);
const outElastic = u => u <= 0 ? 0 : u >= 1 ? 1 : Math.pow(2, -10 * u) * Math.sin((u * 10 - 0.75) * (TAU / 3)) + 1;
// window: 0 before a, ramps to 1 over fi, stays, ramps down to 0 over fo ending at b
const win = (t, a, b, fi = 0.2, fo = 0.2) => Math.min(seg(t, a, a + fi), 1 - seg(t, b - fo, b));
const hash = n => { let x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const hash2 = (a, b) => hash(a * 57.31 + b * 13.77);
const vnoise = x => { const i = Math.floor(x), f = x - i; return lerp(hash(i), hash(i + 1), sstep(f)); };
const fbm = x => vnoise(x) * 0.6 + vnoise(x * 2.1 + 7) * 0.3 + vnoise(x * 4.3 + 3) * 0.1;
const wob = (t, sp = 1, seed = 0) => (fbm(t * sp + seed * 17.3) - 0.5) * 2;   // smooth -1..1
const lerpPt = (p, q, u) => [lerp(p[0], q[0], u), lerp(p[1], q[1], u)];
// keyframed value: keys = [[t,v],...] ; ease per segment
function keys(t, ks, ease = ioS) {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) {
    const [t0, v0] = ks[i - 1], [t1, v1] = ks[i]; const e = ks[i][2] || ease; const u = e((t - t0) / (t1 - t0));
    return Array.isArray(v0) ? v0.map((a, k) => lerp(a, v1[k], u)) : lerp(v0, v1, u);
  }
  return ks[ks.length - 1][1];
}

// ---------- color ----------
function hex2rgb(h) { h = h.replace('#', ''); if (h.length === 3) h = h.split('').map(c => c + c).join(''); const n = parseInt(h, 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
function rgba(h, a = 1) { const [r, g, b] = hex2rgb(h); return `rgba(${r},${g},${b},${a})`; }
function mixc(h1, h2, u, a = 1) { const p = hex2rgb(h1), q = hex2rgb(h2); return `rgba(${p.map((v, i) => Math.round(lerp(v, q[i], u))).join(',')},${a})`; }
function shade(h, k) { return k >= 0 ? mixc(h, '#ffffff', k) : mixc(h, '#000000', -k); }
const COL = {
  bg: '#050C1A', navy: '#0A1630', navy2: '#12244A', em: '#12B886', em2: '#34D399', emD: '#0A6B50', gold: '#F2C14E', gold2: '#FFE08A', goldD: '#B07D1B',
  white: '#F4F7FB', ink2: '#A9B8CE', red: '#F26D6D', amber: '#F5A524', blue: '#5AA9F5',
  red0: '#C8102E', red2: '#E5383B', redD: '#7A0B1C', green: '#0F6B4C', green2: '#1FA06F', greenD: '#073D2C',
  gold: '#F2C14E', gold2: '#FFE08A', goldD: '#B07D1B', snow: '#F5F7FA', navy: '#0B1530', navy2: '#14244D',
  amber: '#FFB65C', skin: '#F2C3A0', skinD: '#D9987A', ink: '#1B1B24'
};

// ---------- canvas utils ----------
function mk(w, h, fn) { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); fn && fn(g, w, h); return c; }
function rr(g, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
function ell(g, x, y, rx, ry, rot = 0) { g.beginPath(); g.ellipse(x, y, Math.abs(rx), Math.abs(ry), rot, 0, TAU); }
function circ(g, x, y, r) { g.beginPath(); g.arc(x, y, Math.abs(r), 0, TAU); }
function lg(g, x0, y0, x1, y1, stops) { const gr = g.createLinearGradient(x0, y0, x1, y1); stops.forEach(([o, c]) => gr.addColorStop(o, c)); return gr; }
function rg(g, x, y, r0, r1, stops, x1, y1) { const gr = g.createRadialGradient(x, y, r0, x1 ?? x, y1 ?? y, r1); stops.forEach(([o, c]) => gr.addColorStop(o, c)); return gr; }
// smooth closed/open curve through points (Catmull-Rom -> bezier)
function curve(g, pts, closed = true, tension = 0.5) {
  const n = pts.length; if (n < 2) return;
  const P = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  g.moveTo(pts[0][0], pts[0][1]);
  const m = closed ? n : n - 1;
  for (let i = 0; i < m; i++) {
    const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
    const k = tension / 3;
    g.bezierCurveTo(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k, p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k, p2[0], p2[1]);
  }
  if (closed) g.closePath();
}
function blob(g, x, y, r, n, seed, amp = 0.15, t = 0) {
  const pts = []; for (let i = 0; i < n; i++) { const a = i / n * TAU; const k = 1 + amp * (hash2(seed, i) - 0.5) * 2 + amp * 0.3 * Math.sin(t * 2 + i); pts.push([x + Math.cos(a) * r * k, y + Math.sin(a) * r * k]); }
  g.beginPath(); curve(g, pts, true);
}
function glow(g, x, y, r, col, a = 1) { g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = rg(g, x, y, 0, r, [[0, rgba(col, a)], [0.35, rgba(col, a * 0.35)], [1, rgba(col, 0)]]); g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore(); }
function softShadow(g, x, y, rx, ry, a = 0.35) { g.save(); g.fillStyle = rg(g, 0, 0, 0, 1, [[0, `rgba(0,0,0,${a})`], [1, 'rgba(0,0,0,0)']]); g.translate(x, y); g.scale(rx, ry); g.beginPath(); g.arc(0, 0, 1, 0, TAU); g.fill(); g.restore(); }
function star(g, x, y, r1, r2, n = 5, rot = -PI / 2) { g.beginPath(); for (let i = 0; i < n * 2; i++) { const r = i % 2 ? r2 : r1, a = rot + i * PI / n; g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } g.closePath(); }
function sparkle(g, x, y, r, col = '#FFF6D0', a = 1, rot = 0) {
  if (a <= 0.01 || r <= 0.3) return;
  g.save(); g.translate(x, y); g.rotate(rot); g.globalAlpha *= a; g.globalCompositeOperation = 'lighter';
  g.fillStyle = col; g.beginPath(); g.moveTo(0, -r); g.quadraticCurveTo(0, 0, r, 0); g.quadraticCurveTo(0, 0, 0, r); g.quadraticCurveTo(0, 0, -r, 0); g.quadraticCurveTo(0, 0, 0, -r); g.fill();
  g.fillStyle = rg(g, 0, 0, 0, r * 0.9, [[0, rgba(col, 0.8)], [1, rgba(col, 0)]]); g.fillRect(-r, -r, 2 * r, 2 * r);
  g.restore();
}
// 2-bone IK: shoulder s, target p, lengths l1 l2, bend sign -> elbow point
function ik(s, p, l1, l2, bend = 1) {
  let dx = p[0] - s[0], dy = p[1] - s[1]; let d = Math.hypot(dx, dy); const dm = Math.max(1e-3, Math.min(d, l1 + l2 - 0.01));
  const a = Math.atan2(dy, dx); const c = clamp((l1 * l1 + dm * dm - l2 * l2) / (2 * l1 * dm), -1, 1); const b = Math.acos(c) * bend;
  const e = [s[0] + Math.cos(a - b) * l1, s[1] + Math.sin(a - b) * l1];
  const h = d > l1 + l2 ? [s[0] + Math.cos(a) * (l1 + l2), s[1] + Math.sin(a) * (l1 + l2)] : p;
  return [e, h];
}
// tapered limb between two points with widths w0 -> w1
function limb(g, a, b, w0, w1) {
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
  g.beginPath();
  g.moveTo(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2); g.lineTo(b[0] + nx * w1 / 2, b[1] + ny * w1 / 2);
  g.arc(b[0], b[1], w1 / 2, Math.atan2(ny, nx), Math.atan2(ny, nx) - PI, true);
  g.lineTo(a[0] - nx * w0 / 2, a[1] - ny * w0 / 2);
  g.arc(a[0], a[1], w0 / 2, Math.atan2(-ny, -nx), Math.atan2(-ny, -nx) - PI, true);
  g.closePath();
}

// ---------- text ----------
function font(sz, w = 800, fam = 'Kanit') { return `${w} ${sz}px ${fam}`; }
function tw(g, s, f) { g.font = f; return g.measureText(s).width; }
// draw text with stroke/shadow/gradient options; align center by default
function txt(g, s, x, y, o = {}) {
  const sz = o.size || 60; g.save();
  g.font = font(sz, o.weight || 800, o.fam || 'Kanit'); g.textAlign = o.align || 'center'; g.textBaseline = o.base || 'alphabetic';
  if (o.ls) g.letterSpacing = o.ls + 'px';
  if (o.maxw) { const m = g.measureText(s).width; if (m > o.maxw) { const k = o.maxw / m; g.translate(x, y); g.scale(k, k); x = 0; y = 0; } }
  if (o.alpha !== undefined) g.globalAlpha *= o.alpha;
  if (o.shadow) { g.shadowColor = o.shadow; g.shadowBlur = o.shadowBlur ?? 18; g.shadowOffsetY = o.shadowY ?? 6; }
  if (o.stroke) { g.lineJoin = 'round'; g.miterLimit = 2; g.strokeStyle = o.stroke; g.lineWidth = o.sw || sz * 0.16; g.strokeText(s, x, y); g.shadowColor = 'transparent'; }
  if (o.grad) { const m = g.measureText(s); const a = m.actualBoundingBoxAscent, d = m.actualBoundingBoxDescent; g.fillStyle = lg(g, 0, y - a, 0, y + d, o.grad); }
  else g.fillStyle = o.fill || '#fff';
  g.fillText(s, x, y);
  g.restore();
}

// ---------- deterministic particles ----------
// snow layer: count, depth scale, wind, t; draws in current transform over [0,W]x[0,H]
function snow(g, t, n, seed, sz, speed, alpha, blur = false, wind = 30) {
  g.save(); g.fillStyle = '#fff';
  for (let i = 0; i < n; i++) {
    const r = sz * (0.6 + hash2(seed, i) * 0.8); const sp = speed * (0.7 + hash2(i, seed) * 0.6);
    let y = (hash2(seed + 3, i) * (H + 200) + t * sp) % (H + 200) - 100;
    let x = (hash2(seed + 7, i) * (W + 200) + t * wind + Math.sin(t * 0.9 + i) * 25) % (W + 200) - 100;
    const a = alpha * (0.5 + 0.5 * hash2(seed + 11, i));
    if (blur) { g.fillStyle = rg(g, x, y, 0, r, [[0, `rgba(255,255,255,${a})`], [1, 'rgba(255,255,255,0)']]); g.fillRect(x - r, y - r, 2 * r, 2 * r); }
    else { g.globalAlpha = a; circ(g, x, y, r); g.fill(); }
  }
  g.restore();
}
// bokeh lights
function bokeh(g, t, n, seed, cols, rmin, rmax, alpha, area = [0, 0, W, H], drift = 8) {
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const x = area[0] + hash2(seed, i) * area[2] + Math.sin(t * 0.4 + i) * drift, y = area[1] + hash2(i, seed + 1) * area[3] + Math.cos(t * 0.3 + i * 1.7) * drift;
    const r = lerp(rmin, rmax, hash2(seed + 2, i)); const c = cols[i % cols.length]; const tw_ = 0.65 + 0.35 * Math.sin(t * (1 + hash(i) * 2) + i * 3);
    g.fillStyle = rg(g, x, y, 0, r, [[0, rgba(c, alpha * tw_)], [0.7, rgba(c, alpha * 0.55 * tw_)], [1, rgba(c, 0)]]);
    g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  g.restore();
}
// film grain tiles (precomputed)
const GRAIN = [0, 1, 2, 3].map(k => mk(512, 512, (g, w, h) => { const id = g.createImageData(w, h); for (let i = 0; i < w * h; i++) { const v = 128 + (hash(i * 1.37 + k * 999.1) - 0.5) * 70; id.data[i * 4] = id.data[i * 4 + 1] = id.data[i * 4 + 2] = v; id.data[i * 4 + 3] = 255; } g.putImageData(id, 0, 0); }));
function grain(g, t, a = 0.05) { const k = Math.floor(t * 24) % 4; g.save(); g.globalAlpha = a; g.globalCompositeOperation = 'overlay'; const p = g.createPattern(GRAIN[k], 'repeat'); g.fillStyle = p; const ox = Math.floor(hash(Math.floor(t * 24)) * 512); g.translate(-ox, -ox); g.fillRect(0, 0, W + 512, H + 512); g.restore(); }
function vignette(g, a = 0.55, inner = 0.45) { g.save(); g.fillStyle = rg(g, W / 2, H * 0.48, H * inner * 0.5, H * 0.78, [[0, 'rgba(0,0,0,0)'], [1, `rgba(0,0,0,${a})`]]); g.fillRect(0, 0, W, H); g.restore(); }

// ---------- voice / lip lookup ----------
const PARTS = {}; (window.VO ? VO.parts : []).forEach(p => PARTS[p.id] = p);
const P = id => PARTS[id];
// lip state at time t (single speaker): {o: open 0..1, w: wide 0..1, talking, id}
function lip(t) {
  for (const p of VO.parts) {
    if (t >= p.t0 - 0.05 && t <= p.t1 + 0.05) {
      const L = LIP[p.id]; const f = (t - p.t0 + 0.035) * 60; const i = Math.floor(f), u = f - i;
      const g = (arr, k) => arr[clamp(k, 0, arr.length - 1)] / 99;
      const o = lerp(g(L.o, i), g(L.o, i + 1), u), w = lerp(g(L.w, i), g(L.w, i + 1), u);
      return { o: clamp(o * 1.1), w, talking: true, id: p.id };
    }
  }
  return { o: 0, w: 0.4, talking: false, id: null };
}
// speech energy (smoothed mouth opening) for head motion
function energy(t, win_ = 0.18) { let s = 0, n = 0; for (let k = -4; k <= 4; k++) { s += lip(t + k * win_ / 8).o; n++; } return s / n; }
const speaking = (t, pad = 0) => VO.parts.some(p => t >= p.t0 - pad && t <= p.t1 + pad);
function blinkAt(t, seed = 0) {  // 0 open .. 1 closed, natural blink schedule
  const per = 2.6 + hash(seed) * 1.8; const ph = (t + hash(seed + 5) * per) % per; return ph < 0.13 ? Math.sin(ph / 0.13 * PI) : 0;
}
