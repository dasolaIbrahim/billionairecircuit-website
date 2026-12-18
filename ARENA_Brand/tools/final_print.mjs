// Print the final brand identity HTML to a PDF and, optionally, one PNG per page for visual QA.
// node final_print.mjs <index.html> <out.pdf> [pngDir] [pngScale]
import {createRequire} from 'node:module';
const require = createRequire(import.meta.url);
const {chromium} = require('playwright');
const [html, pdf, pngDir, scale] = process.argv.slice(2);
const b = await chromium.launch();
const ctx = await b.newContext({viewport: {width: 1600, height: 900}, deviceScaleFactor: Number(scale || 1)});
const p = await ctx.newPage();
await p.goto('file://' + html, {waitUntil: 'load'});
await p.emulateMedia({media: 'print'});
await p.evaluate(() => document.fonts.ready);
await p.evaluate(async () => {
  const imgs = [...document.images];
  await Promise.all(imgs.map(i => i.complete ? null : new Promise(r => { i.onload = i.onerror = r; })));
});
const opts = {path: pdf, width: '1600px', height: '900px', printBackground: true, preferCSSPageSize: true};
try { await p.pdf({...opts, outline: true, tagged: true}); } catch (e) { await p.pdf(opts); }
if (pngDir) {
  const els = await p.$$('section.pg');
  for (let i = 0; i < els.length; i++) {
    await els[i].screenshot({path: `${pngDir}/page_${String(i + 1).padStart(2, '0')}.png`});
  }
  console.log('pngs', els.length);
}
console.log('printed', pdf);
await b.close();
