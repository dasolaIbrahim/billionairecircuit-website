# ARENA launch videos: one script, seven marks

12 s each (720 frames at 60 fps), 1350x1080, 120 BPM (30 frames a beat). Compositions `arena-d1` … `arena-d7`.
The story, captions, app screen, music and clock are identical in all seven; only the mark, its colours and its
signature move change, so the founding team compares like with like.

**One sentence:** There's a game on near you tonight, and ARENA is how you find it and get in.

## Pitch roast (what was decided)

- Stranger test: opens on a court at dusk (palms, CC0 photo graded to the brand greens) with a live card: "Yaba
  Court, Live now, 5 playing". A stranger gets "a game is on near me" in the first second, muted.
- Hooks considered: (a) situation, "You want a game tonight"; (b) before/after, an empty court at 6, full at 7;
  (c) a number, "12 games on in Lagos right now". Picked (a): it's the viewer's own evening, and the count on the
  card carries the number anyway.
- Signature move: each direction's mark builds from its own idea (table below), and the beat drops on the frame its
  live light lands.
- Cut: tournaments, venue owners and sharing (each would be a second story); a separate wordmark scene (the end card
  shows the lockup once).
- Layers: live ring pulsing on the beat, a count that rolls up on the beat, the mark shrinking into its own app icon
  (scale change), the opening returning changed (you wanted a game, now "You're in at 7 pm").

## Scenes

| Frames | Beats | Scene | What happens |
|-|-|-|-|
| 0-180 | 0-6 | Hook (ink) | Photo pushes in. Captions 1 and 2. Live card rises at b1; count rolls 5, 6, 7, 8 on b2.5, b3.5, b4.5; the live ring pulses each beat. |
| 180-420 | 6-14 | Mark | Whip in. Signature move b6-b10. Light lands on b10 (the drop). Rings pulse b10-b12. b12-b13.4 the ground shrinks into the app icon tile (mark at 54% of the tile). |
| 420-600 | 14-20 | App (paper; ink for Pixel) | "Games near you": the direction's icon in the header, five venues, one per status (Live, Available, Full, Ask, Closed). A touch presses "Book 7 pm" on b17; a half beat later the badge turns Booked and the row reads "You're in at 7 pm". |
| 600-720 | 20-24 | End | The lockup assembles, mark first; a rule draws; "Direction N" / name (line break, no dot) / the idea in one line / "Designed by Prodoktiv". Live light rings pulse; camera drifts in. |

### Signature moves

| | Direction | Mark scene ground | Move |
|-|-|-|-|
| 1 | Court Lines | dark green | Court lines draw across the frame, the letters draw on as chalk outlines along them, fill, and the E's lane line turns live green on the drop. |
| 2 | Match Day | black poster | Poster slam: a r e n a slam in on the half beats, the poster shakes on each; match details and a rule set in; the green full stop slams down on the drop. |
| 3 | Pixel Scoreboard | black LED board | The pin scans on row by row like an LED board, each LED flashing hot as it lights; the live pixels blink on the drop; the LED gaps close into the mark. |
| 4 | Live Pin | dark green | A city map zooms in, the pin drops into a court, the court lights, the live light switches on at the pin's shoulder. |
| 5 | Convergence Crest | black | Four team bars draw, semis join them, the final converges left to right, the winner's dot lights. |
| 6 | Pin in the A | dark green | ARENA rises; a green pin drops into the first A and becomes its cut-out; the live light drops into the last A on the drop. |
| 7 | Centre Light | black | The halfway line and centre circle draw, the circle thickens, the line opens into the split, the spot lights. |

## Every word on screen

Display type (captions, titles, the direction's name, the poster's first lines) is set in capitals in Archivo
Expanded; the words below are written in sentence case for reading.

1. You want a game tonight (caption, 0 to b2.6)
2. There's one on near you (caption, b3 to b5.5)
3. Live card: Yaba Court / Live now · 1.2 km away / 5…8 / playing
4. Match Day only, poster details: Saturday / 7 pm kick-off; Yaba / Lagos; Five a side / Pitch 2; 10 v 10 / Bring a friend
5. See who's on and book a slot (caption, b14.3 to b19.3)
6. App: Games near you / Yaba, Lagos · Tonight; Yaba Court, Basketball · 1.2 km, 8 playing; Surulere Five-a-side,
   Football · 2.4 km, Book 7 pm → Booked, You're in at 7 pm; Lekki Padel Club, Padel · 5.1 km, Full today; Ikeja Tennis
   Courts, Tennis · 6.8 km, Ask the owner; Onikan Pool, Swimming · 3.0 km, Closed today
7. End: ARENA lockup / Direction N / name / idea line / Designed by Prodoktiv

Venue names and numbers are invented and plausible (Lagos districts). No brand name but ARENA appears.

## Sound

One track for all seven (`src/arena/cues-common.mjs`): `punchy`, F major, 120 BPM. Keys, crackle and soft hats
through the hook and the build; the beat drops on b10 as the light lands; V before the end card, I on it. Effects:
ping (card), ticks (count), the direction's own build sounds, chime (light), flips (rows), press and ping (booking),
thump (end card). Nobody listened: the track is checked by measurement only (`npm run audio:check`).

## Before posting

- Fonts: Archivo Expanded (display: wdth 125, wght 800) and Inter Tight (text), both SIL OFL (licences in `public/fonts/`).
- Photo: "Basketball Court" by Nick Jio, CC0 1.0 (stocksnap.io), graded to the brand greens.
- Remotion licence: free for individuals and companies of up to 3 people; larger companies need a company licence.
- The sound was never heard by a person, only measured.
