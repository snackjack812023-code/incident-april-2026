// ---------- frame assembly ----------
const FONTS = ['400 100px Kanit', '500 100px Kanit', '600 100px Kanit', '700 100px Kanit', '800 100px Kanit', '900 100px Kanit', '600 100px Mont', '700 100px Mont', '800 100px Mont', '900 100px Mont', '500 100px Plex', '600 100px Plex'];
Promise.all(FONTS.map(f => document.fonts.load(f, 'กขAa0฿'))).then(() => { window.READY = true; });
window.prepareFrame = async function (t) { await Promise.all([manNeed(t), ...needFrames(t).map(([c, i]) => recLoad(c, i))]); };
const NOFLASH = new Set([15.75, 19.55]);
window.renderFrame = function (t) {
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; X.filter = 'none';
  X.fillStyle = '#000'; X.fillRect(0, 0, W, H);
  const sh = SHOTS.find(s => t >= s.a && t < s.b) || SHOTS[SHOTS.length - 1];
  X.save(); sh.fn(X, t); X.restore();
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over';
  const k = (t - sh.a) / 0.12;
  if (sh.a > 0 && k < 1 && !NOFLASH.has(sh.a)) { X.save(); X.globalCompositeOperation = 'screen'; X.fillStyle = `rgba(220,240,255,${0.18 * (1 - k)})`; X.fillRect(0, 0, W, H); X.restore(); }
  vignette(X, 0.45, 0.55); grain(X, t, 0.035);
  const demo = t >= 19.55 && t < 29.42;   // recorded app screens can be bright behind the subtitle: darker pill there
  subs(X, t, { y: demo ? 1462 : t > 48.35 ? 1470 : 1448, bgA: demo ? 0.82 : 0.58 });
};
