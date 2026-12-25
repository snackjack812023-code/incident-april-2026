// dump subtitle cues from the page (single source of truth) to JSON
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const p = await b.newPage();
  await p.goto('file://' + path.resolve('web/index.html'));
  await p.waitForFunction(() => window.READY === true, null, { timeout: 60000 });
  const cues = await p.evaluate(() => CUES.map(c => ({ a: c.a, b: c.b, s: c.s })));
  require('fs').writeFileSync('out/cues.json', JSON.stringify(cues, null, 1));
  console.log(cues.length + ' cues');
  await b.close();
})();
