// Screenshot HTML pages to PNG at a fixed size: node r2_shoot.mjs jobs.json <w> <h>   (jobs: [[html, png], ...])
import {createRequire} from 'node:module';
import {readFileSync} from 'node:fs';
const require = createRequire(import.meta.url);
const {chromium} = require('playwright');
const [jobsFile, w, h] = process.argv.slice(2);
const b = await chromium.launch();
const p = await b.newPage({viewport: {width: +w, height: +h}});
for (const [html, png] of JSON.parse(readFileSync(jobsFile, 'utf8'))) {
  await p.goto('file://' + html, {waitUntil: 'load'});
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(100);
  await p.screenshot({path: png});
  console.log('shot', png);
}
await b.close();
