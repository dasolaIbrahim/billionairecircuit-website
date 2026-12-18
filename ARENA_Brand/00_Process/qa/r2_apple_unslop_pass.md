# R2 deck: apple-taste + unslop pass

Deck: `05_Logo_Book/ARENA_Logo_Book_R2.pdf`, 55 pages, 1600 × 900. Rendered at 40 and 80 dpi before any edit.

Kept as decided by the client, overriding the skills: Archivo Expanded 800 in capitals for every title and display line, Inter Tight for text, green and black only (status hues on badges only, pixel lime kept), badge placement from round 1, same pages and order, the "Designed by" footer with the Prodoktiv logo.

## Audit (before)

### Typography
- Too many sizes. Own pages use 12.5, 13, 13.5, 14, 15, 16, 17, 18, 19, 20, 22, 24, 26 px for text; the make-logo pages add 11, 12 and 13. No ramp.
- Small text under the floor: icon labels 12.5 px, size captions 12 px at 55% opacity, status-tile meanings 13 px at 70% opacity, footer 13 px, phone mock labels 11 px.
- Footer grey `#8B887F` on paper is 3.1:1, below 4.5:1.
- Contents group labels (START, DIRECTIONS, CLOSE) are uppercase tracked 13 px labels: an unslop tell. Item names carry −0.02em tracking at 22 px.
- Ledes at 18 px read the same as body; body text sits at 16 px in lists (what changed, opener parts).
- Opener names switch between 76 and 56 px by length, so the openers don't match each other.

### Spacing and layout
- Two margin systems: own pages at left 80 / right 72, the cover, contents and section pages at 64, make-logo pages at 64 with tiles at 30 scaled by 0.94. Titles start at x 64, 80 or 76 depending on the page; title tops at 52, 58, 60 or 64.
- Content tops vary: 172, 176, 180, 190, 200, 220. Two-line titles (the six-status pages, Convergence Crest options, what changed) end 26 px above the panels.
- Contents list starts 34 px from the top edge, almost touching it.
- Opener: the "why" note sits under the hero panel, 14 px muted, 20 px above the footer: it reads as a stray footnote and is too close to the bottom.
- Make-logo use and build pages: the paper tile (`#F3F1EA`) disappears into the page (`#F3F1EC`), so the wordmark floats with no box. The 0.94 scale leaves the bottom sizes tile out of line with the row above (x 108 vs 64).
- Notifications: phones are 590 tall in a 616 panel, 13 px from the panel edges.
- Pin grid and status rows overrun the footer zone when moved to a common top.

### Copy
- Trailing periods on single-sentence ledes, captions and list items (Match Day lede, section-page lines, opener statements, part descriptions, notification captions, icon lede).
- Closing headline "Thank you for your time." ends with a period.
- Otherwise the copy is plain and specific. No hype words, no "it's not X, it's Y". Kept.

### Details
- Side by side: a 16 px inner radius inside a 24 px card with 16 px inset (nested radius should be 8, or inset 8 with 16).
- Thank-you page uses an off-token green `#5DA57E`.
- Panels: radius 24 on own pages, 22 on make-logo tiles.
- Separators: `#D9D5CC` hairlines; fine, kept faint.

## Plan

- One grid: margins 80 left and right, title top 64, content from 192 to 800, footer baseline 40 from the bottom. 12 columns, 24 gutter.
- One type ramp (px): 14 label, 17 body, 20 lede, 24 headline and option numbers, 40 title, 56 opener name, display above that. Secondary text `#6C6A64` (4.8:1 on paper, 5.4:1 on white).
- Card padding 24, panel radius 24, tile radius 16, inset tiles 8 in with 16 corners.
- Ledes in the right column (column 8 to 12), top aligned with the title.
- Single-sentence ledes and captions lose their period.

## Rounds


## Round 1 (render after the first edit)
- Grid, type ramp and footer applied across own pages and the make-logo pages; paper tiles now white panels, mockup tiles on the 80 / 64 / 800 grid, sizes row and bottom tile aligned.
- Found: opener name "Convergence Crest" wrapped at 56 px and ran into the statement line; the "On colour" label on the pixel lime tile was invisible; "What you said, what changed" wrapped although that page has no lede.

## Round 2
- Opener hero panel narrowed to columns 9 to 12, names set on one line at 56 px; parts labels on a 160 px column.
- Lime tile label set in ink. Titles without a lede may use the full width.
- Found: the pixel app icon showed as a hard square seam on the black panel.

## Round 3
- Pixel app icon shown with its app-icon corner (22%). All 55 pages re-rendered at 40 dpi, pages 1, 2, 3, 8, 10, 12, 21, 32, 51, 53, 54 checked at 80 dpi. Nothing is under 12 px (the smallest is 12 px status text inside the phone mockups); no title touches a lede; every panel ends at y 800 with the footer 40 px from the bottom.

## Skill rules not applied, on purpose
- unslop "sentence case, weights 400 to 600, no 700 to 900 headings": titles and display type stay Archivo Expanded 800 in capitals, the client's decision.
- apple-taste "one accent": the status hues stay on status badges and the pixel direction keeps its lime, both client decisions. Green is the one accent elsewhere.
- unslop "remove unverified claims": none found; the deck makes no numeric claims beyond its own counts (32 icons, seven sports).
- Copy in the side-by-side descriptions comes from each build's build.json in 04_Directions, which this pass does not edit; only trailing periods are dropped on single sentences at render time.
