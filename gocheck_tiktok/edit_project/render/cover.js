const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--font-render-hinting=none'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(__dirname, 'cover.html'));
  await p.evaluate(async () => { await document.fonts.ready; await document.getElementById('bg').decode(); });
  await p.screenshot({ path: process.argv[2], type: 'png' });
  await b.close();
})();
