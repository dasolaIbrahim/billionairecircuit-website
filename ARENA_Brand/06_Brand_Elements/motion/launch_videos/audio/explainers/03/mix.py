"""Video 3's mix: the voice lines over the music and effects, mastered as one file the composition plays.

    python3 -I audio/explainers/03/score.py    # first: music.wav, sfx.wav, sfx_duck.wav (unducked, unmastered)
    python3 -I audio/explainers/03/vo.py       # the takes in vo/ (or audio/explainers/revoice.py with another voice)
    python3 -I audio/explainers/03/mix.py      # public/explainers/03/mix.wav and mix_report.json

audio/explainers/revoice.py runs this file after it writes new takes, so it reads everything from vo_lines.json and
vo/<id>.wav and nothing else about the voice: a new voice drops straight in. Same chain as explainer 04's mix, with the
bed set lower so the voice sits as high over it as 04's does (voice over bed median >= 21 dB, lowest >= 16 dB).

- Each line: high-passed at 90 Hz, 1.5 dB less at 220 Hz, 2.5 dB more presence at 3.2 kHz, compressed 4:1, levelled
  to -16 LUFS with its peaks held 9.5 dB over that.
- The bed: the music and the ducked effects (whooshes, the crowd) sit BED_DB under their score level, and dip 9 dB
  under every line: down over 100 ms ending as the line starts, back up over 350 ms from 120 ms after it ends. Taps,
  pings, chimes and ticks stay on top, TOP_DUCK_DB lower while a line plays (the twenty invite pings run under l3).
- One gain curve masters the sum to -14 LUFS under a -2.5 dBTP true-peak ceiling (AAC in the MP4 adds up to about
  1.3 dB, so the MP4 lands at or under -1 dBTP).
- The last line must end before the music's last hit (BUTTON, timing.ts).
Nobody in the loop can listen: every number in mix_report.json is a measurement.
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'audio' / 'reel'))
from dsp import SR, compress, db, filt, limiter_gain, lin, loudness, peaking, read, stereo, true_peak_db, write  # noqa: E402

DUCK_DB = -9.0
BED_DB = -2.5       # the music and ducked effects, under their score level
TOP_DUCK_DB = -3.0  # the effects on top, under each line
BUTTON = 736        # timing.ts BUTTON = b(46), the music's last hit
VO_LUFS = -16.0
VO_PLR = 9.5
TARGET_LUFS = -14.0
CEILING = -2.5
PUB = ROOT / 'public' / 'explainers' / '03'


def rms_db(x):
    return float(db(np.sqrt(np.mean(np.square(x))) + 1e-12))


def main():
    spec = json.loads((HERE / 'vo_lines.json').read_text())
    fps = spec['fps']
    spf = SR // fps
    music = stereo(read(HERE / 'music.wav'))
    n = music.shape[1]
    fit = lambda x: np.pad(x, ((0, 0), (0, max(0, n - x.shape[1]))))[:, :n]
    top, under = fit(stereo(read(HERE / 'sfx.wav'))), fit(stereo(read(HERE / 'sfx_duck.wav')))

    clips = []
    for line in spec['lines']:
        x = read(HERE / 'vo' / f"{line['id']}.wav").mean(axis=0)
        x = filt(x, 'highpass', 90, 2)
        x = peaking(x, 220, -1.5, 0.8)
        x = peaking(x, 3200, 2.5, 0.9)
        x = compress(x, db(np.abs(x).max()) - 12, 4.0, 0.003, 0.1)
        x = x * lin(VO_LUFS - loudness(x))
        x = x * limiter_gain(x, VO_LUFS + VO_PLR, 0.0015, 0.05)
        x = x * lin(VO_LUFS - loudness(x))
        clips.append({**line, 'x': stereo(x), 'frames': int(np.ceil(len(x) / spf))})

    t = np.arange(n) / SR
    g = np.zeros(n)  # 0 between lines, -1 under a line
    for c in clips:
        s, e = c['start'] / fps, c['start'] / fps + c['x'].shape[1] / SR
        g = np.minimum(g, -np.minimum(np.clip((t - (s - 0.1)) / 0.1, 0, 1), np.clip(1 - (t - (e + 0.12)) / 0.35, 0, 1)))
    duck, top_duck = lin(DUCK_DB * -g), lin(TOP_DUCK_DB * -g)
    vo = np.zeros((2, n))
    for c in clips:
        s = c['start'] * spf
        m = min(c['x'].shape[1], n - s)
        vo[:, s:s + m] += c['x'][:, :m]
    music, under, top = music * lin(BED_DB), under * lin(BED_DB), top * top_duck
    bed = music * duck + under * duck
    raw = bed + top + vo

    offset = TARGET_LUFS - loudness(raw)
    for _ in range(10):
        gl = limiter_gain(raw * lin(offset), CEILING)
        G = gl * lin(offset)
        L = loudness(raw * G)
        if abs(L - TARGET_LUFS) < 0.03:
            break
        offset += TARGET_LUFS - L
    mix = raw * G
    write(PUB / 'mix.wav', mix)
    write(HERE / 'out' / 'vo-stem.wav', vo * G)
    write(HERE / 'out' / 'bed-stem.wav', (bed + top) * G)

    # ---- the measurements
    issues = []
    for i, c in enumerate(clips):
        end = c['start'] + c['frames']
        if i + 1 < len(clips) and end > clips[i + 1]['start']:
            issues.append(f"{c['id']} runs {end - clips[i + 1]['start']} f into {clips[i + 1]['id']}")
        if c['frames'] > c['max_frames']:
            issues.append(f"{c['id']} is {c['frames'] - c['max_frames']} f over its max_frames")
    if clips[-1]['start'] + clips[-1]['frames'] > BUTTON:
        issues.append(f"the last line runs {clips[-1]['start'] + clips[-1]['frames'] - BUTTON} f past the music's last hit")
    gaps = [clips[i + 1]['start'] - (c['start'] + c['frames']) for i, c in enumerate(clips[:-1])]
    band = lambda x: filt(x.mean(axis=0), 'bandpass', [300, 4000], 4)
    v, b = band(vo * G), band((bed + top) * G)
    per, worst = [], []
    for c in clips:
        a, z = c['start'] * spf, (c['start'] + c['frames']) * spf
        per.append(round(rms_db(v[a:z]) - rms_db(b[a:z]), 1))
        w = int(0.05 * SR)
        segs = [(rms_db(v[k:k + w]) - rms_db(b[k:k + w])) for k in range(a, z - w, w) if rms_db(v[k:k + w]) > rms_db(v[a:z]) - 10]
        worst += segs
    um, dm = music.mean(axis=0), (music * duck).mean(axis=0)
    depth = [rms_db(um[c['start'] * spf + int(0.1 * SR): c['start'] * spf + int(0.4 * SR)]) - rms_db(dm[c['start'] * spf + int(0.1 * SR): c['start'] * spf + int(0.4 * SR)])
             for c in clips]
    rep = {
        'voice': spec['voice'], 'lufs': round(float(loudness(mix)), 2), 'truePeakDbtp': round(true_peak_db(mix), 2), 'ceilingDbtp': CEILING,
        'limiterMaxDb': round(float(-db(gl.min())), 2), 'masterGainDb': round(float(offset), 2), 'clippedSamples': int((np.abs(mix) >= 0.999).sum()),
        'duckDb': DUCK_DB, 'bedDb': BED_DB, 'topDuckDb': TOP_DUCK_DB, 'duckMeasuredDb': round(float(np.median(depth)), 1), 'voLufsEachLine': VO_LUFS, 'seconds': round(n / SR, 3),
        'voiceOverBedDb': {'perLine': per, 'lowest': min(per), 'median': float(np.median(per)), 'worst50msP10': round(float(np.percentile(worst, 10)), 1)},
        'voiceLines': {'issues': issues, 'smallestGapFrames': min(gaps), 'lines': [{'id': c['id'], 'start': c['start'], 'frames': c['frames'], 'max': c['max_frames']} for c in clips]},
        'words': sum(len(c['text'].split()) for c in clips),
        'sub30Dbfs': round(rms_db(filt(mix.mean(axis=0), 'lowpass', 30, 8)), 1),
        'over5kDbfs': round(rms_db(filt(mix.mean(axis=0), 'highpass', 5000, 8)), 1),
        'script': ' '.join(c['text'] for c in clips),
    }
    (HERE / 'mix_report.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: rep[k] for k in ['lufs', 'truePeakDbtp', 'limiterMaxDb', 'clippedSamples', 'duckMeasuredDb', 'words']}),
          '\nvoice over bed', rep['voiceOverBedDb'], '\nlines', rep['voiceLines']['issues'] or 'no overlaps', f"(smallest gap {min(gaps)} f)")
    sys.exit(1 if issues else 0)


if __name__ == '__main__':
    main()
