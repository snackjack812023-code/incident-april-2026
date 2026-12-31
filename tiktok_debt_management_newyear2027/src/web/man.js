// ---------- the presenter of the cover: one transparent picture per output frame (30 fps) ----------
// ../man/<shot>/0000.webp ... body, arms and moving head are put together by presenter/pup_render.py
const MAN = {
  s1: { t0: 0, t1: 5.05 },
  s2: { t0: 11.42, t1: 15.75 },
  s3: { t0: 29.42, t1: 34.12 },
  s4: { t0: 44.32, t1: 48.35 },
  s5: { t0: 48.35, t1: 53.2 },
};
// size of the drawn figure in its own pixels, and the room around it that raised hands may use (l, r, t); q = pixels of the file per figure pixel
const MANP = { W: 736, H: 1024 }, MANP3 = { W: 640, H: 1120 }, MANR = { l: 130, r: 200, t: 70, q: 1.25 };
const manSize = s => s === 's3' ? MANP3 : MANP;
const manFirst = s => Math.ceil(MAN[s].t0 * 30 - 1e-6);
const manCount = s => Math.ceil(MAN[s].t1 * 30 - 1e-6) - manFirst(s);
const manIdx = (t, s) => clamp(Math.round(t * 30) - manFirst(s), 0, manCount(s) - 1);
const manAt = t => Object.keys(MAN).filter(s => t >= MAN[s].t0 && t < MAN[s].t1);
const manKey = (s, i) => s + '/' + String(i).padStart(4, '0');
const MANC = { cache: new Map(), order: [] };
function manLoad(s, i) {
  const key = manKey(s, i); if (MANC.cache.has(key)) return MANC.cache.get(key).p;
  const img = new Image(), ent = { img, ok: false };
  ent.p = new Promise(res => { img.onload = () => { ent.ok = true; res(); }; img.onerror = () => { console.error('[log] missing man ' + key); res(); }; });
  img.src = '../man/' + key + '.webp'; MANC.cache.set(key, ent); MANC.order.push(key);
  while (MANC.order.length > 8) MANC.cache.delete(MANC.order.shift());
  return ent.p;
}
const manNeed = t => Promise.all(manAt(t).map(s => manLoad(s, manIdx(t, s))));
const manBuf = document.createElement('canvas');
// o: x = centre of the figure, y = its bottom edge, k = width of the figure / 1080, lights = [{x,y,r,col,a}] in screen space, shade = darkening of the bottom part
function drawMan(g, s, t, o) {
  const e = MANC.cache.get(manKey(s, manIdx(t, s))); if (!e || !e.ok) return;
  const im = e.img, P = manSize(s), sc = 1080 * o.k / P.W, kk = MANR.q / sc, w = im.naturalWidth / kk, h = im.naturalHeight / kk, x = o.x - (P.W / 2 + MANR.l) * sc, y = o.y - (P.H + MANR.t) * sc;
  if (manBuf.width !== im.naturalWidth || manBuf.height !== im.naturalHeight) { manBuf.width = im.naturalWidth; manBuf.height = im.naturalHeight; }
  const b = manBuf.getContext('2d'); b.globalCompositeOperation = 'source-over'; b.globalAlpha = 1; b.clearRect(0, 0, manBuf.width, manBuf.height); b.drawImage(im, 0, 0);
  b.globalCompositeOperation = 'source-atop';
  // the suit sinks softly into the dark floor so the subtitle and the scene stay readable
  const sh = o.shade ?? 0.7, y0 = (1470 - y) * kk, y1 = (1800 - y) * kk; if (sh > 0) { b.fillStyle = lg(b, 0, y0, 0, y1, [[0, 'rgba(4,10,26,0)'], [1, `rgba(4,10,26,${sh})`]]); b.fillRect(0, y0, manBuf.width, manBuf.height - y0); }
  for (const L of o.lights || []) { const lx = (L.x - x) * kk, ly = (L.y - y) * kk, r = L.r * kk; b.globalCompositeOperation = 'source-atop'; b.fillStyle = rg(b, lx, ly, r * 0.05, r, [[0, rgba(L.col, L.a)], [0.45, rgba(L.col, L.a * 0.45)], [1, rgba(L.col, 0)]]); b.fillRect(0, 0, manBuf.width, manBuf.height); }
  // the lower edge of the figure melts into the scene
  const f1 = (Math.min(o.y, o.fade ? o.fade[1] : o.y) - y) * kk, f0 = f1 - (o.fade ? (o.fade[1] - o.fade[0]) : 150) * kk;
  b.globalCompositeOperation = 'destination-out'; b.fillStyle = lg(b, 0, f0, 0, f1, [[0, 'rgba(0,0,0,0)'], [0.5, 'rgba(0,0,0,0.5)'], [1, 'rgba(0,0,0,1)']]); b.fillRect(0, f0, manBuf.width, manBuf.height - f0);
  b.globalCompositeOperation = 'source-over';
  g.save(); if (o.alpha !== undefined) g.globalAlpha *= o.alpha; g.imageSmoothingQuality = 'high'; g.drawImage(manBuf, x, y, w, h); g.restore();
}
