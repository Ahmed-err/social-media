// Usage: node render-3d.js <dir> <page.html> <out.mp4> [fps] [t1,t2,... for snapshots]
// Serves <dir> over http (ES modules), renders a WebGL page at 540x960 @2x with SwiftShader, encodes to mp4.
const { chromium } = require('playwright');
const { execFileSync, spawn } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
(async () => {
  const [dir, page, out, fpsArg, snaps] = process.argv.slice(2);
  const fps = Number(fpsArg || 30);
  const port = 8700 + Math.floor(Math.random() * 200);
  const srv = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1'], { cwd: dir, stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 800));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  p.on('pageerror', e => console.log('PAGEERR', e.message));
  await p.goto(`http://127.0.0.1:${port}/${page}`, { waitUntil: 'networkidle' });
  await p.waitForFunction(() => typeof window.render === 'function' && window.__ready);
  await p.evaluate(() => window.__ready);
  if (snaps) {
    for (const t of snaps.split(',')) { await p.evaluate(t => window.render(t), Number(t)); await p.screenshot({ path: `${out}_${t}.jpg`, type: 'jpeg', quality: 85 }); }
  } else {
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'f3d-'));
    const total = await p.evaluate(() => window.TOTAL); const n = Math.round(total * fps);
    const t0 = Date.now();
    for (let i = 0; i < n; i++) {
      await p.evaluate(t => window.render(t), i / fps);
      await p.screenshot({ path: `${tmp}/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 });
      if (i % 60 === 0) console.log('frame', i, '/', n, ((Date.now() - t0) / 1000).toFixed(0) + 's');
    }
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', `${tmp}/f%05d.jpg`, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-movflags', '+faststart', out]);
    fs.rmSync(tmp, { recursive: true }); console.log('frames:', n, '->', out);
  }
  await b.close(); srv.kill();
})();
