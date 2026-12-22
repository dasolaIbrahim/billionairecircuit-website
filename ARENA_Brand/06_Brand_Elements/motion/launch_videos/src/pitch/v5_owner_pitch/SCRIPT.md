# Pitch 05: ARENA for court owners (the cold-outreach film)

**Story in one sentence:** your pitch or court sits empty on weeknights and the bookings you do get come by calls and
cash; ARENA puts it on the map, players book and pay in the app, you see everything in one place, and you can reply
to our message to get listed.

- **Who it's for:** Lagos pitch, court and venue owners we message cold. They read a short message, then tap this.
- **Format:** 1080 x 1920, 30 fps, 48.0 s (1440 frames).
- **Composition:** `arena-owner-pitch`, registered by its own root, `src/pitch/v5_owner_pitch/index.ts`.
- **Render:** `npx remotion render src/pitch/v5_owner_pitch/index.ts arena-owner-pitch out/arena-final/pitch/ARENA_owner_pitch.mp4 --concurrency=2 --crf=12 --x264-preset=slow --color-space=bt709 --audio-bitrate=320k`
- **Audio:** `audio/pitch/05/` (vo.py, score.py, mix.py, check.py), explainer 04's pipeline. `public/pitch/05/mix.wav` is what the film plays.

## Look

Explainer 04's pages on the dark base, with the owner app rebuilt from the latest ARENA build.

- **Pages:** a headline in Sora 800 capitals at y 276 (Chalk, its second line Signal); one photo, card, map or phone
  from y 548; 72 px sides; everything that matters between y 260 and y 1540. Pages change with 04's slow slide.
- **Colour:** Black ground, Chalk type, Stone for secondary text, Night for cards in the problem scenes, the map and
  the app's header band and tab bar. Signal is the accent: the headline's second line, buttons (Black text on
  Signal), the live light, the "paid out" chip. Status colours only on badges and pills.
- **The app:** rebuilt in React at the build's own sizes (a 390 px wide screen, scaled 1.83) inside a plain phone that
  runs off the bottom of the frame: Night header band, Black body, dark rounded cards, Signal pill buttons, the
  Today / Earnings / Alerts / More tab bar. The app's own example data (Legends Court, Surulere, Pitch A/B/C, Dayo
  Ola, Funke Ade, Tunde, its ₦ amounts). No screenshots, no third-party names or logos, no fees.
- **Pin and lockup:** from `src/arena/marks.json` (the D4 build) only.

## Scenes

| Frames | Page | On screen | Voice (Kokoro am_puck, speed 1.0) |
|---|---|---|---|
| 0–100 | Hook | "DO YOU OWN A PITCH OR A COURT IN LAGOS?" ("IN LAGOS?" in Signal, on its words); a court at dusk | "Do you own a pitch or a court in Lagos?" |
| 100–200 | Empty | "EMPTY AFTER 8 PM"; an empty court at night; a clock running to 8:00 on "eight"; 8, 9 and 10 pm Open and "Empty" | "Most weeknights, it sits empty after eight." |
| 200–367 | Calls | "CALLS, MESSAGES, CASH." each on its word; a plain phone: two missed calls, three chat bubbles, typing; ₦1,000 notes drop in on "cash" | "And the bookings you do get come through calls, messages and cash at the gate." |
| 367–517 | Map | "YOUR ARENA ON THE MAP"; the dark map, other arenas with status badges; your pin drops, lights on "map" and rings; players nearby, "Looking for a game"; the Legends Court card, Live, 7/8/9 pm free tonight | "ARENA puts your arena on the map, where players nearby are looking for a game." |
| 517–683 | List | "LIST IT IN MINUTES"; the owner splash "FILL YOUR ARENAS", Start tapped on "minutes"; the New arena form: Legends Court types in, Pitch A/B/C on "pitches", 5-a-side and Basketball on "sports", ₦12,500 an hour on "prices", 6 am – 11 pm on "opening hours" | "List it in a few minutes. Add your pitches, sports, prices and opening hours." |
| 683–867 | Book | "THEY BOOK, YOU'RE PAID"; the player's view of Legends Court: 8 pm picked, the pay card, Card / Transfer / USSD on their words, "Pay ₦12,500" tapped, 8 pm Booked; then Earnings: ₦724,000 this week, the bars rise, "₦584,250 paid out" lights on "paid out" | "Players book and pay by card, transfer or USSD, and you're paid out every week." |
| 867–1050 | Today | "ALL IN ONE PLACE"; Add a booking ("For phone bookings and regulars"): Pitch C, 8 pm, "Dayo Ola", Save on "calendar"; then Today: ₦95,500 taken, 12 bookings, 2 live now; Funke Ade + 9 Playing on "who's playing"; "Needs you: Tunde is 20 min late · Pitch B · 5 pm" with Release / They're here on "who's late"; Dayo Ola's phone booking in the list | "Phone bookings go in the same calendar, and Today shows who's playing and who's late." |
| 1050–1183 | Verified | "GET VERIFIED"; Verification: the pin's tick pops on "verified", "YOU'RE VERIFIED", "Your NIN and ID photo checked out"; the badge card; Legends Court gets its Verified label on "players know" | "Get verified, so players know your arena is the real thing." |
| 1183–1440 | End | A Night panel: the lockup builds; "FILL YOUR ARENAS" on its words; the Signal pill "REPLY TO GET LISTED" on "Reply"; "Launching in Lagos"; the last music hit at 1367 | "Fill your arenas, even while you sleep. Reply to our message, and we'll set you up." |

`USSD` is spoken from `say` in vo_lines.json ("U S S D"). Picture events land on their words, as timed by Whisper on
the takes; `timing.ts` holds every frame. Nobody in the loop could listen: a person should hear it before it is sent.
