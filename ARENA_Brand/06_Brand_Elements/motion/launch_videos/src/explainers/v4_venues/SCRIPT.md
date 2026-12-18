# Explainer 04: ARENA for venues

**Story in one sentence:** if you own a court that sits empty in the evening, list it on ARENA and players across
Lagos will find it and book it.

- **Who it's for:** court and venue owners in Lagos.
- **Format:** 1080 x 1920, 30 fps, 27.0 s (810 frames).
- **Composition:** `explainer-04-venues`, registered by its own root, `src/explainers/v4_venues/index.ts`.

## Look

This is the light variant: a magazine on Chalk.

- **Pages:** each scene is one page with the same layout.
  - A headline in Sora 800 capitals, at y 276. Text in Sora 400, UI labels in 600. Sora has no ₦, so the naira sign is Sora's N with two bars.
  - One big photo, mockup or card in a rounded frame from y 548.
  - Generous margins: 72 px sides, everything between y 300 and y 1490.
- **Transitions:** the pages change with a slow slide and a short dip through Chalk, not with cuts.
- **Photos:** each photo pushes in slowly inside a frame that stays still.
- **Colour:**
  - Signal is used once per page: the button, the live light, the "All booked" chip, the verified tick and the end card's call to action.
  - Night is used for the selected sports and the end card.
  - The status colours appear only on badges.
- **Pin:** the Live Pin mark comes from `src/arena/marks.json` (the D4 build) and nothing else. It is used for the map pins, the app icon and the lockup.

## Scenes

| Frames | Page | On screen | Voice (Kokoro am_puck) |
|---|---|---|---|
| 0–100 | Hook | "OWN A COURT?"; the deck line "Still empty at 8 pm?"; an empty court at dusk; four slots at 6, 7, 8 and 9 pm, each Open and "Empty"; "Surulere, 7:58 pm" | "Do you own a court? Still empty, at eight PM?" |
| 100–233 | List | "LIST YOUR COURT". A listing card: "Surulere Court" types in; three photos drop into empty slots; Football, Basketball and Padel switch on; "₦25,000 evenings from 6 pm"; "List my court" is pressed and turns to "Listed" | "List it on ARENA in minutes. Add photos, sports and prices." |
| 233–367 | Map | "GO LIVE ON THE MAP". A light map of Surulere, Yaba and Ebute Metta. Other courts fade up with their status badges, then your pin drops and its live light rings. Its card reads "Surulere Court · Live", with 7, 8 and 9 pm "open tonight" | "Your court shows on the map, with live slots players can see." |
| 367–500 | Book | "FILL YOUR EVENINGS". The night court, panning slowly, with "8 pm · 10 playing". The schedule fills: 6, 7, 8 and 9 pm turn Booked with players' faces ("Tobi + 9" and the others). The total counts from ₦0 to ₦100,000, then "All booked" | "Bookings come in. Seven, eight, nine PM, all booked." |
| 500–583 | Verified | "GET VERIFIED". The Verified Arena plaque on a gate. A listing card: "Surulere Court" with a Signal tick and "Verified Arena" | "Get verified, and put the sign on your gate." |
| 583–667 | Find | "PLAYERS FIND YOU". The billboard, the bus shelter at night and the app on a phone in hand | "Players all over Lagos can find you." |
| 667–810 | End | A Night panel; the ARENA lockup builds glyph by glyph, then "for venues", "List your court" (Signal) and "Launching in Lagos" | "ARENA for venues. Launching in Lagos." |

The script is 64 words. Each picture event lands on its word, as timed by whisper on the takes. The deck line lands
on "still". The photos land on "photos", the sports on "sports" and the price on "prices". The rows book on "Bookings
come in", "seven", "eight" and "nine". The badge lands on "verified". `timing.ts` holds every frame.

## Sound

The sound is in `audio/explainers/04/`:

- `score.py` makes the music cue and the effects.
- `vo.py` makes the Kokoro takes from `vo_lines.json`.
- `mix.py` writes `public/explainers/04/mix.wav`, which the composition plays.

The music:

- It is original amapiano, made in code at 108 BPM in D flat major (Dbmaj9, Bbm9, Gbmaj9, Ebm9 and Ab13sus).
- A two-beat pickup on the keys sits under the hook, and the groove comes in with the listing.
- The log drum is soft and the electric piano carries the cue. From the bookings, a small bell line in the pentatonic scale comes in.
- The last hit is the tonic chord at frame 767, and then it rings out.

There are seven effects, all in the key:

- the button press
- the pin landing
- four booking ticks, rising Db Eb F Ab
- a three-note chime on "verified"

Mix:

- The music ducks 9 dB under the voice.
- It is mastered to -14 LUFS with a -2.5 dBTP ceiling in the WAV.

```
python3 -I audio/explainers/04/vo.py       # takes (needs Kokoro in ~/.cache/kokoro)
python3 -I audio/explainers/04/score.py    # music.wav and sfx.wav
python3 -I audio/explainers/04/mix.py      # public/explainers/04/mix.wav and mix_report.json
npx remotion render src/explainers/v4_venues/index.ts explainer-04-venues out/arena-final/explainers/ARENA_explainer_04_venues.mp4 --concurrency=2 --crf=12 --x264-preset=slow --color-space=bt709 --audio-bitrate=320k
node --experimental-strip-types src/explainers/v4_venues/tools/stills.mjs   # review stills to out/arena-final/explainers/04/stills/
```

`audio/explainers/revoice.py --video 04` re-voices the same lines with another voice and runs `mix.py` over the same
music.

## Images

The mockups are ARENA's own application mockups (`08_Mockups/Final/applications`), copied to `public/explainers/04/`.
Credits for every image are in `public/explainers/04/credits.json`. The people come from `public/arena/people/` and
are framed with `src/product/photos.tsx`; `ball_team.jpg` is not used.
