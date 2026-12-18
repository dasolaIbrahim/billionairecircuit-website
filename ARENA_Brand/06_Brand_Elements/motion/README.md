# D3 Pixel Scoreboard: motion (Round 2)

The square-pixel location pin, lit like a stadium LED scoreboard. Geometry comes from `tools/pixel.py` (live pose: `PIN` rows, `INNER_PIN` cut-out, and the live signal from `POSES["live"]["add"]`). Colours are **green and black only**: lime `#B8FF2C`, ink `#0B0D0E`, bone `#F2F5EE`, plus `#1B1F21` (a near-black) for the unlit LEDs. The red "booked" pose is retired and not used.

The live signal in `pixel.py` is three pixels in two tiers: one inner pixel (14, 0) and an outer pair (13, −1) and (15, −1). The animations blink it as two steps, inner first and then outer.

## Files

| File | What it is | Size |
|---|---|---|
| `pixel_scoreboard_reveal.json` | App-launch reveal Lottie. 512×512, 30 fps, 45 frames (1.5 s), ink background included. An unlit LED board appears, the pin lights pixel by pixel in a top-down, left-to-right scan (3 pixels per frame, rows start 1.25 frames apart, one frame of 45 % warm-up for each pixel), the unlit LEDs fade, and the live signal blinks twice and stays on. The last frame matches the static mark. | 41,979 B |
| `pixel_live_pulse.json` | Looping "live" micro-animation. 512×512, 30 fps, 30 frames (1 s loop), transparent background, lime mark. The inner signal pixel is on from frames 0–17, the outer pair from frames 4–17, then both are off until the loop restarts. | 3,632 B |
| `pixel_scoreboard_static_dark.svg` / `_512.png` / `_1024.png` | Static fallback: lime mark with the live signal on ink. | 1.4 KB / 2.4 KB / 6.7 KB |
| `pixel_scoreboard_static_bone.svg` / `_512.png` / `_1024.png` | Static fallback on bone: ink mark and ink signal. Lime on bone is too low in contrast, so this follows the D3 system sheet's light treatment. | 1.4 KB / 2.4 KB / 6.7 KB |
| `pixel_scoreboard_reveal_preview.gif` | GIF preview of the reveal: 360 px, last frame held for 1 s, loops. For decks and review only, not for the app. | 20 KB |
| `test_renders/contact_sheet_modern.png` | 8 reveal frames and 4 pulse frames from the modern profile. | |
| `test_renders/contact_sheet_lowend_android.png` | The same frames from the emulated low-end Android profile. | |
| `test_renders/lowend_android_f*.png` | Raw 480 px canvas frames exactly as the emulated WebView drew them. | |

Sources, all in `ARENA_Brand/tools/`:

- `r2_motion.py` writes both Lottie files and the static fallbacks. Every Lottie object in them is written by hand; no After Effects export is involved.
- `r2_motion_test.js` is the Playwright test harness.
- `r2_motion_sheets.py` makes the contact sheets and the GIF.

To rebuild: run `python3 r2_motion.py`, then `node r2_motion_test.js <lottie_canvas.min.js> <outdir>`, then `python3 r2_motion_sheets.py <outdir>`.

## Constraints used (for old Android)

These rules come from the Round 2 brief. The generator checks the layer count and file sizes, and I checked every other rule against the files after export.

- **Format:** Bodymovin schema `v 5.7.4`.
- **Layers:** shape layers (`ty 4`) only, 19 in the reveal (limit ≤ 40) and 2 in the pulse. Each pin row is one layer, and pixels that light on the same frame share one group.
- **Shape items:** only `rc` (rectangle), `fl` (solid fill) and `tr` (group transform).
- **Not used anywhere:** masks, mattes, effects, expressions, blur, trim paths, gradients, strokes, images, text and precomps.
- **Animation:** opacity only, as hold (step) keyframes, so no easing curves are interpolated. Position is static.
- **Pixel grid:** each scoreboard pixel is 26 px at 512. Every rectangle centre and size is an integer (221 rectangles in the reveal, 25 in the pulse). Cell edges also land on whole device pixels at DPR 1, 1.5, 2 and 3 when the comp is drawn at 512.
- **Seam fix:** when a WebView scales the comp to a fractional size, rectangles in separate groups that only touch edge to edge show hairline seams. The first low-end render, at 320 css px and 1.5×, showed them. Each lit rectangle now overlaps its already-lit neighbour above and to the left by 2 px. The scan lights cells top-down and left to right, so the overlap always falls on lime that is already lit. It cannot be seen and the outline does not grow. After the fix, an automatic check found 0 one-pixel seams in the low-end frames.
- **File size:** reveal 41,979 B (limit ≤ 60 KB), pulse 3,632 B (limit ≤ 10 KB).

