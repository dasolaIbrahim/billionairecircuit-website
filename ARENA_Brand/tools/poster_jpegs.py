"""Export every final poster as a print-ready JPEG.

    python3 poster_jpegs.py          # all posters in 08_Mockups/Final/posters/posters.json

Each poster's HTML source (08_Mockups/Final/posters/_src, written by r2_final_posters.py) is shot at twice its
1200 x 1800 design size, so each JPEG is 2400 x 3600 px: 8 x 12 in at 300 dpi. Saved at quality 95, no chroma
subsampling (keeps type edges clean), sRGB profile embedded, 300 dpi in the header.
Output: 08_Mockups/Final/posters/jpeg/ARENA_poster_NN_<dark|light>.jpg
"""
import io
import json
import os
import subprocess
import sys

from PIL import Image, ImageCms

HERE = os.path.dirname(os.path.abspath(__file__))
POSTERS = os.path.join(HERE, "..", "08_Mockups", "Final", "posters")
SRC = os.path.join(POSTERS, "_src")
OUT = os.path.join(POSTERS, "jpeg")
SCALE = 2
W, H = 1200, 1800

SHOOT = r"""
const {chromium} = require('playwright');
const jobs = JSON.parse(require('fs').readFileSync(process.argv[1], 'utf8'));
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: %d, height: %d}, deviceScaleFactor: %d});
  for (const [html, png] of jobs) {
    await p.goto('file://' + html, {waitUntil: 'load'});
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(100);
    await p.screenshot({path: png});
  }
  await b.close();
})();
""" % (W, H, SCALE)


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = json.load(open(os.path.join(POSTERS, "posters.json")))["posters"]
    names = [v[:-4] for x in manifest for v in x["variants"].values()]
    tmp = os.path.join(OUT, "_png")
    os.makedirs(tmp, exist_ok=True)
    jobs = [[os.path.abspath(os.path.join(SRC, n + ".html")), os.path.abspath(os.path.join(tmp, n + ".png"))] for n in names]
    jf = os.path.join(tmp, "jobs.json")
    json.dump(jobs, open(jf, "w"))
    subprocess.run(["node", "-e", SHOOT, jf], check=True)
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    for n, (_, png) in zip(names, jobs):
        im = Image.open(png).convert("RGB")
        assert im.size == (W * SCALE, H * SCALE), (n, im.size)
        im.save(os.path.join(OUT, n + ".jpg"), "JPEG", quality=95, subsampling=0, dpi=(300, 300),
                icc_profile=srgb, optimize=True)
        os.remove(png)
    os.remove(jf)
    os.rmdir(tmp)
    print(len(names), "JPEGs in", os.path.relpath(OUT, os.getcwd()))


if __name__ == "__main__":
    main()
