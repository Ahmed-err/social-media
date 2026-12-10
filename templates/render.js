const { chromium } = require('playwright');
(async () => {
  const [html, outDir] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  console.log('font loaded:', await p.evaluate(() => document.fonts.check('700 40px Tajawal')));
  const els = await p.$$('section.s');
  for (let i = 0; i < els.length; i++) {
    await els[i].screenshot({ path: `${outDir}/slide${i + 1}.jpg`, type: 'jpeg', quality: 92 });
  }
  console.log('slides:', els.length);
  await b.close();
})();
