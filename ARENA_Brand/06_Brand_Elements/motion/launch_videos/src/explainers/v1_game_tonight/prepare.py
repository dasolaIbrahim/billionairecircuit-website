"""Explainer 01's picture assets, into public/explainers/01/ (run once, from launch_videos/):

    python3 -I src/explainers/v1_game_tonight/prepare.py

- The night court scenes from ARENA_Brand/08_Mockups/Final/scenes/ (read only there; Unsplash License, credits in
  that folder's credits.json and in SCRIPT.md), at most 3200 px on the long side (the floodlit court needs all of its 2133 px height).
- The phone-in-hand photo the story mockup was made from (08_Mockups/Final/applications/photos/phone_story.jpg,
  Mediamodifier, Unsplash License), with a blank screen, so the film draws its own story onto it.
- Six frames of film grain, 540 x 960 grey noise, which the video lays over the picture at a low opacity.
"""

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]          # launch_videos/
BRAND = ROOT.parents[2]                             # ARENA_Brand/
OUT = ROOT / 'public' / 'explainers' / '01'
SCENES = BRAND / '08_Mockups' / 'Final' / 'scenes'
STORY = BRAND / '08_Mockups' / 'Final' / 'applications' / 'photos' / 'phone_story.jpg'


def copy(src, name, long=3200):
    im = Image.open(src).convert('RGB')
    if max(im.size) > long:
        k = long / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(OUT / name, quality=90, optimize=True, progressive=True)
    print('wrote', (OUT / name).relative_to(ROOT), im.size)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in ['court_floodlight', 'courts_above', 'court_fog', 'court_empty']:
        copy(SCENES / f'{f}.jpg', f'{f}.jpg')
    copy(STORY, 'phone_hand.jpg', 2400)
    rng = np.random.default_rng(7)
    for i in range(6):
        g = np.clip(128 + rng.normal(0, 42, (960, 540)), 0, 255).astype(np.uint8)
        Image.fromarray(g, 'L').save(OUT / f'grain_{i}.png', optimize=True)
    print('wrote 6 grain frames')


if __name__ == '__main__':
    main()
