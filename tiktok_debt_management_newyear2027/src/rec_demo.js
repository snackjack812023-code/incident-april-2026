// Scripted, frame-stepped screen recording of the demo (fake clock => deterministic 30 fps frames)
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const OUT = path.resolve(process.argv[2] || 'rec'); const URL0 = 'file://' + path.resolve('demo/index.html') + '?rec=1';
const T0 = new Date('2027-01-05T02:41:00Z');
const log = {};
async function session(vp, dpr, mobile) {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: vp, deviceScaleFactor: dpr, isMobile: mobile, hasTouch: mobile });
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('[pageerror]', e.message));
  await p.clock.install({ time: T0 }); await p.clock.pauseAt(new Date(T0.getTime() + 1000));
  let shot = null, n = 0, tick = 0;
  const R = {
    p, b,
    start(name) { shot = name; n = 0; fs.mkdirSync(path.join(OUT, name), { recursive: true }); log[name] = { frames: 0, marks: {} }; },
    mark(k) { log[shot].marks[k] = n; },
    async f(k = 1) { for (let i = 0; i < k; i++) { if (n > 0) await p.clock.runFor([33, 33, 34][tick++ % 3]); await p.screenshot({ path: path.join(OUT, shot, String(n).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 93 }); n++; log[shot].frames = n; } },
    async idle(ms) { await p.clock.runFor(ms); },               // advance time without capturing
    async tapAt(x, y, hold = 4) { await p.mouse.move(x, y); await p.mouse.down(); await R.f(hold); await p.mouse.up(); },
    async tap(sel, hold = 4, dx = 0.5, dy = 0.5) { const bb = await p.locator(sel).first().boundingBox(); if (!bb) throw new Error('no ' + sel); await R.tapAt(bb.x + bb.width * dx, bb.y + bb.height * dy, hold); },
    async type(s, per = 1) { for (const ch of [...s]) { await p.keyboard.type(ch); await R.f(per); } },
  };
  return R;
}
(async () => {
  // ---------------- phone ----------------
  const M = await session({ width: 390, height: 844 }, 3, true);
  await M.p.goto(URL0 + '#overview'); await M.p.evaluate(() => document.fonts.ready);
  M.start('m_reveal'); await M.f(84);                         // first load: count-up of 470,100 (4 debts)
  M.start('m_main'); await M.f(6);
  M.mark('tab_debts'); await M.tap('#tabs a[href="#debts"]', 4); await M.f(12);
  M.mark('add'); await M.tap('.m-only', 4); await M.f(12);
  M.mark('name'); await M.tap('#dname', 3); await M.type('ผ่อนโทรศัพท์ 0%'); await M.f(5);
  M.mark('type'); await M.tap('.types label:has-text("ผ่อนสินค้า")', 3); await M.f(7);
  M.mark('orig'); await M.tap('#dorig', 3); await M.type('36000'); await M.f(4);
  M.mark('bal'); await M.tap('#dbal', 3); await M.type('18000'); await M.f(4);
  M.mark('mon'); await M.tap('#dmon', 3); await M.type('3000'); await M.f(4);
  M.mark('day'); { const bb = await M.p.locator('#dday').boundingBox(); await M.p.evaluate(([x, y]) => window.__demo.touch(x, y, 120), [bb.x + bb.width / 2, bb.y + bb.height / 2]); } await M.f(3); await M.p.selectOption('#dday', '10'); await M.f(7);
  M.mark('save'); await M.tap('#dsave', 4); await M.f(42);
  M.mark('open_new'); await M.tap('.debt[data-id="d101"]', 4, 0.5, 0.3); await M.f(18);
  M.mark('pay'); await M.tap('.sheet [data-act=pay]', 4); await M.f(18);
  M.mark('psave'); await M.tap('#psave', 4); await M.f(48);
  M.mark('tab_cal'); await M.tap('#tabs a[href="#calendar"]', 4); await M.f(14);
  M.mark('day10'); await M.tap('.day[data-v="10"]', 4); await M.f(18);
  M.mark('day5'); await M.tap('.day[data-v="5"]', 4); await M.f(16);
  M.mark('bell'); await M.tap('.top .bell', 4); await M.f(26);
  M.mark('bell_close'); await M.tap('.sheet .x', 4); await M.f(10);
  M.mark('tab_plan'); await M.tap('#tabs a[href="#plan"]', 4); await M.f(14);
  // drag the slider 0 -> 3,000
  M.mark('slide'); {
    const bb = await M.p.locator('#extra').boundingBox(); const r = 11; const X = v => bb.x + r + (bb.width - 2 * r) * v / 15000, y = bb.y + bb.height / 2;
    await M.p.mouse.move(X(0), y); await M.p.mouse.down(); await M.f(3);
    for (let i = 1; i <= 18; i++) { const e = i / 18, k = 1 - (1 - e) ** 2; await M.p.mouse.move(X(3000 * k), y); await M.f(1); }
    await M.p.mouse.up(); await M.f(2);
  }
  M.mark('slid'); await M.f(30);
  M.mark('tab_over'); await M.tap('#tabs a[href="#overview"]', 4); await M.f(20);
  M.mark('scroll'); await M.p.evaluate(() => window.__demo.scroll(560, 900)); await M.f(45);
  const finalState = await M.p.evaluate(() => JSON.parse(JSON.stringify(window.__demo.state())));
  // fresh first-load of the dashboard with the final data (for "how much debt do we have")
  await M.p.evaluate(() => window.__demo.scroll(0, 0)); await M.idle(100);
  M.start('m_final'); await M.p.evaluate(st => window.__demo.set(st), finalState); await M.f(84);
  await M.b.close();
  // ---------------- desktop ----------------
  const D = await session({ width: 1440, height: 900 }, 1.5, false);
  await D.p.goto(URL0 + '#overview'); await D.p.evaluate(() => document.fonts.ready);
  D.start('d_reveal'); await D.f(110);
  D.start('d_final'); await D.p.evaluate(st => window.__demo.set(st), finalState); await D.f(90);
  await D.b.close();
  fs.writeFileSync(path.join(OUT, 'log.json'), JSON.stringify({ log, finalState }, null, 1));
  console.log(JSON.stringify(log));
})().catch(e => { console.error(e); process.exit(1); });
