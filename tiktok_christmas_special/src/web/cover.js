// ---------- TikTok cover 1080x1920 (same cast and sets as the clip) ----------
// Layout follows the EP covers: title block in the upper half, characters in the lower half.
// Title and Santa's face stay inside the 3:4 profile-grid crop (y 240-1680).
function coverTitle(g) {
  // series pill
  g.save(); g.font = font(40, 700, 'Cinzel'); g.letterSpacing = '3px';
  const s = 'MERRY CHRISTMAS SPECIAL'; const tw = g.measureText(s).width; const w = tw + 200, h = 80, y = 292;
  g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 24; g.shadowOffsetY = 8;
  g.fillStyle = lg(g, 0, y - h / 2, 0, y + h / 2, [[0, '#E8263F'], [1, '#A30C22']]); rr(g, 540 - w / 2, y - h / 2, w, h, h / 2); g.fill();
  g.shadowColor = 'transparent'; g.strokeStyle = '#F2C14E'; g.lineWidth = 4; rr(g, 540 - w / 2 + 7, y - h / 2 + 7, w - 14, h - 14, h / 2 - 7); g.stroke();
  g.fillStyle = lg(g, 0, y - 20, 0, y + 20, [[0, '#FFF3C4'], [1, '#F2C14E']]); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 541, y + 3);
  g.letterSpacing = '0px'; g.font = font(42, 400); g.fillText('🎄', 540 - w / 2 + 50, y + 1); g.fillText('🎄', 540 + w / 2 - 50, y + 1);
  g.restore();
  const line = (s, y, size, fill, grad) => bigTitle(g, s, 540, y, { size, fam: 'Kanit', weight: 900, maxw: 990, stroke: '#1B0710', sw: size * 0.16, glow: 'rgba(0,0,0,0.6)', glowBlur: 30, fill, grad });
  line('ถ้าซานต้า', 505, 168, '#FFFFFF');
  line('ตามงานผ่าน LINE', 678, 150, null, [[0, '#FFF6C8'], [0.45, '#FFD84A'], [0.6, '#F2A900'], [1, '#FFE27A']]);
  line('จะเกิดอะไรขึ้น?', 885, 156, null, [[0, '#FF9A9A'], [0.5, '#FF4258'], [1, '#D5102B']]);
}
function speechBubble(g, cx, cy, parts, tail, size = 60) {
  g.save(); g.font = font(size, 900);
  const tw = parts.reduce((a, p) => a + g.measureText(p[0]).width, 0); const w = tw + 90, h = size * 1.9, x = cx - w / 2, y = cy - h / 2;
  g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 26; g.shadowOffsetY = 10;
  g.fillStyle = '#FFFFFF'; rr(g, x, y, w, h, h / 2); g.fill();
  g.beginPath(); g.moveTo(tail[0], y + h - 4); g.lineTo(tail[1], y + h - 4); g.lineTo(tail[2], tail[3]); g.closePath(); g.fill();
  g.shadowColor = 'transparent'; g.textBaseline = 'middle'; g.textAlign = 'left';
  let px = cx - tw / 2; for (const [s, col] of parts) { g.fillStyle = col; g.fillText(s, px, cy + 4); px += g.measureText(s).width; }
  g.restore();
}
function clipboard(g, x, y, rot) {
  g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = '#7A4A28'; rr(g, -78, -96, 156, 196, 12); g.fill(); g.fillStyle = '#FFFFFF'; g.fillRect(-64, -78, 128, 166); g.fillStyle = '#B0B6C2'; rr(g, -26, -104, 52, 22, 8); g.fill();
  g.fillStyle = '#F2A33A'; g.font = font(26, 800); g.textAlign = 'center'; g.fillText('รออนุมัติ', 0, -40); g.font = font(40, 400); g.fillText('⏳', 0, 22); g.fillStyle = '#C9CED8'; g.fillRect(-46, 46, 92, 8); g.fillRect(-46, 62, 70, 8); g.restore();
}
function freeBadge(g, x, y, rot) {
  g.save(); g.translate(x, y); g.rotate(rot);
  g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 24; g.shadowOffsetY = 10;
  g.fillStyle = lg(g, 0, -105, 0, 105, [[0, '#FFE58A'], [0.5, '#F2C14E'], [1, '#C98F1C']]); star(g, 0, 0, 112, 94, 18, 0); g.fill(); g.shadowColor = 'transparent';
  g.fillStyle = lg(g, 0, -80, 0, 80, [[0, '#E8263F'], [1, '#A30C22']]); circ(g, 0, 0, 82); g.fill();
  g.strokeStyle = '#FFE08A'; g.lineWidth = 4; g.setLineDash([7, 7]); circ(g, 0, 0, 72); g.stroke(); g.setLineDash([]);
  txt(g, 'แจกฟรี!', 0, 14, { size: 41, weight: 900, fill: '#FFFFFF', shadow: 'rgba(0,0,0,0.35)', shadowBlur: 6, shadowY: 3 });
  g.font = font(36, 400); g.textAlign = 'center'; g.fillText('🎁', 0, -30);
  txt(g, 'ท้ายคลิป', 0, 56, { size: 24, weight: 700, fill: '#FFE08A' });
  g.restore();
}
window.renderFrame = function (v) {
  const g = X, t = 100.0, V = Math.round(v || 0);
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none';
  // background: the chaos factory (blurred); countdown board kept out of frame
  blurBG(g, 3, gb => hall(gb, t, { x: 1000, y: 1640, z: 1.1 }, 'chaos'));
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = lg(g, 0, 0, 0, 1180, [[0, 'rgba(12,6,24,0.88)'], [0.6, 'rgba(24,8,22,0.62)'], [1, 'rgba(24,8,22,0)']]); g.fillRect(0, 0, W, 1180);
  bokeh(g, 2.0, 22, 31, ['#FF4D4D', '#FFD54A', '#4DE39A', '#FFB65C'], 18, 46, 0.22, [0, 120, W, 900], 0);
  glow(g, 0, 120, 620, '#FF2A3A', 0.30); glow(g, W, 120, 620, '#FF2A3A', 0.30); glow(g, 540, 1000, 700, '#FF3B2F', 0.16);
  snow(g, 3.2, 70, 11, 5, 60, 0.7); snow(g, 7.1, 24, 12, 9, 80, 0.45, true);
  for (let i = 0; i < 12; i++) { const x = 60 + hash(i * 3.1) * 960, y = 170 + hash(i * 7.7) * 780; g.fillStyle = `rgba(255,236,170,${0.35 + 0.5 * hash(i + 2)})`; star(g, x, y, 6 + 9 * hash(i + 9), 2.5, 4, 0); g.fill(); }
  coverTitle(g);
  // warm rim glow behind Santa
  glow(g, 540, 1330, 620, '#FFB65C', 0.30);
  camT(g, { x: 540, y: 960, z: 1 });
  // Santa: hand on his head, phone flooding with chats
  const VV = V % 10 === 0 ? 2 : V % 10; const armL = VV === 1 ? { t: [-330, -720], pose: 'open', front: true, bend: -1 } : VV === 2 ? { t: [-150, -790], pose: 'mitten', front: true, bend: 1 } : VV === 3 ? { t: [-200, -735], pose: 'fist', front: true, bend: 1 } : { t: [-150, -790], pose: 'open', front: true, bend: 1 };
  santa(g, t, { x: 540, y: 2060, s: 1.05, still: true, talk: false, head: { tilt: VV === 1 ? 0.04 : -0.05 },
    face: { brow: 0.8, browTilt: 0.34, eye: 1.15, smile: -0.7, o: 1, w: 0.32, sweat: 1, blink: 0, lookX: 0.12 },
    armL, armR: { t: [292, -700], pose: 'hold', front: true, bend: -1 },
    after: (gg, hp) => { const h = hp.R; if (h) { phoneChat(gg, h.h[0] + 24, h.h[1] - 150, 0.66, 0, { rot: 0.1, scroll: 0, msgs: ['งานถึงไหนแล้ว?', 'ส่งใน LINE แล้ว!', 'ไฟล์ไหน?', 'final_v7??', 'ใครทำต่อ??', 'รออนุมัติ...'] }); const q = gg.getTransform().transformPoint(new DOMPoint(h.h[0] + 24, h.h[1] - 150)); window.PH = [q.x, q.y]; } } });
  g.setTransform(1, 0, 0, 1, 0, 0);
  // phone buzzing: vibration marks + one big badge on its corner
  if (window.PH) { const [px, py] = window.PH;
    g.save(); g.strokeStyle = '#FFE08A'; g.lineCap = 'round'; g.lineWidth = 7; g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 8;
    for (const sd of [1]) for (let k = 0; k < 3; k++) { const r = 128 + k * 26; g.beginPath(); g.arc(px + sd * 6, py - 20, r, sd > 0 ? -0.42 : PI - 0.42, sd > 0 ? 0.42 : PI + 0.42); g.globalAlpha = 0.9 - k * 0.25; g.stroke(); }
    g.restore();
    const bx = px + 84, by = py - 150;
    g.save(); g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 16; g.shadowOffsetY = 6; g.fillStyle = '#E8263F'; circ(g, bx, by, 40); g.fill(); g.shadowColor = 'transparent';
    g.strokeStyle = '#FFFFFF'; g.lineWidth = 5; circ(g, bx, by, 40); g.stroke(); txt(g, '99+', bx, by + 12, { size: 33, weight: 900, fill: '#FFFFFF' }); g.restore(); }
  // Santa's line
  speechBubble(g, 330, 1035, [['คืนนี้จะ', '#1B1420'], ['ส่งทันไหม!?', '#E8263F']], [360, 450, 470, 1190], 62);
  // foreground: soft gifts, then the elves in front
  g.save(); g.filter = 'blur(3px)'; giftBox(g, 40, 1990, 240, 190, '#C8102E', COL.gold); giftBox(g, 1050, 2000, 260, 200, COL.green2, COL.gold); g.restore();
  camT(g, { x: 540, y: 960, z: 1 });
  elf(g, t, 'elf2', { x: 150, y: 1880, s: 0.6, still: true, talk: false, head: { tilt: 0.08 }, face: { brow: 0.7, browTilt: 0.25, smile: -0.2, lookX: 0.35, blink: 0 },
    before: (gg) => clipboard(gg, 5, -250, -0.08),
    armL: { t: [-62, -232], pose: 'mitten', front: true }, armR: { t: [72, -226], pose: 'mitten', front: true } });
  elf(g, t, 'elf3', { x: 915, y: 1880, s: 0.6, still: true, talk: false, head: { tilt: 0.14 }, face: { brow: 0.9, eye: 1.12, smile: 0, o: 0.45, w: 0.3, lookX: -0.5, blink: 0 },
    armL: { t: [-170, -330], pose: 'mitten', bend: 1 }, armR: { t: [170, -330], pose: 'mitten', bend: -1 },
    after: (gg, hp) => { if (hp.R) giftBox(gg, hp.R.h[0], hp.R.h[1] + 24, 100, 84, COL.green2, COL.gold); } });
  g.setTransform(1, 0, 0, 1, 0, 0);
  for (let k = 0; k < 3; k++) txt(g, '?', 868 + k * 56, 1478 - k * 21, { size: 58, weight: 900, fill: COL.gold2, stroke: '#2A1A0A', sw: 8 });
  if (V >= 10) { g.save(); g.translate(112, 1318); g.scale(0.92, 0.92); freeBadge(g, 0, 0, -0.16); g.restore(); }
  vignette(g, 0.42, 0.5); grain(g, 0.5, 0.03);
};
