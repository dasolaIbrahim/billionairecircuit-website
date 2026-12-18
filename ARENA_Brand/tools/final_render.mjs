// Render HTML files to PNG at an exact size (artwork for the brand application mockups).
// node final_render.mjs <jobs.json>   jobs: [{"html": "/abs/a.html", "out": "/abs/a.png", "w": 1080, "h": 2340, "transparent": false}]
import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';
const require = createRequire(import.meta.url);
const {chromium} = require('playwright');
const jobs = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const b = await chromium.launch();
for (const j of jobs) {
  const ctx = await b.newContext({viewport: {width: j.w, height: j.h}, deviceScaleFactor: j.scale || 1});
  const p = await ctx.newPage();
  await p.goto('file://' + j.html, {waitUntil: 'load'});
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(async () => {
    await Promise.all([...document.images].map(i => i.complete ? null : new Promise(r => { i.onload = i.onerror = r; })));
  });
  await p.screenshot({path: j.out, omitBackground: !!j.transparent, clip: {x: 0, y: 0, width: j.w, height: j.h}});
  console.log('rendered', j.out);
  await ctx.close();
}
await b.close();
