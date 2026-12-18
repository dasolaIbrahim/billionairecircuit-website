# ARENA product reels

ARENA's final brand is the Live Pin direction (D4, option 4.2: the stadium-head pin with a pitch inside). The
videos here are two vertical reels for Instagram Reels and TikTok and a 12 s launch film for X. The reels tell the
product story with real people, a voice-over, original music and sound effects. ARENA is the app for finding, booking, playing and sharing local
sport in Lagos.

## Final videos

| File | What it is | Length |
|---|---|---|
| `out/arena-final/ARENA_explainer_livepin.mp4` | The product explainer, the hero. A copy of `out/arena-final/master.mp4` | 26.0 s |
| `out/arena-final/ARENA_explainer_livepin_15s.mp4` | The 15 s cut-down, with its own voice-over and music edit. A copy of `out/arena-final-15/master.mp4` | 15.0 s |
| `out/arena-final/ARENA_launch_livepin_x.mp4` | The launch film for X, 1350 x 1080 at 60 fps, with music and effects and no voice. A copy of `out/arena-launch/x.mp4`; the 2700 x 2160 master is `out/arena-launch/master.mp4` | 12.0 s |

The two reels are 1080 x 1920, 30 fps, H.264 (CRF 10) with AAC sound at 320 kb/s, mastered to -14 LUFS.

Next to each master, in `out/arena-final/` and `out/arena-final-15/`:

- `thumbnail.png`: the end card.
- `strip.png`: one frame a second.
- `contact.png`: every 10th frame.
- `stills/`: the review stills named in the timing file.
- `photos.png` (hero only): the four photo beats at full size, for checking crops.

