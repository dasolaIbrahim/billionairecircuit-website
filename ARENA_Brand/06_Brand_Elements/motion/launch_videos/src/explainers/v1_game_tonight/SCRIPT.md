# Explainer 01: GAME TONIGHT?

1 of 4 in the ARENA explainer series. It is 26.0 s, 1080 x 1920 at 30 fps. The composition is `explainer-01-game-tonight`.

The art direction is cinematic night. Floodlit courts fill the frame with slow push-ins, and grain and a warm light
leak sit on top. UI cards float over the photos. Black and Night carry the frame. Signal shows up only on the live
light, the Join and Share buttons, your spot, and the friends who tap in.

The story: you find a game near you, see who's playing, join, play, and share the result.

## Scenes and voice-over

| Frames | Scene | On screen | Voice-over (Kokoro am_puck) |
|---|---|---|---|
| 0–96 | hook | Floodlit court. GAME TONIGHT? A notification: "Yaba Court is live" | "Want a game tonight? There's one on near you." (8) |
| 96–224 | find | Courts from above. Live pins drop on the beat. Yaba Court's card rises | "Open ARENA, and every live pin is a game going on right now." (98) |
| 224–352 | join | Night court, who's on, ten spots. Tap Join, your face takes a spot | "See who's on court and how many spots are left. Tap join to take one." (225; "tap" lands on the tap at 312) |
| 352–480 | play | The shot going up. The score ticks 9–9, 10–9 | "Then go and play. It's first to eleven, and the winner stays on." (372) |
| 480–544 | final | Fog court. 11–9, saved, Share | "When the game's done, share the result." (494) |
| 544–672 | share | The result as a story on a phone in hand. Tobi, Seun and Kemi tap in | "Your friends can tap in for the next one." (564) |
| 672–780 | end | The ARENA lockup with its live light. "Find a game tonight", Get the app, 1 of 4 | "Find a game tonight on ARENA." (684) |

The script is 72 words in seven lines of full sentences, the start frame of each in brackets, at least 20 frames apart
(as in explainer 04, whose voice reads as less synthetic than short fragments do). The voice lines are set in
`audio/explainers/01/vo_lines.json`; the mix is `audio/explainers/01/mix.py`, explainer 04's mix with an 11 dB duck.

## Build

```
python3 src/explainers/v1_game_tonight/prepare.py       # copies the scene photos into public/explainers/01/ and makes the grain
python3 -I audio/explainers/01/music.py                 # the cue and the effects (A minor, 112.5 BPM)
python3 audio/explainers/revoice.py --video 01 --voice kokoro:am_puck --whisper --no-mux   # runs audio/explainers/01/mix.py
npx remotion render src/explainers/v1_game_tonight/index.ts explainer-01-game-tonight \
  out/arena-final/explainers/ARENA_explainer_01_game_tonight.mp4 --concurrency=2
node --experimental-strip-types src/explainers/v1_game_tonight/render.mjs sheets out/arena-final/explainers/ARENA_explainer_01_game_tonight.mp4
```

Every frame comes from `timing.ts`, and so does every cue in `music.py`.

## Credits

All photos are under the Unsplash License.

- Scenes, from `08_Mockups/Final/scenes`:
  - court_floodlight: MChe Lee
  - courts_above: Avi Waxman
  - court_fog: lesha tuman
  - court_empty: Kellen Riggin
- The phone in hand, `phone_story`: Mediamodifier.
- People:
  - hoop_shot, hoop_night, hoop_hold: Ben Iwara
  - hoop_dribble: Eze Joseph
  - phone_smile: Abraham George
  - phone_wall: Emmanuel Ikwuegbu
- Type: Sora, SIL OFL: display at 800 in capitals, text at 400, labels at 600.
- Voice: Kokoro-82M (Apache-2.0), voice am_puck.
- Music and effects: made in code in `audio/explainers/01/music.py`, using the instruments from `audio/reel/score.py`.