## Test method

- **Player and browser:** lottie-web 5.12.2, `lottie_canvas.min.js`, using the **canvas** renderer. It ran in Playwright Chromium 157, headless.
- **Profile (a), modern:** 800×800 viewport at DPR 2, with the animation drawn at 512 css px and no CPU throttling.
- **Profile (b), emulated low-end Android:**
  - 360×640 viewport at DPR 1.5, mobile and touch on.
  - User agent of an Android 8.1 Samsung Galaxy J7 (SM-J710F) WebView, Chrome 69.
  - CPU throttled ×6 through CDP `Emulation.setCPUThrottlingRate`.
  - Animation drawn at 320 css px (480 device px).
- **Measured for each profile:**
  - Load time, from `loadAnimation` to `DOMLoaded`.
  - Draw time per frame: synchronous `goToAndStop` over all 45 frames, 3 passes.
  - Three real-time playbacks, recording every requestAnimationFrame interval. A "dropped" frame is any gap over 50 ms, which misses a 30 fps slot.
  - The number of distinct animation frames drawn.

| | Modern | Emulated low-end Android |
|---|---|---|
| Load (reveal) | 22.8 ms | 114.9 ms |
| Draw time per frame: median / p95 / max | 0.4 / 0.8 / 1.1 ms | 2.3 / 4.0 / 7.6 ms |
| Playback wall time, 3 runs | 1475 / 1480 / 1496 ms | 1479 / 1489 / 1493 ms |
| Gaps > 50 ms (dropped) | 0 / 0 / 0 | 0 / 0 / 0 |
| Distinct frames drawn | 45 / 45 / 45 | 45 / 45 / 45 |
| Pulse load | 4.3 ms | 19.3 ms |
| Visual check | clean: square edges, no seams | clean after the seam fix |

Even under ×6 throttling, the slowest frame took 7.6 ms to draw, well inside the 33 ms budget a 30 fps frame has.

**What this is not:**

- This is an **emulated profile, not a physical-device test**. CPU throttling slows JavaScript and layout, but the GPU, the compositor, memory pressure, thermal throttling and the old WebView's own Chromium build stay those of a modern desktop Chromium. The user-agent string changes no rendering behaviour.
- Headless Chromium drives requestAnimationFrame at a steady 60 Hz, so the frame-gap numbers show that the animation's own cost fits the budget. They do not prove a real old Samsung keeps a steady cadence.
- Before release, run the reveal once on a real low-RAM Android 8/9 device, for example a Galaxy J or A entry model, in both the WebView and the native lottie-android player.

## Recommendation: when to show the static fallback

Show `pixel_scoreboard_static_dark` (or the bone version on light screens) instead of the Lottie when any of these is true:

1. **Reduced motion is on.** On the web, that is `prefers-reduced-motion: reduce`. On Android, it is "Remove animations" or an animator duration scale of 0.
2. **The device is low-RAM.** On Android, that is `ActivityManager.isLowRamDevice()`, or about 2 GB of RAM or less. On the web, it is `navigator.deviceMemory <= 2`, where that is available.
3. **The Lottie fails to load or play.** That covers a `data_failed` or `error` event, a missing player, or no first frame within about 300 ms. Swap in the static image and never show a blank splash.

The reveal ends on the same artwork as the static file, so the swap does not change the mark. Use the live pulse only where the "live now" state is on screen. With reduced motion, show the static live mark with the signal on.
