// Headless-canvas renderer.
// video:  node render.js web/index.html FPS n0 n1 out.mp4
// stills: node render.js web/index.html FPS --stills outdir t1,t2,...   (png, times in seconds)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path'); const fs = require('fs');
(async () => {
  const [page_, fpsS, a3, a4, a5] = process.argv.slice(2);
  const fps = +fpsS; const url = 'file://' + path.resolve(page_);
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--font-render-hinting=none',
    '--force-color-profile=srgb', '--disable-lcd-text'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error' || m.text().startsWith('[log]')) console.error('[page]', m.text()); });
  page.on('pageerror', e => console.error('[pageerror]', e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.READY === true, null, { timeout: 120000 });
  if (a3 === '--stills') {
    fs.mkdirSync(a4, { recursive: true });
    for (const ts of a5.split(',')) {
      const t = +ts;
      const b64 = await page.evaluate(async t => { if (window.prepareFrame) await window.prepareFrame(t); window.renderFrame(t); return window.CANVAS.toDataURL('image/png').slice(22); }, t);
      fs.writeFileSync(path.join(a4, `f_${t.toFixed(2).padStart(6, '0')}.png`), Buffer.from(b64, 'base64'));
    }
    await browser.close(); return;
  }
  const n0 = +a3, n1 = +a4, out = a5;
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(fps), '-movflags', '+faststart', out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise(r => ff.on('close', r));
  const t0 = Date.now();
  for (let n = n0; n < n1; n++) {
    const b64 = await page.evaluate(async t => { if (window.prepareFrame) await window.prepareFrame(t); window.renderFrame(t); return window.CANVAS.toDataURL('image/jpeg', 0.95).slice(23); }, n / fps);
    if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    if ((n - n0) % 60 === 0) console.error(`[${out}] frame ${n} (${((Date.now() - t0) / 1000 / Math.max(1, n - n0)).toFixed(2)} s/f)`);
  }
  ff.stdin.end(); await done; await browser.close();
  console.error(`[${out}] done ${n1 - n0} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
})().catch(e => { console.error(e); process.exit(1); });
