const { chromium } = require('playwright'); const path = require('path');
const url = 'file://' + path.resolve(process.argv[2]); const out = process.argv[3];
const ok = (c, m) => console.log((c ? 'PASS ' : 'FAIL ') + m);
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 400, height: 860 }, deviceScaleFactor: 1 });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  const txt = s => p.locator(s).first().innerText();
  const tot = async () => (await p.evaluate(() => window.__demo.state().debts.reduce((s, d) => s + d.balance, 0)));
  await p.goto(url + '#overview'); await p.waitForTimeout(1600);
  ok((await txt('.hero .big')) === '฿488,100', 'start total ฿488,100');
  // add a debt from the debts view
  await p.goto(url + '#debts'); await p.waitForTimeout(500);
  await p.click('.m-only'); await p.waitForTimeout(500);
  await p.fill('#dname', 'ทดสอบเพิ่ม'); await p.click('.types label:has-text("ผ่อนสินค้า")');
  ok((await p.inputValue('#dmode')) === 'flat', 'type chip sets interest mode');
  await p.type('#dorig', '12000'); ok((await p.inputValue('#dorig')) === '12,000', 'live comma format');
  await p.type('#dmon', '1000'); await p.selectOption('#dday', '12'); await p.click('#dsave'); await p.waitForTimeout(1400);
  ok((await p.locator('.debt').count()) === 6, '6 debt cards after add');
  ok((await tot()) === 500100, 'balance defaults to original when blank (total 500,100)');
  // validation
  await p.click('.m-only'); await p.waitForTimeout(400); await p.click('#dsave'); ok((await txt('#derr')).includes('ชื่อ'), 'validation message for empty name');
  await p.keyboard.press('Escape'); await p.waitForTimeout(400);
  ok((await p.locator('.sheet').count()) === 0, 'Escape closes sheet');
  // search + filter
  await p.fill('#q', 'บัตร'); await p.waitForTimeout(100); ok((await p.locator('.debt').count()) === 1, 'search filters list');
  await p.fill('#q', ''); await p.click('.fchip:has-text("ผ่อนสินค้า")'); await p.waitForTimeout(100); ok((await p.locator('.debt').count()) === 2, 'type filter');
  await p.click('.fchip:has-text("ทั้งหมด")');
  // edit then delete (with undo)
  await p.click('.debt:has-text("ทดสอบเพิ่ม")'); await p.waitForTimeout(400);
  await p.click('.sheet [data-act=edit]'); await p.waitForTimeout(400); await p.fill('#dname', 'ทดสอบแก้ไข'); await p.click('#dsave'); await p.waitForTimeout(500);
  ok((await p.locator('.debt:has-text("ทดสอบแก้ไข")').count()) === 1, 'edit saved');
  await p.click('.debt:has-text("ทดสอบแก้ไข")'); await p.waitForTimeout(400); await p.click('.sheet [data-act=del]'); await p.waitForTimeout(400); await p.click('#okbtn'); await p.waitForTimeout(500);
  ok((await p.locator('.debt').count()) === 5, 'delete works');
  await p.click('.toast button'); await p.waitForTimeout(300); ok((await p.locator('.debt').count()) === 6, 'undo restores');
  await p.click('.debt:has-text("ทดสอบแก้ไข")'); await p.waitForTimeout(400); await p.click('.sheet [data-act=del]'); await p.waitForTimeout(400); await p.click('#okbtn'); await p.waitForTimeout(500);
  // pay from calendar, overpay clamps
  await p.goto(url + '#calendar'); await p.waitForTimeout(500);
  await p.click('.day:has-text("10")'); await p.waitForTimeout(200); ok((await txt('.cv .card-h h2')).includes('10'), 'select day 10');
  await p.click('.cv [data-act=pay][data-id=d4]'); await p.waitForTimeout(500);
  await p.fill('#pamt', '999999'); await p.dispatchEvent('#pamt', 'input'); ok((await txt('#pafter')) === '฿0', 'after-balance clamps at 0');
  await p.fill('#pdate', '2027-01-04'); await p.dispatchEvent('#pdate', 'change'); ok((await txt('#pdtxt')) === '4 ม.ค. 2027', 'Thai date label updates');
  await p.click('#psave'); await p.waitForTimeout(700);
  ok((await p.evaluate(() => window.__demo.state().debts.find(d => d.id === 'd4').balance)) === 0, 'overpay clamps to balance (d4 closed)');
  ok((await txt('.toast')).includes('เท่ายอดคงเหลือ'), 'toast explains clamp');
  await p.click('.toast button'); await p.waitForTimeout(300);
  ok((await p.evaluate(() => window.__demo.state().debts.find(d => d.id === 'd4').balance)) === 18000, 'undo payment');
  await p.click('[data-act=calm][data-v="1"]'); await p.waitForTimeout(200); ok((await txt('.cal-h h2')).includes('กุมภาพันธ์'), 'next month');
  // plan
  await p.goto(url + '#plan'); await p.waitForTimeout(500);
  const m0 = await txt('#planres .when');
  await p.locator('#extra').fill('3000'); await p.waitForTimeout(200);
  const m1 = await txt('#planres .when'); ok(m0 !== m1, `slider changes estimate (${m0} -> ${m1})`);
  await p.click('.seg button[data-v=snowball]'); await p.waitForTimeout(200); ok((await txt('#planres .when')).length > 0, 'snowball estimate: ' + await txt('#planres .when'));
  ok((await p.locator('#chart path').count()) >= 3, 'chart drawn');
  // history delete + filter
  await p.goto(url + '#history'); await p.waitForTimeout(500);
  const n0 = await p.locator('[data-act=delpay]').count(); await p.click('[data-act=delpay] >> nth=0'); await p.waitForTimeout(300);
  ok((await p.locator('[data-act=delpay]').count()) === n0 - 1, 'delete payment'); await p.click('.toast button'); await p.waitForTimeout(300);
  await p.click('.fchip:has-text("ผ่อนรถยนต์")'); await p.waitForTimeout(200); ok((await p.locator('[data-act=delpay]').count()) === 3, 'history filter by debt');
  // alerts panel + reset
  await p.goto(url + '#overview'); await p.waitForTimeout(400);
  await p.click('.top .bell'); await p.waitForTimeout(400); ok((await p.locator('.sheet .item').count()) === 2, 'alerts panel lists 2');
  await p.keyboard.press('Escape'); await p.waitForTimeout(400);
  await p.click('.demo-note [data-act=reset]'); await p.waitForTimeout(400); await p.click('#okbtn'); await p.waitForTimeout(1500);
  ok((await txt('.hero .big')) === '฿488,100', 'reset restores sample data');
  // persistence
  await p.click('[data-act=pay][data-id=d1]'); await p.waitForTimeout(400); await p.click('#psave'); await p.waitForTimeout(1300);
  await p.reload(); await p.waitForTimeout(1500); ok((await txt('.hero .big')) === '฿478,250', 'saved across reload (localStorage)');
  // no sideways scroll
  for (const w of [400, 700, 1440]) {
    await p.setViewportSize({ width: w, height: 900 });
    for (const v of ['overview', 'debts', 'calendar', 'plan', 'history']) {
      await p.goto(url + '#' + v); await p.waitForTimeout(250);
      const sw = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      if (sw > 0) ok(false, `sideways scroll ${sw}px at ${w} #${v}`);
    }
  }
  ok(true, 'sideways-scroll sweep done');
  // smallest font size + tap targets
  await p.setViewportSize({ width: 400, height: 860 });
  const small = await p.evaluate(() => { const r = []; for (const v of ['overview']) {} document.querySelectorAll('body *').forEach(el => { const cs = getComputedStyle(el); if (el.childNodes.length && [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(cs.fontSize) < 13 && el.offsetParent) r.push(el.tagName + '.' + el.className + ':' + cs.fontSize + ':' + el.textContent.trim().slice(0, 20)); }); return r.slice(0, 8); });
  ok(small.length === 0, 'no text below 13px ' + JSON.stringify(small));
  const tiny = await p.evaluate(() => [...document.querySelectorAll('button,a,input,select')].filter(e => e.offsetParent).map(e => { const r = e.getBoundingClientRect(); return [e.tagName + '.' + e.className + (e.dataset.act ? '[' + e.dataset.act + ']' : ''), Math.round(r.width), Math.round(r.height)]; }).filter(x => x[1] < 44 || x[2] < 44).slice(0, 10));
  ok(tiny.length === 0, 'tap targets >= 44px ' + JSON.stringify(tiny));
  await p.screenshot({ path: out + '/t_overview_400.png', fullPage: false });
  ok(errs.length === 0, 'no page errors ' + JSON.stringify(errs));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
