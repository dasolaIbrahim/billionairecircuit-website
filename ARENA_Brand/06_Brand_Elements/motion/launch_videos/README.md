# ARENA product reels

Seven vertical videos for Instagram Reels and TikTok. Each one tells the same 26-second story about the product,
ARENA, the app for finding, booking, playing and sharing local sport in Lagos. Each video is branded with one logo
direction as if it were already ARENA's logo, so the team can see each one doing a real brand's job: app icon,
in-app header, notification, map pins, status badges, share card and end card.

1080 x 1920, 30 fps, 780 frames (26 s), with music and sound made in code.

## The story

| Time | Scene | What you see |
|---|---|---|
| 0–3 s | Game tonight? | A court at dusk. A notification: "Yaba Court is live. 8 playing, 2 slots left at 7 pm". |
| 3–8 s | Find a court near you | A phone rises with the app open on a map of Yaba. Branded pins drop in with their status badges, then Yaba Court's card opens. |
| 8–12 s | See who's playing | A grid of cards: who's at Yaba Court, 14 games on near you, and the rest of Lagos tonight (Surulere available, Lekki full, Ikoyi ask, Ajah closed). |
| 12–16 s | Book your slot | Pick 7 pm, tap Book (N3,000), the button turns to Booked and a "You're in" toast drops. |
| 16–20 s | Then go play | The court, live with 10 playing; the score ticks to 4–3. |
| 20–23 s | Share the game | A full-time card in the brand (4–3, Bibs win at Yaba Court) with friends gathering round. Invite friends, Share. |
| 23–26 s | End card | The lockup, "Find a game near you", Get the app, Launching in Lagos, the direction's name and "Designed by Prodoktiv". |

All six statuses (live, available, booked, full, ask, closed) show up in the interface as badges and pills.

| Video | Direction | What changes |
|---|---|---|
| arena-d1 | Court Lines | The A tile, the ARENA wordmark with the lit lane line |
| arena-d2 | Match Day (2.2) | The two-storey a tile, the lowercase wordmark with the green full stop |
| arena-d3 | Pixel Scoreboard | The pixel pin on black; status shows as the pin's face instead of a badge |
| arena-d4 | Live Pin (stadium head) | The sport pins on the map, with the badge where the pin's live light sits |
| arena-d5 | Convergence Crest | The bracket tile and lockup |
| arena-d6 | Pin in the A | The A-with-pin tile and lockup |
| arena-d7 | Centre Light (7.1) | The centre-circle tile and lockup |

## Files

For each video, in `out/arena-dN/`:

- `master.mp4`: the final, 1080 x 1920, H.264 with AAC sound
- `thumbnail.png`: the end card
- `contact.png`: every 10th frame on one sheet
- `review.mp4` and `stills/` are half-size working files, not for posting

## Look

- Display: Archivo at width 125, weight 800, in capitals. Interface and supporting text: Inter Tight. Both load
  from `public/fonts` (SIL Open Font License; the licences are next to the fonts).
- Colour: night green, black, chalk and mint grounds, live green as the one accent. Pixel Scoreboard keeps its
  #B8FF2C. Amber, grey and red appear only inside status badges.
- Layout follows the apple-taste playbook (one accent, 8 px grid, soft large corners, faint shadows, one focal point
  per scene) and the unslop checklist (no gradients, glows or emoji, interface weights 400 to 600, plain copy).
- Safe zone: headlines start at y 304, nothing that matters sits below y 1540 or within 60 px of the sides.

## Photos

Only CC0 photos are used:

| File | Photo | By | Licence |
|---|---|---|---|
| `public/arena/court-dusk.jpg` | Basketball Court | Nick Jio | CC0 1.0, stocksnap.io/photo/basketball-court-BTIEX3RTYY |
| `public/arena/photos/court-day.jpg` | Basketball Court | Matt Moloney | CC0 1.0, stocksnap.io/photo/basketball-court-RB6GR12UAK |

The brief asked for photos of young Nigerian and African players. None are in yet: the Openverse search was
rate-limited for about three hours and the other photo hosts are blocked from this machine. The photo slots are
`court-dusk.jpg` (hook and the who's-playing card) and `photos/court-day.jpg` (map card, booking header and the play
scene); replace those files with CC0 photos of people and re-render.

## Checks

Checked by measurement, as the make-motion skill asks: frame jumps and motion energy on the master, and the sound
checks (loudness -14 LUFS, true peak, limiter under 4 dB, beat and key). Results are at the end of this file. Nobody
has listened to the sound yet; it was checked by numbers only. The look checks were done by the agent that built
the videos, against apple-look.md's checklist and unslop's, not by a separate reviewer.

## Re-render

```
npm install
export NODE_USE_ENV_PROXY=1
npm run typecheck
REVIEW_SCALE=0.5 npm run stills arena-d1     # quick stills
REVIEW_SCALE=0.5 npm run review arena-d1     # quick silent cut
npm run audio src/arena-d1 && npm run audio:check src/arena-d1
npm run master arena-d1                      # final MP4 and thumbnail
npm run jumps arena-d1 -- --file out/arena-d1/master.mp4
npm run energy arena-d1 -- --file out/arena-d1/master.mp4
npm run audio:check src/arena-d1 -- --mp4 out/arena-d1/master.mp4
```

Code: `src/product/` (timing, the scenes, the sound map), `src/explainer/` (shared caption, tile and badge parts
and the earlier logo explainer), `src/arena/parts.tsx` and `src/arena/marks.json` (the marks, made by
`python3 -I tools/extract_marks.py` from the R2 builds).

Remotion is free for individuals and companies of up to three people. A larger company needs a company licence to
render with it.

## Check results

Measured on each `master.mp4` (sound levels on the MP4 itself).

| Video | Length | Jumps | Motion | Sound | Result |
|---|---|---|---|---|---|
| arena-d1 | 26.0 s | 0 | 71% of frames, 2.68% of pixels, no dead second | -14.0 LUFS, -2.5 dBTP, limiter 3.3 dB | pass |
| arena-d2 | 26.0 s | 0 | 74% of frames, 2.75% of pixels, no dead second | -14.0 LUFS, -2.5 dBTP, limiter 3.3 dB | pass |
| arena-d3 | 26.0 s | 0 | 69% of frames, 2.72% of pixels, no dead second | -14.0 LUFS, -2.5 dBTP, limiter 3.3 dB | pass |
| arena-d4 | 26.0 s | 0 | 70% of frames, 2.64% of pixels, no dead second | -14.0 LUFS, -2.5 dBTP, limiter 3.3 dB | pass |
| arena-d5 | 26.0 s | 0 | 73% of frames, 2.74% of pixels, no dead second | -14.0 LUFS, -2.5 dBTP, limiter 3.3 dB | pass |
| arena-d6 | 26.0 s | 0 | 72% of frames, 2.69% of pixels, no dead second | -14.0 LUFS, -2.5 dBTP, limiter 3.3 dB | pass |
| arena-d7 | 26.0 s | 0 | 73% of frames, 2.75% of pixels, no dead second | -14.0 LUFS, -2.5 dBTP, limiter 3.3 dB | pass |
