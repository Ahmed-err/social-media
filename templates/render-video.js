// Usage: node render-video.js <abs video.html> <abs out.mp4> [fps]
// The page must define window.render(t) and window.TOTAL (seconds).
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path'), os = require('os');
(async () => {
  const [html, out, fpsArg] = process.argv.slice(2);
  const fps = Number(fpsArg || 30);
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'frames-'));
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  console.log('font loaded:', await p.evaluate(() => document.fonts.check('700 40px Tajawal')));
  const total = await p.evaluate(() => window.TOTAL);
  const n = Math.round(total * fps);
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => window.render(t), i / fps);
    await p.screenshot({ path: `${dir}/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 90 });
  }
  await b.close();
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', `${dir}/f%05d.jpg`,
    '-f', 'lavfi', '-t', String(total), '-i', 'anullsrc=r=44100:cl=stereo',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-c:a', 'aac', '-shortest', '-movflags', '+faststart', out]);
  fs.rmSync(dir, { recursive: true });
  console.log('frames:', n, '->', out);
})();
