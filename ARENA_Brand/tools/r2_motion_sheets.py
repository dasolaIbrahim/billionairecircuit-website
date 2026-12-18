"""Contact sheets + GIF preview from r2_motion_test.js output.  usage: python3 r2_motion_sheets.py <test_out_dir>"""
import glob, os, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

S = sys.argv[1]
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '06_Brand_Elements', 'motion')
T = os.path.join(M, 'test_renders')
os.makedirs(T, exist_ok=True)
try:
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 15)
except OSError:
    font = ImageFont.load_default()

TITLES = {'modern': 'Modern: lottie-web canvas renderer, 2x DPR, no CPU throttle (512 css px)',
          'lowend_android': 'EMULATED low-end Android 8 (Galaxy J7 WebView UA), 360x640 @1.5x, CPU x6 (320 css px)'}
for prof, title in TITLES.items():
    fs = sorted(glob.glob(f'{S}/{prof}/f*.png'))
    ps = sorted(glob.glob(f'{S}/{prof}/pulse_f*.png'))
    t, pad = 240, 12
    rows = 3
    sheet = Image.new('RGB', (pad + 4 * (t + pad), 40 + rows * (t + 30) + pad), '#F2F5EE')
    d = ImageDraw.Draw(sheet)
    d.text((pad, 12), title, fill='#0B0D0E', font=font)
    for i, f in enumerate(fs + ps):
        im = Image.open(f).convert('RGB').resize((t, t), Image.LANCZOS)
        x, y = pad + (i % 4) * (t + pad), 40 + (i // 4) * (t + 30)
        sheet.paste(im, (x, y))
        b = os.path.basename(f)
        fr = int(b.split('_f')[-1][:2]) if b.startswith('pulse') else int(b[1:3])
        lab = f'pulse frame {fr}' if b.startswith('pulse') else f'reveal frame {fr} ({fr / 30:.2f} s)'
        d.text((x, y + t + 6), lab, fill='#0B0D0E', font=font)
    sheet.save(f'{T}/contact_sheet_{prof}.png')
    # keep the raw 480 px low-end frames: they show exactly what the emulated WebView drew
    if prof == 'lowend_android':
        for f in fs:
            shutil.copy(f, f'{T}/lowend_android_{os.path.basename(f)}')

# GIF preview of the reveal (modern frames, 360 px), last frame held 1 s
src = f'{S}/all'
with tempfile.TemporaryDirectory() as tmp:
    frames = sorted(glob.glob(f'{src}/r*.png'))
    seq = frames + [frames[-1]] * 30
    for i, f in enumerate(seq):
        shutil.copy(f, f'{tmp}/g{i:03d}.png')
    out = f'{M}/pixel_scoreboard_reveal_preview.gif'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{tmp}/g%03d.png', '-vf',
                    'scale=360:360:flags=neighbor,split[a][b];[a]palettegen=max_colors=8[p];[b][p]paletteuse=dither=none',
                    '-loop', '0', out], check=True)
print('sheets + gif done')
