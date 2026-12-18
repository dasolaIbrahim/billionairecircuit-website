"""Explainer 01 (GAME TONIGHT?): the mix. The voice over the music and effects, mastered as one file. It is explainer
04's mix (audio/explainers/04/mix.py), adapted to 01's three beds.

    python3 -I audio/explainers/01/mix.py

Reads vo_lines.json (where each line starts), vo/<id>.wav (the takes, from audio/explainers/revoice.py), and music.wav,
sfx.wav and sfx_duck.wav (from music.py). Writes public/explainers/01/mix.wav, the one file the composition plays, plus
mix_report.json (the measurements) and out/*.wav (stems for checking, not committed). revoice.py runs this script
in place of its generic mix whenever it re-voices video 01.

Each line is high-passed, de-boomed, given presence, compressed and levelled to -16 LUFS. The music and sfx_duck (the
bounces, murmur, whooshes and crowd) duck 11 dB under every line (100 ms down ending as the line starts, 350 ms back up
from 120 ms after it ends). The effects in sfx.wav (pins, taps, chime, ticks, pops) stay on top, trimmed SFX_TRIM_DB so
they sit at 04's level (01's are about 5 dB hotter), and dip SFX_DIP_DB more while a line is spoken, so the voice sits
over the bed the way it does in 04 (median 21 dB or more in the 300 Hz to 4 kHz band). The music's last hit, also in
sfx.wav, is not trimmed. Everything is mastered with one gain curve to -14 LUFS under a -2.5 dBTP true-peak ceiling, so
the AAC in the MP4 lands at or under -1 dBTP. Nobody in the loop can listen: these are measurements only.
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # launch_videos/
sys.path.insert(0, str(ROOT / 'audio' / 'reel'))
from dsp import SR, compress, db, filt, limiter_gain, lin, loudness, peaking, read, stereo, true_peak_db, write  # noqa: E402

DUCK_DB = -11.0     # 04 uses -9; 01's groove (keys, shaker, log drum) is about 1.5 dB denser in the voice band
SFX_TRIM_DB = -4.0   # sfx.wav measures -30.2 LUFS against 04's -35.1
SFX_DIP_DB = -3.0    # on-top effects, under a spoken line
VO_LUFS = -16.0
VO_PLR = 9.5
TARGET_LUFS = -14.0
CEILING = -2.5


def rms_db(x):
    return float(db(np.sqrt(np.mean(np.square(x))) + 1e-12))


def duck_curve(n, spans, depth=DUCK_DB):
    t = np.arange(n) / SR
    g = np.zeros(n)
    for s, e in spans:
        down = np.clip((t - (s - 0.1)) / 0.1, 0, 1)
        up = np.clip(1 - (t - (e + 0.12)) / 0.35, 0, 1)
        g = np.minimum(g, depth * np.minimum(down, up))
    return lin(g)


def voice_line(path):
    x = read(path)[0]
    x = filt(x, 'highpass', 90, 2)
    x = peaking(x, 220, -1.5, 0.8)   # less boom
    x = peaking(x, 3200, 2.5, 0.9)   # presence, over the keys
    x = compress(x, db(np.abs(x).max()) - 12, 4.0, 0.003, 0.1)
    x = x * lin(VO_LUFS - loudness(x))
    x = x * limiter_gain(x, VO_LUFS + VO_PLR, 0.0015, 0.05)
    return stereo(x * lin(VO_LUFS - loudness(x)))


def main():
    if not all((HERE / f).exists() for f in ('music.wav', 'sfx.wav', 'sfx_duck.wav')):
        import subprocess  # the cue and effects are not committed: make them
        subprocess.run([sys.executable, '-I', str(HERE / 'music.py')], check=True, cwd=ROOT)
    spec = json.loads((HERE / 'vo_lines.json').read_text())
    fps = spec.get('fps', 30)
    spf = SR // fps
    music = stereo(read(HERE / 'music.wav'))
    n = music.shape[1]
    pad = lambda x: np.pad(x[:, :n], ((0, 0), (0, n - x[:, :n].shape[1])))
    # The trim lifts off (over 10 frames, from frame 700) before the music's last hit, which sfx.wav also holds.
    sfx = pad(stereo(read(HERE / 'sfx.wav'))) * lin(SFX_TRIM_DB * np.clip((710 / fps - np.arange(n) / SR) * fps / 10, 0, 1))
    sfx_duck = pad(stereo(read(HERE / 'sfx_duck.wav')))

    clips = []
    for line in spec['lines']:
        x = voice_line(HERE / 'vo' / f"{line['id']}.wav")
        clips.append({**line, 'x': x, 'frames': int(np.ceil(x.shape[1] / spf))})
    spans = [(c['start'] / fps, c['start'] / fps + c['x'].shape[1] / SR) for c in clips]
    duck = duck_curve(n, spans)
    sfx = sfx * duck_curve(n, spans, SFX_DIP_DB)
    vo = np.zeros((2, n))
    for c in clips:
        s = c['start'] * spf
        m = min(c['x'].shape[1], n - s)
        vo[:, s:s + m] += c['x'][:, :m]
    mus = music * duck + sfx_duck * duck
    raw = mus + sfx + vo

    offset = TARGET_LUFS - loudness(raw)
    for _ in range(10):
        gl = limiter_gain(raw * lin(offset), CEILING)
        G = gl * lin(offset)
        L = loudness(raw * G)
        if abs(L - TARGET_LUFS) < 0.03:
            break
        offset += TARGET_LUFS - L
    mix = raw * G
    write(ROOT / 'public' / 'explainers' / '01' / 'mix.wav', mix)
    out = HERE / 'out'
    write(out / 'vo-stem.wav', vo * G)
    write(out / 'music-stem.wav', mus * G)
    write(out / 'sfx-stem.wav', sfx * G)

    score = {'button': 736}  # timing.ts BUTTON = b(46): the music's last hit; 01 has no kick stem
    rep = {'video': '01', 'voice': spec.get('voice'), 'lufs': round(float(loudness(mix)), 2), 'truePeakDbtp': round(true_peak_db(mix), 2), 'ceilingDbtp': CEILING,
           'limiterMaxDb': round(float(-db(gl.min())), 2), 'masterGainDb': round(float(offset), 2), 'clipped': int((np.abs(mix) >= 0.999).sum()),
           'duckDb': DUCK_DB, 'sfxTrimDb': SFX_TRIM_DB, 'sfxDipDb': SFX_DIP_DB, 'voLufsEachLine': VO_LUFS, 'seconds': round(n / SR, 3), 'words': sum(len(l['text'].split()) for l in spec['lines'])}
    issues = []
    for i, c in enumerate(clips):
        end = c['start'] + c['frames']
        if i + 1 < len(clips) and end > clips[i + 1]['start']:
            issues.append(f"{c['id']} runs {end - clips[i + 1]['start']} f into {clips[i + 1]['id']}")
        if c['frames'] > c['max_frames']:
            issues.append(f"{c['id']} is {c['frames'] - c['max_frames']} f over its max_frames")
        if end * spf > n:
            issues.append(f"{c['id']} runs past the end")
    if score.get('button') and clips[-1]['start'] + clips[-1]['frames'] > score['button']:
        issues.append(f"the last line runs {clips[-1]['start'] + clips[-1]['frames'] - score['button']} f past the music's last hit")
    gaps = [clips[i + 1]['start'] - (c['start'] + c['frames']) for i, c in enumerate(clips[:-1])]
    rep['voiceLines'] = {'issues': issues, 'smallestGapFrames': min(gaps) if gaps else None,
                         'lines': [{'id': c['id'], 'start': c['start'], 'frames': c['frames'], 'max': c['max_frames']} for c in clips]}
    band = lambda x: filt(x.mean(axis=0), 'bandpass', [300, 4000], 4)
    v, bg = band(vo * G), band((mus + sfx) * G)
    per = []
    worst = []
    for c in clips:
        a, b = c['start'] * spf, (c['start'] + c['frames']) * spf
        per.append(round(rms_db(v[a:b]) - rms_db(bg[a:b]), 1))
        w = int(0.05 * SR)
        segs = [(rms_db(v[s:s + w]) - rms_db(bg[s:s + w])) for s in range(a, b - w, w) if rms_db(v[s:s + w]) > rms_db(v[a:b]) - 10]
        worst += segs
    rep['voiceOverBedDb'] = {'perLine': per, 'lowest': min(per), 'median': float(np.median(per)), 'worst50msP10': round(float(np.percentile(worst, 10)), 1)}
    um, m = music.mean(axis=0), music.mean(axis=0) * duck
    d = [rms_db(um[c['start'] * spf + int(0.1 * SR): c['start'] * spf + int(0.4 * SR)]) - rms_db(m[c['start'] * spf + int(0.1 * SR): c['start'] * spf + int(0.4 * SR)])
         for c in clips if c['start'] * spf > int(0.5 * SR)]
    rep['duckMeasuredDb'] = round(float(np.median(d)), 1) if d else None
    rep['sub30Dbfs'] = round(rms_db(filt(mix.mean(axis=0), 'lowpass', 30, 8)), 1)
    rep['over5kDbfs'] = round(rms_db(filt(mix.mean(axis=0), 'highpass', 5000, 8)), 1)
    if score.get('button'):
        b0 = int(round(score['button'] / fps * SR))
        rep['ending'] = {'hitOverBreakDb': round(rms_db(mix[:, b0: b0 + int(0.15 * SR)]) - rms_db(mix[:, b0 - int(0.2 * SR): b0 - int(0.02 * SR)]), 1),
                         'tailDbfs': round(rms_db(mix[:, -int(0.05 * SR):]), 1)}
    (HERE / 'mix_report.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: rep[k] for k in ['lufs', 'truePeakDbtp', 'limiterMaxDb', 'clipped', 'duckMeasuredDb', 'voiceOverBedDb', 'ending'] if k in rep}))
    for i in issues:
        print('ISSUE', i)
    sys.exit(1 if issues else 0)


if __name__ == '__main__':
    main()
