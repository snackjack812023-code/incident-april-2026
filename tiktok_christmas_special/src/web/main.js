// ---------- frame assembly: shot dispatch, titles, cut accents, grade, subtitles ----------
const FONTS = ['400 100px Kanit', '500 100px Kanit', '600 100px Kanit', '700 100px Kanit', '800 100px Kanit', '900 100px Kanit', '100px Bebas', '400 100px Cinzel', '700 100px Cinzel', '900 100px Cinzel'];
Promise.all(FONTS.map(f => document.fonts.load(f, 'กขAa0'))).then(() => { buildInterior(); X.font = font(40, 400); X.fillText('🎄', -100, -100); window.READY = true; });

function dangerTitle(g, t) {
  const a = seg(t, 0.22, 0.34), out = seg(t, 2.05, 2.3); if (a <= 0 || out >= 1) return;
  const slam = outBack(a, 2.2); const [sx, sy] = t < 0.6 ? shake(t, 10 * (1 - seg(t, 0.34, 0.6))) : [0, 0];
  g.save(); g.translate(sx, sy); g.globalAlpha = 1 - out;
  const sc = lerp(2.4, 1, slam) * lerp(1, 1.15, out);
  bigTitle(g, 'CHRISTMAS IN', 510, 470, { size: 112, fam: 'Bebas', ls: 10, scale: sc, glow: 'rgba(255,40,40,0.9)', glowBlur: 50, sw: 8, stroke: '#3A0006', grad: [[0, '#FFFFFF'], [1, '#FFD6D6']] });
  bigTitle(g, 'DANGER!', 510, 690, { size: 250, fam: 'Bebas', ls: 8, scale: sc * (1 + 0.03 * Math.sin(t * 20)), glow: 'rgba(255,30,30,1)', glowBlur: 60, sw: 12, stroke: '#3A0006', grad: [[0, '#FFE9A3'], [0.45, '#FF5A4A'], [1, '#C8102E']], shine: seg(t, 0.4, 1.0) });
  g.restore();
}
const NOPUNCH = new Set([1.30, 26.30]);
window.renderFrame = function (t) {
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; X.filter = 'none';
  X.fillStyle = '#000'; X.fillRect(0, 0, W, H);
  const sh = SHOTS.find(s => t >= s.a && t < s.b) || SHOTS[SHOTS.length - 1];
  X.save(); sh.fn(X, t, clamp((t - sh.a) / (sh.b - sh.a))); X.restore();
  X.setTransform(1, 0, 0, 1, 0, 0); X.filter = 'none'; X.globalAlpha = 1; X.globalCompositeOperation = 'source-over';
  dangerTitle(X, t);
  // cut accent: short exposure punch on hard cuts
  const k = (t - sh.a) / 0.1;
  if (sh.a > 0 && k < 1 && !NOPUNCH.has(sh.a)) { X.save(); X.globalCompositeOperation = 'screen'; X.fillStyle = `rgba(255,240,220,${0.22 * (1 - k)})`; X.fillRect(0, 0, W, H); X.restore(); }
  vignette(X, 0.5, 0.5); grain(X, t, 0.04);
  subs(X, t);
  // no fade-in: frame 0 is already the hook (TikTok preview frame must not be black)
};
