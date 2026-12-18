// Explainer 01's review tools (run from launch_videos/, with Node 22.6+):
//
//   node --experimental-strip-types src/explainers/v1_game_tonight/render.mjs stills [frames...]
//        the frames in STILLS (or the ones named), at scale 1      out/arena-final/explainers/01/stills/<frame>.png
//   node --experimental-strip-types src/explainers/v1_game_tonight/render.mjs sheets <video.mp4>
//        a strip (one frame a second) and a contact sheet (every 10th frame)  out/arena-final/explainers/01/
//
// The video itself renders with the Remotion CLI (see SCRIPT.md), behind the shared render lock.
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const [mode, ...rest] = process.argv.slice(2);
const root = process.cwd();
const out = path.join(root, 'out', 'arena-final', 'explainers', '01');
fs.mkdirSync(out, {recursive: true});
const timing = await import(pathToFileURL(path.join(root, 'src/explainers/v1_game_tonight/timing.ts')).href);

if (mode === 'stills') {
  const {bundle} = await import('@remotion/bundler');
  const {ensureBrowser, renderStill, selectComposition} = await import('@remotion/renderer');
  await ensureBrowser();
  const serveUrl = await bundle({entryPoint: path.join(root, 'src/explainers/v1_game_tonight/index.ts'), publicDir: path.join(root, 'public')});
  const composition = await selectComposition({serveUrl, id: 'explainer-01-game-tonight'});
  const dir = path.join(out, 'stills');
  fs.mkdirSync(dir, {recursive: true});
  const frames = rest.length ? rest.map(Number) : timing.STILLS;
  for (const frame of frames) {
    const file = path.join(dir, `${String(frame).padStart(4, '0')}.png`);
    await renderStill({serveUrl, composition, frame, output: file, scale: Number(process.env.SCALE ?? 1)});
    console.log('wrote', path.relative(root, file));
  }
} else if (mode === 'sheets') {
  const video = rest[0];
  const ff = (...a) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...a], {stdio: 'inherit'});
  ff('-i', video, '-vf', `select='not(mod(n\\,${timing.FPS}))',scale=270:-1,tile=13x2:padding=4:color=0x0A0B0A`, '-frames:v', '1', path.join(out, 'strip.png'));
  ff('-i', video, '-vf', `select='not(mod(n\\,10))',scale=180:-1,tile=13x6:padding=2:color=0x0A0B0A`, '-frames:v', '1', path.join(out, 'contact.png'));
  console.log('wrote strip.png and contact.png in', path.relative(root, out));
} else {
  console.error('Usage: render.mjs stills [frames...] | sheets <video.mp4>');
  process.exit(1);
}
