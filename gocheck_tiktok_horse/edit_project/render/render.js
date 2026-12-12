// usage: node render.js frames <outDir> <start> <end> <workers>
//        node render.js preview <outDir> <t1,t2,...> <bgDir>
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
const html = 'file://' + path.join(__dirname, 'overlay.html');
(async () => {
  const [mode, outDir] = process.argv.slice(2, 4);
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch({ args: ['--font-render-hinting=none', '--disable-lcd-text'] });
  async function newPage() {
    const p = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
    await p.goto(html); await p.evaluate(() => window.READY);
    return p;
  }
  if (mode === 'frames') {
    const start = +process.argv[4], end = +process.argv[5], W = +(process.argv[6] || 3);
    const fps = +(process.env.FPS || 24); let next = start, done = 0; const t0 = Date.now();
    await Promise.all(Array.from({ length: W }, async () => {
      const p = await newPage();
      while (true) {
        const i = next++; if (i >= end) break;
        await p.evaluate(t => window.renderAt(t), i / fps);
        await p.screenshot({ path: path.join(outDir, `ov_${String(i).padStart(5, '0')}.png`), omitBackground: true });
        if (++done % 100 === 0) console.log(`${done} frames, ${((Date.now() - t0) / done).toFixed(0)} ms/frame`);
      }
    }));
    console.log('done', done, 'frames in', ((Date.now() - t0) / 1000).toFixed(1), 's');
  } else {
    const times = process.argv[4].split(',').map(Number), bgDir = process.argv[5];
    const p = await newPage();
    for (const t of times) {
      const bg = path.resolve(bgDir, `bg_${t.toFixed(2)}.jpg`);
      await p.evaluate(async src => {
        let im = document.getElementById('pvbg');
        if (!im) { im = document.createElement('img'); im.id = 'pvbg'; im.style.cssText = 'position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:-1'; document.body.prepend(im); }
        if (src) { im.src = src; await im.decode(); im.style.display = ''; } else im.style.display = 'none';
      }, fs.existsSync(bg) ? 'file://' + bg : null);
      await p.evaluate(t => window.renderAt(t), t);
      await p.screenshot({ path: path.join(outDir, `pv_${t.toFixed(2)}.jpg`), type: 'jpeg', quality: 80 });
    }
  }
  await browser.close();
})();
