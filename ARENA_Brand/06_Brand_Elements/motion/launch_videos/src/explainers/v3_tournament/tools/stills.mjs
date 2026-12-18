// Review stills for video 3: one bundle, then each frame named on the command line (or timing.ts STILLS) at scale 1,
// to out/arena-final/explainers/03/stills/, and a contact sheet of them.
//   node --experimental-strip-types src/explainers/v3_tournament/tools/stills.mjs [frame ...]
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {bundle} from '@remotion/bundler';
import {ensureBrowser, renderStill, selectComposition} from '@remotion/renderer';

const root = process.cwd();
const here = path.join(root, 'src/explainers/v3_tournament');
const timing = await import(pathToFileURL(path.join(here, 'timing.ts')).href);
const frames = process.argv.slice(2).map(Number).filter(n => !Number.isNaN(n));
const list = frames.length ? frames : timing.STILLS;
const out = path.join(root, 'out/arena-final/explainers/03/stills');
fs.mkdirSync(out, {recursive: true});
await ensureBrowser();
const serveUrl = await bundle({entryPoint: path.join(here, 'index.ts'), publicDir: path.join(root, 'public')});
const composition = await selectComposition({serveUrl, id: 'arena-explainer-03'});
const files = [];
for (const frame of list) {
  const file = path.join(out, `${String(frame).padStart(4, '0')}.png`);
  await renderStill({serveUrl, composition, frame, output: file, scale: 1});
  files.push(file);
  console.log('wrote', path.relative(root, file));
}
const sheet = path.join(out, 'sheet.png');
const cols = Math.min(files.length, 8);
execFileSync('ffmpeg', ['-v', 'error', '-y', ...files.flatMap(f => ['-i', f]), '-filter_complex',
  `${files.map((_, i) => `[${i}]scale=270:-1[s${i}]`).join(';')};${files.map((_, i) => `[s${i}]`).join('')}xstack=inputs=${files.length}:layout=${files.map((_, i) => `${(i % cols) * 270}_${Math.floor(i / cols) * 480}`).join('|')}:fill=black`,
  sheet]);
console.log('wrote', path.relative(root, sheet));
