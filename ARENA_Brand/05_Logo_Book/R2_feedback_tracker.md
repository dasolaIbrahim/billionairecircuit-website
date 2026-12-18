# Round 2 feedback tracker

Sources: team review call (29 Nov 2026), the Google Meet summary, and the Round 2 revision prompt.
Book: `05_Logo_Book/ARENA_Logo_Book_R2.pdf` (26 pages). Page numbers below refer to that book.

| # | Comment | What changed | Where (R2 book) | Files |
|---|---|---|---|---|
| 1 | Our colours are green and black; the palette was all over the place | Brand palette cut to Black, Dark green, Pitch green, Live green, Chalk, Mint. Blue, gold, orange and light blue removed from every mark, page and mockup | p.4 | `tools/r2_tokens.py` |
| 2 | Three-colour logic as in the approved pin icon | Dark green + bright green + black/chalk used across all marks and app icons | p.4, every option page | |
| 3 | Live should always be green | Live = Live green #22E27A with a pulse symbol, everywhere (pins, poses, notifications) | p.5 | `06_Brand_Elements/status_system/` |
| 4 | Red only for closed / not functioning | Red #E5484D appears only on Closed, with a no-entry bar | p.5 | |
| 5 | Full shouldn't be an X, and not red | Full = capacity bars, colour options A Amber / B Tangerine / C Sun (A recommended) | p.5, vote p.25 | `status_full_options.png` |
| 6 | Booked green with a tick; available can be plain; ask gray | Booked = Pitch green + tick; Available = green outline; Ask = gray + ? | p.5 | |
| 7 | Status readable without colour | Every status has its own symbol; protan/deutan/tritan simulations | p.5 | `status_cvd_simulations.png` |
| 8 | Page 20: green background, not orange | All app icon backgrounds are dark green or black | pp.12, 14, 23 | |
| 9 | Explain each direction before its options (Convergence Crest, Centre Light confused people) | Every direction opens with a plain-words page: one sentence, what each part means, why it fits | pp.6, 8, 11, 13, 16, 18, 20 | |
| 10 | Executive summary to vote "Direction 3, option 2" | Summary grid of every option with its ID | p.2 | |
| 11 | Selection sheet / poll | Eight decisions with checkboxes, plus the designer's pick | p.25 | |
| 12 | Book much shorter than 63 pages | 26 pages | | |
| 13 | More of the words to the pictures; labels under icons | Every option, icon, pin and pose is labelled | pp.2, 15, 24 | |
| 14 | Court Lines: use the A from option 4 | Narrow flat-top key A (round 1 sketch option 4) in both A's; floating E bar kept, in pitch green | p.7 | `04_Directions/R2/D1_CourtLines/` |
| 15 | Match Day: lowercase a isn't giving; give more options incl. double-storey | 2.1 Syne + double-storey a, 2.2 Archivo Expanded, 2.3 Anybody Expanded, 2.4 Syne caps, 2.5 = 2.2 with a pin in each a | pp.9–10 | `04_Directions/R2/D2_MatchDay/` |
| 16 | Match Day full stop: split | Every option shown with and without | p.10, vote p.25 | |
| 17 | Keep the page-26 green | Pitch green #1F9D63 kept as the brand's mid green | p.4 | |
| 18 | Pixel scoreboard animation on old Android | Lottie (shape layers, opacity only, 42 KB) + static fallback; emulated low-end Android test: 45/45 frames, 0 dropped (emulated, not a physical device) | p.12 | `06_Brand_Elements/motion/` |
| 19 | Supporting text beside the mark "not giving" | Removed from lockups; copy now lives only on the explanation pages | | |
| 20 | Live Pin: page 36 option 1 preferred | Refined, not replaced: 4.1 keeps the round head; 4.2/4.3 push the silhouette | pp.13–14 | `04_Directions/R2/D4_LivePin/` |
| 21 | Pin looks like a map pin; only colour differs | Stadium-head pin (4.2, 4.3) compared in black against a generic pin | p.14 | |
| 22 | Pins per type of court; itemise sports | Seven sport pins (football, basketball, tennis, volleyball, padel, track and field, swimming); list to confirm | p.15 | `06_Brand_Elements/icons/pins_by_sport/` |
| 23 | Pin should work alone, without the wordmark | Pin shown as a complete app icon and on notifications | pp.14, 23 | |
| 24 | Convergence Crest: explain it; looks like a coat of arms (circle with Y) | Explained up front; redrawn as a left-to-right bracket ending in a green winner dot; no shield, no Y | pp.16–17 | `04_Directions/R2/D5_ConvergenceCrest/` |
| 25 | Crest: green and black? gold isn't ours | Green and black versions (recommended); silver offered on the vote sheet if needed | p.17, vote p.25 | |
| 26 | Keep a contained crest so status dots don't float | Rounded tile (not a shield) version | p.17 | |
| 27 | Crest's ARENA text plain blue; try name at the top | ARENA set in the wordmark face, black, above the tile | p.17 | |
| 28 | Pin in the A: first and last A different | All four options use two different counters | p.19 | `04_Directions/R2/D6_PinInTheA/` |
| 29 | Shortlist options 1, 3, 4, 5 | Refined as 6.1, 6.3, 6.4, 6.5 | p.19 | |
| 30 | Last A looked like a spaceship | Last A's counter now points up like an A's apex, with a visible crossbar | pp.19, 22 | |
| 31 | R-E-N looked higher than the A's | Round tops overshoot the cap line by 2.5% | p.19 | |
| 32 | Use a more distinctive pin; update Match Day if it changes | First A uses the stadium pin from Live Pin 4.2; Match Day 2.5 carries the pin in its a's | pp.9, 19 | |
| 33 | No sport icons inside the A's pin; dot green not blue | Done | p.19 | |
| 34 | Finalise the A's for Court Lines, Match Day and Pin in the A | One comparison page with a recommendation (share the stadium pin, keep each wordmark's A its own) | p.22 | |
| 35 | Centre Light: option 1, green dot not blue | Recoloured: dark green ring, green centre spot; explained up front | pp.20–21 | `04_Directions/R2/D7_CentreLight/` |
| 36 | More app icons | 32 labelled icons: sports, amenities, navigation, status | p.24 | `06_Brand_Elements/icons/` |
| 37 | Notifications must use the app's icon and status language | iPhone lock screen + Android notifications with the app icon and status symbols | p.23 | `08_Mockups/R2/notifications_ios_android.png` |
| 38 | The designer's own pick, heard before the vote | 6.4 + 4.2: Pin in the A as the wordmark, the stadium pin as app icon and map pins | p.25 | |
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
1. Confirm the sports list (p.15).
2. Pick the Full colour: A, B or C (p.5).
3. Crest colours: green and black, or the silver alternative.
4. Match Day: with or without the full stop.
5. The vote (p.25). Packaging of the final direction waits for it.
