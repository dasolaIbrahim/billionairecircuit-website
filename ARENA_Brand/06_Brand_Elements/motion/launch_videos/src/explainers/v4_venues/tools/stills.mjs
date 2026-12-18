// Review stills for explainer 04: bundles once, renders the frames given (or STILLS from timing.ts) at scale 1.
//   node --experimental-strip-types src/explainers/v4_venues/tools/stills.mjs [frame ...]
// Writes out/arena-final/explainers/04/stills/<frame>.png.
import path from 'node:path';
import fs from 'node:fs';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

const ROOT = path.resolve(import.meta.dirname, '../../../..');
const timing = await import(path.join(ROOT, 'src/explainers/v4_venues/timing.ts'));
const frames = process.argv.slice(2).map(Number);
const list = frames.length ? frames : timing.STILLS;
const out = path.join(ROOT, 'out/arena-final/explainers/04/stills');
fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.join(ROOT, 'src/explainers/v4_venues/index.ts'), publicDir: path.join(ROOT, 'public')});
const composition = await selectComposition({serveUrl, id: 'explainer-04-venues'});
for (const frame of list) {
  const file = path.join(out, `${String(frame).padStart(3, '0')}.png`);
  await renderStill({serveUrl, composition, frame, output: file, scale: 1});
  console.log(file);
}