The MP4s are not in git (see `.gitignore`). Re-render them with the commands under [Re-render](#re-render).

The Remotion compositions are `arena-final` (the hero), `arena-final-15` (the cut-down) and `arena-launch` (the
launch film). The two reels are built from the same scene code in `src/product/video.tsx`, with
`src/product/timing.ts` or `timing15.ts` setting the clock.

## The story

The hero video is 26 s long, at 112.5 BPM (16 frames a beat). Every cut lands on a bar line.

| Time | Scene | What you see | Voice |
|---|---|---|---|
| 0–3.2 s | Game tonight? | A full-bleed night-court photo, pushing in slowly. Notification: "Yaba Court is live. 8 playing, 2 slots left at 7 pm" | "Want a game tonight? There's one near you." |
| 3.2–7.5 s | Find a court near you | A phone rises with a map of Yaba. Live Pin markers drop in with their status badges, then Yaba Court's card opens | "Open ARENA and find a court close by, right there on the map." |
| 7.5–11.7 s | See who's playing | Yaba Court with photo avatars, a player card ("Live · on court"), 14 games near you, and the rest of Lagos tonight (available, full, ask, closed) | "See who's already playing, and how many slots are left." |
| 11.7–16 s | Book your slot | Pick 7 pm, tap "Book 7 pm · ₦3,000". The button turns to "Booked for 7 pm" and a "You're in" toast drops | "Book the seven PM slot for three thousand naira, and you're in." |
| 16–19.2 s | Then go play | A full-bleed action photo with "Live · 10 playing". Bibs v Skins goes from 3–3 to 4–3 | "Now go and play, and the winner stays on." |
| 19.2–22.4 s | Share the game | A phone photo. The share card reads "Final 7–5, Bibs win at Yaba Court", and friends join | "Then drop the score in the group chat." |
| 22.4–26 s | End card | The ARENA lockup, "Find a game near you", "Get the app", "Launching in Lagos" | "ARENA is launching in Lagos." |

The 15 s cut runs hook, find, book, play and end (0–2.1, 2.1–5.3, 5.3–9.6, 9.6–11.7 and 11.7–15 s). It has four
lines: "Want a game tonight? There's one near you.", "Open ARENA and find a court close by.", "Book the seven PM slot
for three thousand naira, and you're in." and "ARENA is launching in Lagos." That is 33 words. The play beat has no
voice: the crowd and "Then go play" on screen carry it.

Every line is a whole spoken sentence, at least 20 frames (0.67 s) from the next, as in explainer 04. Kokoro reads a
full sentence with a natural rise and fall; the clipped fragments the reels had before ("You're in.", "Winner stays
on.") came out flat and sounded synthetic.

## The launch film (12 s, for X)

`arena-launch` is the earlier 12 s launch film (`src/arena/`, `SCRIPT.md` there), now rebuilt in Live Pin only. It
runs at 120 BPM, 30 frames a beat at 60 fps.

| Time | Scene | What you see |
|---|---|---|
| 0–3 s | Hook | The floodlit court photo from the reel. "You want a game tonight", then "There's one on near you". A Yaba Court card counts up from 5 to 8 playing |
| 3–7 s | Mark | A city map zooms in. The pin drops into a court, the court lights, and the live light switches on at the pin's shoulder on the drop. Then the mark shrinks into its app icon |
| 7–10 s | App | "Games near you" lists five venues, one per status. "Book 7 pm" is pressed and the row turns to Booked |
| 10–12 s | End card | The lockup builds with the live light pulsing. "Find a game near you", "Get the app", "Launching in Lagos" |

Its sound comes from the JavaScript pipeline (`npm run audio src/arena-launch`). It is the launch track in F major
with Live Pin's effects: a card ping, count ticks, the pin landing, a chime on the light, row flips, the press and a
"booked" ping. There is no voice; the captions carry it. The `final` option of `makeVideo` in `src/arena/video.tsx`
swaps in the people photo and the product end card. The archived per-direction films keep their own end card.

## Live Pin in the videos

- The pin comes from the D4 build files and nowhere else. These are
  `ARENA_Brand/04_Directions/R2/builds/D4_LivePin_4.2/build/` (`mark.svg`, `mark-colour.svg`, `lockup*.svg`),
  read into `src/arena/marks.json` by `python3 -I tools/extract_marks.py`. The app icon, header, notification and
  map markers use the mark, and the end card and share card use the lockup.
- On the map, each marker is the mark in chalk with its status badge where the live light sits. On light cards it
  sits on a night-green tile.
- Status colours appear only on badges. Amber, grey and red never fill a pin, a card or type.
- The live dot is LIVE green, #22E27A.
- The end card shows the brand only. The "Direction N, designed by Prodoktiv" line from the comparison round is gone.

## Look

- Sora is the only typeface. Display type is Sora 800 in capitals. Text is Sora 400, with 600 for labels. It loads
  from `public/fonts/Sora.ttf` under the SIL Open Font License, and the licence sits next to the font.
- Colours are black #0A0B0A, night #0F3B2B, pitch #1F9D63, live #22E27A and chalk #F3F1EA, with a mint ground.
  Live green is the one accent.
- Everything that matters sits between y 260 and y 1540 and at least 60 px in from the sides, clear of the Reels and
  TikTok overlays.

## Photos

Every photo has a face box in `src/product/photos.tsx`. Crops are framed from that box (`PhotoFrame`, `Face`), not
from the centre of the image. Each photo gets a subtle grade (contrast 1.06, saturation 0.9) and a night-green tint
in its deepest shadows only. The legibility gradients over people are neutral black, so skin never goes green. This
was measured on the face boxes. For the hook face, green-to-red was 0.676 in the source and 0.678 in the render. For
the share face it was 0.511 in the source and 0.524 in the render.

Where they are used:

- Hook: `hoop_night`, full bleed, pushing in from 1.0 to 1.1.
- Who's playing: avatars from six photos, plus `hoop_dribble` on the player card.
- Booking header: `hoop_night`.
- Play: `hoop_shot`, full bleed, pushing in from 1.02 to 1.14.
- Share: `phone_smile`.

All photos are from Unsplash, under the Unsplash License, and are stored in `public/arena/people/` (also listed in
`credits.json`):

| File | Photographer | Source |
|---|---|---|
| `hoop_night.jpg` | Ben Iwara | https://unsplash.com/photos/ouzPgajQlKs |
| `hoop_shot.jpg` | Ben Iwara | https://unsplash.com/photos/ORHfedxlbA4 |
| `hoop_hold.jpg` | Ben Iwara | https://unsplash.com/photos/vy0mMMlrlQo |
| `hoop_dribble.jpg` | Eze Joseph | https://unsplash.com/photos/Hs8Pzy36qic |
| `ball_beach.jpg` | Yannaty Kouyate | https://unsplash.com/photos/unPrQUcWfI4 |
| `ball_team.jpg` | Dwayne Joe | https://unsplash.com/photos/qgtcsVWTokQ |
| `ball_head.jpg` | Nasiru Othman | https://unsplash.com/photos/JUGLJ0jcCYk |
| `phone_wall.jpg` | Emmanuel Ikwuegbu | https://unsplash.com/photos/81fRHbVliQI |
| `phone_smile.jpg` | Abraham George | https://unsplash.com/photos/0Ftgn7-a4dc |

The photos are of basketball, so the copy says basketball and the match card reads "first to 7".

## Voice-over

The voice-over is made with Kokoro TTS (kokoro-onnx 0.6.1, model v1.0) by `audio/vo/make_vo.py`, in US English.
The model files are not in git. Set them up once:

```
pip install kokoro-onnx soundfile librosa
mkdir -p ~/.cache/kokoro && cd ~/.cache/kokoro
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

The voice is `am_puck`, a male US voice, at speed 1.0 on every line. "Naira" is given as phonemes (nˈaɪɹə), because Kokoro's default says "nerra".

The voice was chosen by measurement: `python3 audio/vo/make_vo.py --try ...` renders the script in each voice.

| Voice | Pitch span | Pace | Dynamics | Warmth (low-mid over presence) | Score |
|---|---|---|---|---|---|
| am_puck | 8.2 st | 3.81 words/s | 5.6 dB | 15.2 dB | 1.90 |
| am_fenrir | 11.8 st | 3.58 words/s | 5.9 dB | 12.0 dB | 1.34 |
| af_heart | 7.3 st | | | 13.5 dB | 0.26 |
| am_michael | | | | | -1.01 |
| bf_emma | | | | | -2.50 |

Puck scored warmest and quickest. Fenrir has the widest pitch range and is the alternative if Puck sounds too
smooth. Kokoro v1.0 has no Nigerian or West African English voice.

**Nobody has listened to these takes.** A person should listen before anything is posted.

### Nigerian voices (tried, not used)

The user asked for Nigerian voices, and for the current voice to stay if none sounds right. `audio/vo/make_vo_ng.py`
tries YarnGPT2, Saheed Azeez's Nigerian-accented English text-to-speech model
([saheedniyi/YarnGPT2](https://huggingface.co/saheedniyi/YarnGPT2), Apache-2.0; code
[saheedniyi02/yarngpt](https://github.com/saheedniyi02/yarngpt), MIT). Its audio is decoded by WavTokenizer
([jishengpeng/WavTokenizer](https://github.com/jishengpeng/WavTokenizer), MIT; checkpoint
`wavtokenizer_large_speech_320_24k.ckpt`) through OuteTTS 0.2.3. The setup is in the script's docstring. It runs in its
own venv in `~/.cache/yarngpt`, and the models stay out of git. `audio/explainers/revoice.py --voice yarngpt:<voice>`
calls its `synthesize(text, voice)`.

```
python3 audio/vo/make_vo_ng.py --samples --judge --reel   # all 12 voices, the word checks, the reel
```

It writes `out/arena-final/voices_ng/` (not in git): `ARENA_nigerian_voice_samples.mp4` (each voice after a short
silence, its name on a Black card), one WAV per voice, `lines/<voice>_<line>.wav` and `report.json`. Every voice reads
"Game tonight? There's one near you. / Book your slot. Seven PM, three thousand naira. / Pull in four teams from
Ikeja, Surulere, Yaba and Lekki." (25 words). The settings are the model card's: temperature 0.1 and repetition
penalty 1.1, which transformers runs greedily, so each take is the same every run. "PM" is spelt as the letters. Each
voice was made once line by line and once as one take cut at the model's word boundaries, and the better of the two
was kept.

The check: Whisper base (`openai/whisper-base`) transcribes each sample. Whisper large-v3-turbo gives a second
opinion, so that Whisper base's trouble with the accent isn't mistaken for a garbled take.

| Voice | Whisper base | large-v3-turbo | Words/s | Pitch span | Clipping |
|---|---|---|---|---|---|
| idera (f) | 50% | 42% | 3.5 | 3.3 st | none |
| jude (m) | 38% | 54% | 3.9 | 2.8 st | none |
| chinenye (f) | 25% | 38% | 3.5 | 3.1 st | none |
| emma (m) | 21% | 50% | 4.3 | 2.0 st | none |
| joke, remi (f), onye, tayo (m) | 21% / 21% / 21% / 17% | 21–38% | 4.0–4.6 | | none |
| umar, osagie (m), zainab (f) | 12–17% | 12–17% | 4.3–4.8 | | none |
| regina (f) | 4% | 0% | 4.5 | | clips (+0.8 dBFS) |

**No voice came out clean.** On short ad lines YarnGPT2 rushes, at 4–7 words a second. Every voice loses "game
tonight", "PM" and "three thousand naira", and none says Ikeja, Surulere or Lekki so that either recogniser can hear
them. The setup is not the cause: the model card's own example ("The election was won by businessman and
politician, Moshood Abiola…", zainab) comes out at the same length as the author's published clip and is heard at
least as well. So, as the user asked, the reels keep the Kokoro voice below. The reel is there to confirm this by
ear. Nobody has listened to it yet.

Hero script, 65 words:

> Want a game tonight? There's one near you. / Open ARENA and find a court close by, right there on the map. / See
> who's already playing, and how many slots are left. / Book the seven PM slot for three thousand naira, and you're
> in. / Now go and play, and the winner stays on. / Then drop the score in the group chat. / ARENA is launching in
> Lagos.

## Music and sound

`audio/reel/score.py` makes everything from sines and noise, with no samples:

- The music is an original amapiano groove at 112.5 BPM in F major (Fmaj9, Dm9, Gm9, C13).
  - A two-beat pickup comes in under "Want a game tonight?".
  - The drop lands on the map with a four-on-the-floor kick, a pitched log drum that slides, claps on 2 and 4, swung
    shaker sixteenths, open hats, congas and electric-piano stabs.
  - From the booking on, the log drum gets busier and a pad comes in.
  - On the end card the groove gates out two sixteenths early. It finishes on a hit on the tonic that rings out.
- The effects sit on picture events:
  - a whoosh into each cut
  - a notification ping
  - pin plops in the music's scale
  - a sheet swipe
  - card and button taps
  - a three-note "booked" chime
  - a crowd swell with two whistles on the goal
  - pops as friends join
- The mix:
  - The music sits at -25 LUFS before the master, held in lightly (2:1), and ducks 9 dB under every line, as do the
    whooshes, the crowd and the swipe. The taps, pins, chimes and pops stay on top but dip 5 dB under a line.
  - Each line is levelled to -16 LUFS. That puts the voice as far over the bed as in explainer 04: a median of 21 dB
    or more in the speech band, and no line under 16 dB.
  - Everything is mastered with one gain curve to -14 LUFS with a -2.5 dBTP ceiling, then split back into the
    files Remotion plays.

To regenerate the sound:

```
python3 audio/vo/make_vo.py                      # the voice lines (needs Kokoro)
python3 -I audio/reel/score.py                   # hero: public/arena/sound/hero/, src/product/sound.json
python3 -I audio/reel/score.py --cut 15          # 15 s: public/arena/sound/15/, src/product/sound-15.json
python3 -I audio/reel/check.py [--cut 15]        # the checks below; exits 1 on any failure
python3 -I audio/reel/check.py --mp4 out/arena-final/master.mp4 out/arena-final-15/master.mp4
```

## Checks

The checks were made by measurement only. Nobody listened.

| Check | Hero (26 s) | 15 s cut | Target |
|---|---|---|---|
| Loudness in the MP4 (ffmpeg ebur128) | -14.0 LUFS, LRA 2.7 LU | -14.0 LUFS, LRA 4.6 LU | -14 ± 0.5 |
| True peak in the MP4 (ebur128) | -2.2 dBTP | -2.3 dBTP | ≤ -1 dBTP |
| Loudness and true peak of the mix (PCM) | -14.02 LUFS, -2.50 dBTP | -14.02 LUFS, -2.50 dBTP | |
| Limiter gain reduction | 1.1 dB | 1.4 dB | < 4 dB |
| Clipped samples | 0 | 0 | 0 |
| Voice over music and effects, 300 Hz–4 kHz, per line | lowest 19.9 dB, median 21.6 dB | lowest 19.6 dB, median 22.0 dB | median ≥ 21, lowest ≥ 16 dB (explainer 04: 21.3 and 16.5) |
| Voice over music, worst 50 ms moments (10th percentile) | 11.5 dB | 11.5 dB | ≥ 6 dB |
| Duck depth | -9.0 dB on the curve, 9.6 dB measured | -9.0 dB on the curve, 9.4 dB measured | -8 to -10 dB |
| Voice lines | 7 sentences, smallest gap 22 frames, the last ends 16 frames before the button | 4 sentences, smallest gap 21 frames, the last ends 16 frames before the button | gaps ≥ 20 frames |
| Kicks on the beat grid | worst 0.6 ms over 40 kicks | worst 0.6 ms over 20 kicks | ≤ 4 ms |
| Ending | hit 22.5 dB over the break, tail -104 dBFS | hit 23.3 dB, tail -83 dBFS | ≥ 10 dB, < -50 dBFS |
| Frame jumps (master) | 0 unplanned, 6 planned cuts | 0 unplanned, 4 planned cuts | 0 |
| Motion (master) | 83% of frames, 2.53% of pixels, no still second | 82% of frames, 2.99% of pixels, no still second | ≥ 40%, ≥ 1% |
| Streams (ffprobe) | H.264 1080x1920 30 fps and AAC 48 kHz stereo, 26.0 s | the same, 15.0 s | |

The launch film was checked with `audio:check` and on the X cut.

- Sound: -14.0 LUFS and -2.6 dBTP in the MP4. The limiter works up to 3.85 dB. Kicks land within 2.8 ms of the grid
  and every effect is in F major.
- Picture: no unplanned jumps (3 planned cuts). Motion shows in 64% of frames, with 1.99% of pixels moving in the
  median frame.
- The hook and the end card are marked as quiet scenes.

In the reels, the energy check marks three scenes as quiet: the two slow photo push-ins (0.7–0.8% of pixels move, but in every
frame) and the end card, which holds after it lands.

## Re-render

```
npm install
export NODE_USE_ENV_PROXY=1
npm run typecheck
npm run stills arena-final                     # review stills to out/arena-final/stills/
npm run master arena-final                     # the hero MP4 with sound, and its thumbnail
npm run master arena-final-15                  # the 15 s cut
cp out/arena-final/master.mp4 out/arena-final/ARENA_explainer_livepin.mp4
cp out/arena-final-15/master.mp4 out/arena-final/ARENA_explainer_livepin_15s.mp4
npm run jumps arena-final -- --file out/arena-final/master.mp4
npm run energy arena-final -- --file out/arena-final/master.mp4
npm run audio src/arena-launch && npm run audio:check src/arena-launch   # the launch film's sound
npm run master arena-launch && npm run x arena-launch                     # its 2700x2160 master and 1350x1080 X cut
cp out/arena-launch/x.mp4 out/arena-final/ARENA_launch_livepin_x.mp4
```

Where the code lives:

- `src/product/`: timing, scenes, photos and the sound manifests.
- `src/explainer/` and `src/arena/parts.tsx`: shared caption, tile and badge parts.
- `src/arena/marks.json`: the marks.
- `src/kit/`: whips, blur and the theme.

Remotion is free for individuals and companies of up to three people. A larger company needs a company licence to
render with it.

## Explainer series (four videos, `out/arena-final/explainers/`)

Each video has its own folder and Remotion entry point under `src/explainers/`. Its sound lives in
`audio/explainers/<NN>/`.

| # | File | Direction | Length |
|---|---|---|---|
| 01 | `ARENA_explainer_01_game_tonight.mp4` | GAME TONIGHT?: cinematic night. Find a game, see who's on, join, play, share. See `src/explainers/v1_game_tonight/SCRIPT.md` | 26.0 s |

### Re-voicing an explainer: `audio/explainers/revoice.py`

```
python3 audio/explainers/revoice.py --video 01 --voice kokoro:am_puck [--whisper] [--no-mux] [--lines l2,l5]
python3 audio/explainers/revoice.py --video 01 --voice yarngpt:<voice> --out-tag ng   # writes ..._ng.mp4 next to the master
python3 audio/explainers/revoice.py --video 01 --mix-only
```

The script works in four steps:

1. It reads `audio/explainers/<NN>/vo_lines.json` and voices every line.
2. It fits each take within its `max_frames`, with atempo up to 1.08x. Anything still over is a warning.
3. It mixes the takes with the video's `music.wav`, `sfx.wav` and `sfx_duck.wav`:
   - The music ducks 9 dB under the voice, and each voice line is set to -16 LUFS.
   - The mix is mastered to -14 LUFS under a -2.5 dBTP file ceiling.
   - If the video has its own `mix.py`, that runs instead.
4. It writes `public/explainers/<NN>/mix.wav` and swaps the sound in the rendered MP4 without re-rendering.

With `--whisper`, Whisper base listens to every line. It loads openai-whisper if `~/.cache/whisper/base.pt` is there;
otherwise it uses `openai/whisper-base` through transformers. The report goes to `whisper.json` and the numbers to
`mix_report.json`.

`yarngpt:` calls `synthesize(text, voice)` in `audio/vo/make_vo_ng.py`, or `$YARNGPT_CMD`.

## Archived: the seven-direction round

Before the brand was chosen, the same story was branded once per logo direction so the team could compare them:
`arena-d1` Court Lines, `arena-d2` Match Day, `arena-d3` Pixel Scoreboard, `arena-d4` Live Pin, `arena-d5`
Convergence Crest, `arena-d6` Pin in the A, `arena-d7` Centre Light. **That round is archived.** Live Pin is the
brand, and only `arena-final` and `arena-final-15` are deliverables.

Nothing was deleted:

- The `arena-d1` … `arena-d7` compositions are still registered, so they open in Remotion Studio. They now use the
  new timing and sound, but they are not rendered any more.
- `src/arena-dN/` keeps their timing and `audio/cues.mjs`.
- `public/arena-dN/` keeps their old music and effects.
- `out/arena-dN/` keeps their thumbnails and contact sheets from that round. Those used the earlier 120 BPM cut
  with CC0 court photos and no voice.
- The JavaScript audio pipeline that made them (`audio/render.mjs`, `synth.js`, `check.mjs`) is still there.
- The logo explainer (`src/explainer/`, one 26 s film per direction on how its mark is built) is also from that
  round. It is not registered as a composition. Its Live Pin version still draws sport-glyph pins on the map, which
  the final rules do not allow, so it has not been rebuilt.
- The 12 s launch film's per-direction versions are archived too. Only the Live Pin version (`arena-launch`) is
  registered.
