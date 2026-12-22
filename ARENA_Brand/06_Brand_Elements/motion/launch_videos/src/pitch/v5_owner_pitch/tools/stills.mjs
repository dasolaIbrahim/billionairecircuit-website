// Review stills for pitch 05 (ARENA for court owners): bundles once, renders the frames given (or STILLS from timing.ts) at scale 1.
//   node --experimental-strip-types src/pitch/v5_owner_pitch/tools/stills.mjs [frame ...]
// Writes out/arena-final/pitch/05/stills/<frame>.png.
import path from 'node:path';
import fs from 'node:fs';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

const ROOT = path.resolve(import.meta.dirname, '../../../..');
const timing = await import(path.join(ROOT, 'src/pitch/v5_owner_pitch/timing.ts'));
const frames = process.argv.slice(2).map(Number);
const list = frames.length ? frames : timing.STILLS;
const out = path.join(ROOT, 'out/arena-final/pitch/05/stills');
fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.join(ROOT, 'src/pitch/v5_owner_pitch/index.ts'), publicDir: path.join(ROOT, 'public')});
const composition = await selectComposition({serveUrl, id: 'arena-owner-pitch'});
for (const frame of list) {
  const file = path.join(out, `${String(frame).padStart(3, '0')}.png`);
  await renderStill({serveUrl, composition, frame, output: file, scale: 1});
  console.log(file);
}
