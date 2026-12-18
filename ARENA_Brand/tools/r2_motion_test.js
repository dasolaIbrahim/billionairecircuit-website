// R2 motion test: renders the Pixel Scoreboard Lottie with lottie-web (canvas renderer) in Playwright Chromium,
// in a modern profile and an EMULATED low-end Android profile (not a physical device).
// usage: node r2_motion_test.js <path/to/lottie_canvas.min.js> <outdir>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const LOTTIE = process.argv[2], OUT = process.argv[3];
const MOTION = path.join(__dirname, '..', '06_Brand_Elements', 'motion');
const reveal = fs.readFileSync(path.join(MOTION, 'pixel_scoreboard_reveal.json'), 'utf8');
const pulse = fs.readFileSync(path.join(MOTION, 'pixel_live_pulse.json'), 'utf8');
const SHEET_FRAMES = [3, 7, 11, 15, 20, 26, 33, 44];

const PROFILES = [
  { name: 'modern', viewport: { width: 800, height: 800 }, dpr: 2, size: 512, cpu: 1, ua: null },
  { name: 'lowend_android', viewport: { width: 360, height: 640 }, dpr: 1.5, size: 320, cpu: 6, mobile: true,
    ua: 'Mozilla/5.0 (Linux; Android 8.1.0; SM-J710F Build/M1AJQ; wv) AppleWebKit/537.36 (KHTML, like Gecko) ' +
        'Version/4.0 Chrome/69.0.3497.100 Mobile Safari/537.36' },
];

const html = (size, bg) => `<!doctype html><meta name=viewport content="width=device-width,initial-scale=1">
<style>html,body{margin:0;background:${bg}}#c{width:${size}px;height:${size}px;margin:20px auto}</style><div id=c></div>`;

async function run(p, browser) {
  const ctx = await browser.newContext({ viewport: p.viewport, deviceScaleFactor: p.dpr, isMobile: !!p.mobile,
    hasTouch: !!p.mobile, userAgent: p.ua || undefined });
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: p.cpu });
  await page.setContent(html(p.size, '#0B0D0E'));
  await page.addScriptTag({ path: LOTTIE });
  const res = { profile: p.name, viewport: p.viewport, dpr: p.dpr, cpuThrottle: p.cpu, ua: p.ua || 'default' };
  const dir = path.join(OUT, p.name); fs.mkdirSync(dir, { recursive: true });

  // load time + error capture
  res.load = await page.evaluate((data) => new Promise((ok) => {
    const t0 = performance.now(); let err = null;
    window.anim = lottie.loadAnimation({ container: document.getElementById('c'), renderer: 'canvas',
      loop: false, autoplay: false, animationData: JSON.parse(data),
      rendererSettings: { clearCanvas: true, preserveAspectRatio: 'xMidYMid meet' } });
    anim.addEventListener('data_failed', () => err = 'data_failed');
    anim.addEventListener('error', (e) => err = String(e && e.nativeError || e));
    const done = () => ok({ ms: +(performance.now() - t0).toFixed(1), err, totalFrames: anim.totalFrames });
    if (anim.isLoaded) done(); else anim.addEventListener('DOMLoaded', done);
  }), reveal);

  // per-frame render cost (synchronous canvas draw), 3 passes over all frames
  res.renderCost = await page.evaluate(() => {
    const t = [];
    for (let pass = 0; pass < 3; pass++) for (let f = 0; f < anim.totalFrames; f++) {
      const t0 = performance.now(); anim.goToAndStop(f, true); t.push(performance.now() - t0);
    }
    t.sort((a, b) => a - b);
    const q = (x) => +t[Math.min(t.length - 1, Math.floor(x * t.length))].toFixed(2);
    return { samples: t.length, median_ms: q(0.5), p95_ms: q(0.95), max_ms: +t[t.length - 1].toFixed(2) };
  });

  // real-time playback, 3 runs: rAF intervals while playing; a "dropped" frame = a gap > 50 ms (missed a 30 fps slot)
  res.playback = [];
  for (let i = 0; i < 3; i++) {
    res.playback.push(await page.evaluate(() => new Promise((ok) => {
      const gaps = []; let last = null, frames = new Set(), playing = true;
      anim.goToAndStop(0, true);
      const tick = (ts) => { if (last !== null) gaps.push(ts - last); last = ts; if (playing) requestAnimationFrame(tick); };
      const onEnter = () => frames.add(Math.floor(anim.currentFrame));
      anim.addEventListener('enterFrame', onEnter);
      const t0 = performance.now();
      anim.addEventListener('complete', function c() {
        playing = false; anim.removeEventListener('complete', c); anim.removeEventListener('enterFrame', onEnter);
        gaps.sort((a, b) => a - b);
        const dropped = gaps.filter((g) => g > 50).length;
        const missedContent = gaps.reduce((n, g) => n + Math.max(0, Math.round(g / (1000 / 30)) - 1), 0);
        ok({ wall_ms: +(performance.now() - t0).toFixed(0), rafCount: gaps.length,
          rafMedian_ms: +gaps[Math.floor(gaps.length / 2)].toFixed(1), rafMax_ms: +gaps[gaps.length - 1].toFixed(1),
          gapsOver50ms: dropped, est30fpsFramesSkipped: missedContent, distinctFramesDrawn: frames.size });
      });
      requestAnimationFrame(tick); anim.play();
    })));
  }

  // contact-sheet frames (canvas)
  const el = await page.$('#c');
  for (const f of SHEET_FRAMES) {
    await page.evaluate((f) => new Promise((ok) => { anim.goToAndStop(f, true); requestAnimationFrame(() => ok()); }), f);
    await el.screenshot({ path: path.join(dir, `f${String(f).padStart(2, '0')}.png`) });
  }
  // every frame, for the GIF (modern only)
  if (p.name === 'modern') {
    const all = path.join(OUT, 'all'); fs.mkdirSync(all, { recursive: true });
    await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
    for (let f = 0; f < 45; f++) {
      await page.evaluate((f) => new Promise((ok) => { anim.goToAndStop(f, true); requestAnimationFrame(() => ok()); }), f);
      await el.screenshot({ path: path.join(all, `r${String(f).padStart(2, '0')}.png`) });
    }
  }
  // live pulse: load + 4 frames
  res.pulse = await page.evaluate((data) => new Promise((ok) => {
    anim.destroy(); const t0 = performance.now();
    window.anim = lottie.loadAnimation({ container: document.getElementById('c'), renderer: 'canvas', loop: true,
      autoplay: false, animationData: JSON.parse(data) });
    const done = () => ok({ load_ms: +(performance.now() - t0).toFixed(1), totalFrames: anim.totalFrames });
    if (anim.isLoaded) done(); else anim.addEventListener('DOMLoaded', done);
  }), pulse);
  for (const f of [0, 6, 20, 29]) {
    await page.evaluate((f) => new Promise((ok) => { anim.goToAndStop(f, true); requestAnimationFrame(() => ok()); }), f);
    await el.screenshot({ path: path.join(dir, `pulse_f${String(f).padStart(2, '0')}.png`) });
  }
  res.consoleErrors = [];
  await ctx.close();
  return res;
}

(async () => {
  const browser = await chromium.launch();
  const results = [];
  for (const p of PROFILES) results.push(await run(p, browser));
  results.unshift({ chromium: browser.version(), lottieWeb: '5.12.2 (lottie_canvas.min.js)', date: new Date().toISOString() });
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'results.json'), JSON.stringify(results, null, 2));
  console.log(JSON.stringify(results, null, 2));
})();
