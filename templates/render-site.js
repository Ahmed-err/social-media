// Usage: node render-site.js <abs site.html> <abs out.mp4> [fps]
// Records a scroll-driven site at 540x960 CSS px, deviceScaleFactor 2 (=1080x1920). Page defines window.render(t), window.TOTAL.
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
(async () => {
  const [html, out, fpsArg] = process.argv.slice(2);
  const fps = Number(fpsArg || 30);
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'site-'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  await p.evaluate(() => { window.__video = true; return document.fonts.ready; });
  await p.evaluate(() => window.__ready || null);
  const total = await p.evaluate(() => window.TOTAL);
  const n = Math.round(total * fps);
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => window.render(t), i / fps);
    await p.screenshot({ path: `${dir}/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 90 });
  }
  await b.close();
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', `${dir}/f%05d.jpg`,
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', out]);
  fs.rmSync(dir, { recursive: true });
  console.log('frames:', n, '->', out);
})();
