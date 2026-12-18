# Round 2 feedback tracker

Sources: team review call (29 Nov 2026), the Google Meet summary, and the Round 2 revision prompt.
Book: `05_Logo_Book/ARENA_Logo_Book_R2.pdf` (59 pages: make-logo's book pages for every lead option, the R2 sketch sheets, and the R2 explanation, status and vote pages, assembled as in round 1). Page numbers below refer to that book.

| # | Comment | What changed | Where (R2 book) | Files |
|---|---|---|---|---|
| 1 | Our colours are green and black; the palette was all over the place | Brand palette cut to Black, Dark green, Pitch green, Live green, Chalk, Mint. Blue, gold, orange and light blue removed from every mark, page and mockup | p.6 | `tools/r2_tokens.py` |
| 2 | Three-colour logic as in the approved pin icon | Dark green + bright green + black/chalk used across all marks and app icons | p.6, every option page | |
| 3 | Live should always be green | Live = Live green #22E27A with a pulse symbol, everywhere (pins, poses, notifications) | p.7 | `06_Brand_Elements/status_system/` |
| 4 | Red only for closed / not functioning | Red #E5484D appears only on Closed, with a no-entry bar | p.7 | |
| 5 | Full shouldn't be an X, and not red | Full = capacity bars, colour options A Amber / B Tangerine / C Sun (A recommended) | p.7, vote p.58 | `status_full_options.png` |
| 6 | Booked green with a tick; available can be plain; ask gray | Booked = Pitch green + tick; Available = green outline; Ask = gray + ? | p.7 | |
| 7 | Status readable without colour | Every status has its own symbol; protan/deutan/tritan simulations | p.7 | `status_cvd_simulations.png` |
| 8 | Page 20: green background, not orange | All app icon backgrounds are dark green or black | pp.17, 23, 28, 56 | |
| 9 | Explain each direction before its options (Convergence Crest, Centre Light confused people) | Every direction opens with a plain-words page: one sentence, what each part means, why it fits | pp.14, 19, 25, 30, 36, 41, 46 | |
| 10 | Executive summary to vote "Direction 3, option 2" | Summary grid of every option with its ID | p.3 | |
| 11 | Selection sheet / poll | Built, then removed at the user's request; the team can vote from the side-by-side pages | | |
| 12 | Book much shorter than 63 pages | 59 pages; per-direction colour pages dropped (one shared palette) | 59 pages (36 pages of round 1's 63 replaced; colour shown once)
| 13 | More of the words to the pictures; labels under icons | Every option, icon, pin and pose is labelled | pp.3, 32, 57 | |
| 14 | Court Lines: use the A from option 4 | Narrow flat-top key A (round 1 sketch option 4) in both A's; floating E bar kept, in pitch green | pp.14–18 | `04_Directions/R2/D1_CourtLines/` |
| 15 | Match Day: lowercase a isn't giving; give more options incl. double-storey | 2.1 Syne + double-storey a, 2.2 Archivo Expanded, 2.3 Anybody Expanded, 2.4 Syne caps, 2.5 = 2.2 with a pin in each a | pp.19–21 | `04_Directions/R2/D2_MatchDay/` |
| 16 | Match Day full stop: split | Every option shown with and without | p.21, vote p.58 | |
| 17 | Keep the page-26 green | Pitch green #1F9D63 kept as the brand's mid green | p.6 | |
| 18 | Pixel scoreboard animation on old Android | Lottie (shape layers, opacity only, 42 KB) + static fallback; emulated low-end Android test: 45/45 frames, 0 dropped (emulated, not a physical device) | pp.25–26 | `06_Brand_Elements/motion/` |
| 19 | Supporting text beside the mark "not giving" | Removed from lockups; copy now lives only on the explanation pages | 
| 20 | Live Pin: page 36 option 1 preferred | Refined into one drawing: the stadium head (4.2). Other pin drawings removed on request | pp.30–31 | `04_Directions/R2/D4_LivePin/` |
| 21 | Pin looks like a map pin; only colour differs | One stadium-head pin, shown in black and as the app icon | p.31 | |
| 22 | Pins per type of court; itemise sports | Seven sport pins (football, basketball, tennis, volleyball, padel, track and field, swimming); list to confirm | p.32 | `06_Brand_Elements/icons/pins_by_sport/` |
| 23 | Pin should work alone, without the wordmark | Pin shown as a complete app icon and on notifications | pp.31, 56 | |
| 24 | Convergence Crest: explain it; looks like a coat of arms (circle with Y) | Explained up front; redrawn as a left-to-right bracket ending in a green winner dot; no shield, no Y | pp.36–37 | `04_Directions/R2/D5_ConvergenceCrest/` |
| 25 | Crest: green and black? gold isn't ours | Green and black versions (recommended); silver offered on the vote sheet if needed | p.37, vote p.58 | |
| 26 | Keep a contained crest so status dots don't float | Rounded tile (not a shield) version | p.37 | |
| 27 | Crest's ARENA text plain blue; try name at the top | ARENA set in the wordmark face, black, above the tile | p.37 | |
| 28 | Pin in the A: first and last A different | All four options use two different counters | p.42 | `04_Directions/R2/D6_PinInTheA/` |
| 29 | Shortlist options 1, 3, 4, 5 | Refined as 6.1, 6.3, 6.4, 6.5 | p.42 | |
| 30 | Last A looked like a spaceship | Last A's counter now points up like an A's apex, with a visible crossbar | pp.42, 51 | |
| 31 | R-E-N looked higher than the A's | Round tops overshoot the cap line by 2.5% | p.42 | |
| 32 | Use a more distinctive pin; update Match Day if it changes | First A uses the stadium pin from Live Pin 4.2; Match Day 2.5 carries the pin in its a's | pp.20, 42 | |
| 33 | No sport icons inside the A's pin; dot green not blue | Done | p.42 | |
| 34 | Finalise the A's for Court Lines, Match Day and Pin in the A | A comparison page was built, then removed at the user's request; the A's are shown within each direction | pp.14–18, 19–21, 40–45 | |
| 35 | Centre Light: option 1, green dot not blue | Recoloured (7.1), plus a second option on request: 7.2, a solid disc with the court lines carved in | pp.46–47 | `04_Directions/R2/D7_CentreLight/` |
| 36 | More app icons | 32 labelled icons: sports, amenities, navigation, status | p.57 | `06_Brand_Elements/icons/` |
| 37 | Notifications must use the app's icon and status language | iPhone lock screen + Android notifications with the app icon and status symbols | p.56 | `08_Mockups/R2/notifications_ios_android.png` |
| 38 | The designer's own pick, heard before the vote | 6.4 + 4.2: Pin in the A as the wordmark, the stadium pin as app icon and map pins | p.58 | |
| 39 | "Designed by" and Prodoktiv same size, monochrome | Text and logo set to the same height, logo monochrome (chalk on dark, black on light) | every page footer | |
| 40 | Studio-level layout, design skills | Apple HIG skill, grid-systems/editorial skill and frontend-design skill installed and applied with the five layout references | whole book | `00_Process/skills_installed.md` |

## Checks (R2 QA)
- [x] No blue, gold or orange outside the status system (amber/tangerine/sun appear only as Full options)
- [x] Every direction has a plain-language page before its options
- [x] Live is green everywhere; red only for Closed; Full is not an X
- [x] Every A reads as an A; round tops overshoot so the word sits level
- [x] Crest no longer uses a shield or a Y
- [x] Stadium pin is distinguishable from a generic map pin in black and white
- [x] Animation tested on an emulated low-end Android profile; static fallback exists (physical device check still recommended)
- [x] Book short and numbered, with a summary grid and a vote page
- [x] All R2 marks pass make-logo's checks (16 px stroke and counters, contrast, nearest reference < 0.791)

## Needs the team
1. Confirm the sports list (p.32).
2. Pick the Full colour: A, B or C (p.7).
3. Crest colours: green and black, or name another.
4. Match Day: with or without the full stop.
5. The vote (p.58). Packaging of the final direction waits for it.

## Process (as in round 1)
Sketch sheets (03_Sketches/R2) → constructed builds with recipes and construction drawings (04_Directions/R2/builds) →
make-logo check_logo.py (all 7 lead options pass) → make-logo logo_book.py (in use, construction, sizes, side by side) →
assembled with the R2 pages → independent review (00_Process/qa/r2_deck_review.md) → must-fix items applied.
Kept on purpose: Pixel Scoreboard's lime (#B8FF2C) is a shade of green; the team asked that the pixel scoreboard "always look like this".
