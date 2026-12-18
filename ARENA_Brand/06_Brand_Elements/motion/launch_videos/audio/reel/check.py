"""Checks the ARENA reels' sound by measurement (nobody in the loop can listen).

    python3 -I audio/reel/check.py [--cut 15]                       # the files score.py wrote for a cut
    python3 -I audio/reel/check.py --mp4 out/arena-final/master.mp4 # and each muxed master, through ffmpeg

Prints a table and exits 1 on any failure.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dsp import ROOT, SR, cut_arg, db, filt, loudness, paths, read, timing, true_peak_db  # noqa: E402

CUT = cut_arg(sys.argv)
P = paths(CUT)
OUT = P['out']
rows = []


def check(name, ok, value, want):
    rows.append((name, 'pass' if ok else 'FAIL', value, want))


def rms_db(x):
    return float(db(np.sqrt(np.mean(np.square(x))) + 1e-12))


def files():
    T = timing(CUT)
    FPS = T['FPS']; SPF = SR // FPS
    rep = json.loads(P['report'].read_text())
    man = json.loads(P['manifest'].read_text())
    mix, mus, vo, fx = (read(OUT / f'{n}.wav') for n in ['preview-mix', 'music-stem', 'vo-stem', 'sfx-stem'])

    # Loudness and peaks.
    L = loudness(mix)
    check('Mix loudness', abs(L + 14) <= 0.5, f'{L:.2f} LUFS', '-14.0 ± 0.5')
    tp = true_peak_db(mix)
    check('Mix true peak', tp <= -2.4, f'{tp:.2f} dBTP', '≤ -2.4 (AAC adds up to ~1.3)')
    check('Limiter gain reduction', rep['limiterMaxDb'] < 4, f"{rep['limiterMaxDb']:.2f} dB", '< 4')
    worst = max((true_peak_db(read(ROOT / 'public' / f['file'])), f['file']) for f in [man['music'], *man['vo'], *man['sfx']])
    check('Every file under the ceiling', worst[0] <= -2.4, f'{worst[0]:.2f} dBTP ({Path(worst[1]).name})', '≤ -2.4 dBTP')
    clipped = int((np.abs(mix) >= 0.999).sum())
    check('No clipped samples', clipped == 0, str(clipped), '0')

    # The voice: placed, not overlapping, not cut off, inside its scene.
    scenes = sorted(T['SCENES'].values())
    lines = man['vo']
    bad = []
    for i, l in enumerate(lines):
        s, e = l['at'], l['at'] + l['frames']
        scene_end = next(b for a, b in scenes if a <= s < b)
        if i + 1 < len(lines) and e > lines[i + 1]['at']:
            bad.append(f"{l['id']} overlaps {lines[i + 1]['id']}")
        if e > scene_end:
            bad.append(f"{l['id']} runs {e - scene_end} f past its scene")
        if e > T['FRAMES']:
            bad.append(f"{l['id']} is cut off by the end")
        x = read(ROOT / 'public' / l['file'])
        if x.shape[1] > l['frames'] * SPF:
            bad.append(f"{l['id']} longer than its Sequence")
    gaps = [lines[i + 1]['at'] - (l['at'] + l['frames']) for i, l in enumerate(lines[:-1])]
    if min(gaps) < 20:
        bad.append(f'smallest gap {min(gaps)} f')
    check('Voice lines fit their beats', not bad, '; '.join(bad) or f'smallest gap {min(gaps)} f', 'gaps of 20 f or more, none past its scene')
    end = lines[-1]['at'] + lines[-1]['frames']
    check('Last line ends before the button', end <= T['BUTTON'], f"ends f {end}, button f {T['BUTTON']}", '≤ button')

    # Intelligibility: the voice against everything else in the speech band (300 Hz to 4 kHz), per line and in the
    # worst 50 ms windows where the voice is speaking.
    band = lambda x: filt(x.mean(axis=0), 'bandpass', [300, 4000], 4)
    v, bg = band(vo), band(mus + fx)
    per, worst10 = [], []
    for l in lines:
        a, b = l['at'] * SPF, (l['at'] + l['frames']) * SPF
        per.append((rms_db(v[a:b]) - rms_db(bg[a:b]), l['id']))
        w = int(0.05 * SR)
        vs = v[a:b][: (b - a) // w * w].reshape(-1, w); bs = bg[a:b][: (b - a) // w * w].reshape(-1, w)
        lv = 10 * np.log10(np.mean(vs ** 2, axis=1) + 1e-12); lb = 10 * np.log10(np.mean(bs ** 2, axis=1) + 1e-12)
        speaking = lv > lv.max() - 20
        worst10.append(np.percentile((lv - lb)[speaking], 10))
    lo, med = min(per), float(np.median([p[0] for p in per]))
    check('Voice over music, per line', lo[0] >= 16 and med >= 21, f'lowest {lo[0]:.1f} dB ({lo[1]}), median {med:.1f} dB', 'median ≥ 21, lowest ≥ 16 dB in 300 Hz–4 kHz (explainer 04)')
    check('Voice over music, worst moments', min(worst10) >= 6, f'10th percentile of 50 ms windows: {min(worst10):.1f} dB at worst', '≥ 6 dB')

    # The duck, measured on the music stem: the music in the 300 ms before each line against its first 300 ms ducked.
    duck = np.load(OUT / 'duck.npy')
    depth = float(db(duck.min()))
    check('Duck depth (gain curve)', -10 <= depth <= -8, f'{depth:.1f} dB', '-8 to -10 dB')
    diffs = []
    m = mus.mean(axis=0)
    for l in lines:
        a = l['at'] * SPF
        pre, dur = m[max(0, a - int(0.45 * SR)): a - int(0.15 * SR)], m[a + int(0.1 * SR): a + int(0.4 * SR)]
        if len(pre) > 1000 and l['at'] > T['DROP']:
            diffs.append(rms_db(pre) - rms_db(dur))
    check('Duck, measured on the music', np.median(diffs) >= 6, f'median {np.median(diffs):.1f} dB lower under a line', '≥ 6 dB (the arrangement moves too)')

    # Bands (make-motion's sound checks).
    sub = rms_db(filt(mix.mean(axis=0), 'lowpass', 30, 8))
    hi = rms_db(filt(mix.mean(axis=0), 'highpass', 5000, 8))
    check('Energy under 30 Hz', sub < -40, f'{sub:.1f} dBFS', '< -40')
    check('Energy over 5 kHz', hi > -45, f'{hi:.1f} dBFS', '> -45')

    # The kicks on the grid.
    k = read(OUT / 'kick-stem.wav').mean(axis=0)
    errs = []
    for f in rep['kicks']:
        if f >= T['BUTTON']:
            continue
        c = int(round(f * SPF)); w = k[c - int(0.02 * SR): c + int(0.02 * SR)]
        if not len(w) or np.abs(w).max() < 1e-4:
            errs.append(99); continue
        on = np.argmax(np.abs(w) > 0.3 * np.abs(w).max()) - int(0.02 * SR)
        errs.append(abs(on) / SR * 1000)
    silent_before = rms_db(k[: T['DROP'] * SPF - 10]) < -80
    check('Kicks on the grid', max(errs) <= 4, f'worst {max(errs):.1f} ms over {len(errs)} kicks', '≤ 4 ms')
    check('No kick before the drop', silent_before, 'silent' if silent_before else 'kick found', 'silent')

    # The button ending: a break, one hit, then silence by the last frame.
    g0 = int(rep['grid']['gate'] * SPF); b0 = T['BUTTON'] * SPF
    brk, hit = rms_db(m[g0 + int(0.04 * SR): b0]), rms_db(m[b0: b0 + int(0.15 * SR)])
    tail = rms_db(m[-int(0.1 * SR):])
    check('Button: the break before the hit', hit - brk >= 10, f'hit {hit - brk:.1f} dB over the break', '≥ 10 dB')
    check('Button: rings out to silence', tail < -50, f'last 100 ms {tail:.1f} dBFS', '< -50')


def mp4(path):
    p = Path(path)
    probe = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(p)], capture_output=True, text=True, check=True).stdout)
    a = [s for s in probe['streams'] if s['codec_type'] == 'audio']
    vstr = [s for s in probe['streams'] if s['codec_type'] == 'video']
    desc = f"{a[0]['codec_name']} {a[0]['sample_rate']} Hz {a[0]['channels']} ch, {float(a[0]['duration']):.2f} s" if a else 'none'
    check(f'{p.parent.name}: audio stream', bool(a) and a[0]['codec_name'] == 'aac', desc, 'AAC')
    if vstr:
        check(f'{p.parent.name}: video', vstr[0]['width'] == 1080 and vstr[0]['height'] == 1920, f"{vstr[0]['width']}x{vstr[0]['height']} {vstr[0]['r_frame_rate']} {float(probe['format']['duration']):.2f} s", '1080x1920')
    if not a:
        return
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(p), '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    summ = err[err.rfind('Summary:'):]
    I = float(re.search(r'I:\s+(-?[\d.]+) LUFS', summ).group(1))
    tp = float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ).group(1))
    lra = float(re.search(r'LRA:\s+(-?[\d.]+) LU', summ).group(1))
    check(f'{p.parent.name}: loudness (ebur128)', abs(I + 14) <= 0.5, f'{I:.1f} LUFS, LRA {lra:.1f} LU', '-14.0 ± 0.5')
    check(f'{p.parent.name}: true peak (ebur128)', tp <= -1.0, f'{tp:.1f} dBTP', '≤ -1.0')


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--mp4' in args:
        for f in args[args.index('--mp4') + 1:]:
            if f != '--cut' and f not in ('hero', '15'):
                mp4(f)
    else:
        files()
    w = max(len(r[0]) for r in rows)
    for r in rows:
        print(f'{r[0]:<{w}}  {r[1]:4}  {r[2]}   (want {r[3]})')
    sys.exit(1 if any(r[1] == 'FAIL' for r in rows) else 0)
