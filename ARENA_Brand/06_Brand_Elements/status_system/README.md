# Status system (R2)

Think binary: positive states are green, the blocking state is red, the rest are clearly different. Every status carries a glyph, so it reads without colour.

| Status | Colour | Glyph | Meaning |
|---|---|---|---|
| Live | #22E27A | pulse | People are playing now |
| Available | #1F9D63 (outline) | none | You can book a slot |
| Booked | #1F9D63 | tick | Your slot is confirmed |
| Full | #F5A524 | bars | No slots left today |
| Ask | #8A918D | ask | Ask the venue owner |
| Closed | #E5484D | closed | This arena is closed |

Full: options A · Amber #F5A524, B · Tangerine #FF7A1A, C · Sun #FFC93C (recommended A). Red appears only for Closed.
Files: status-<key>-light/dark.svg/png, status_sheet, status_full_options, status_cvd_simulations (protan, deutan, tritan).
