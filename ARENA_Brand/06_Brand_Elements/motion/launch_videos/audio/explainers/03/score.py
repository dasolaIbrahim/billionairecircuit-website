"""Video 3's music and effects, made in code: an original amapiano groove in A minor at 112.5 BPM, and the effects on
picture events, written as the three beds audio/explainers/revoice.py expects (full length, 48 kHz, not ducked, not
mastered). mix.py then lays the voice over them and masters.

    python3 -I audio/explainers/03/score.py     # music.wav, sfx.wav, sfx_duck.wav and out/kick-stem.wav here
    python3 -I audio/explainers/03/mix.py       # the master: public/explainers/03/mix.wav

The clock, the harmony and every effect cue come from src/explainers/v3_tournament/timing.ts (read through Node), so
the picture and the sound share one grid: 16 frames a beat at 30 fps.

The groove, punchier than the hero reel's for the kinetic type:
- a two-beat pickup on E7sus4 under "Run your own tournament", the four hook words each hit with a whoosh and a low
  knock (effects), then an intro bar of filtered keys, rim and shaker with a log-drum fill and a riser into the drop;
- the drop with the map: four-on-the-floor kick with a pushed kick on the last sixteenth of every other bar, the log
  drum (a pitched, saturated knock that falls into each note and slides on the long ones) on its own syncopated
  figures, claps on 2 and 4 doubled by a rim, swung shaker sixteenths, off-beat open hats, congas and keys stabs in
  Am9 Fmaj9 Dm9 E7sus4-E7;
- from the bracket on, a busier log drum, a 16th hat run and a pad;
- the end card on V, the groove gating out two sixteenths before the last hit: Am(add9) on everything, ringing out.
Everything is synthesised here from sines and noise; nothing is sampled.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'audio' / 'reel'))
from dsp import SR, compress, filt, lin, loudness, stereo, true_peak_db, write  # noqa: E402  (shared, read-only)

rng = np.random.default_rng(303)  # fixed: the same track every run


def timing():
    url = (ROOT / 'src' / 'explainers' / 'v3_tournament' / 'timing.ts').as_uri()
    js = f"import({json.dumps(url)}).then(m => console.log(JSON.stringify(m)))"
    out = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


T = timing()
FPS, BEAT, FRAMES = T['FPS'], T['BEAT'], T['FRAMES']
SPF = SR // FPS
N = FRAMES * SPF
BAR0, DROP, END, BUTTON = T['BAR0'], T['DROP'], T['END'], T['BUTTON']
BAR, STEP = 4 * BEAT, BEAT / 4
SWING = 0.16 * STEP
assert BEAT == int(BEAT) and (DROP - BAR0) % BAR == 0 and (END - BAR0) % BAR == 0 and (BUTTON - BAR0) % BAR == 0
bar_of = lambda f: (f - BAR0) // BAR
K_DROP, K_BUSY, K_END, K_BUTTON = bar_of(DROP), bar_of(T['SCENES']['bracket'][0] + BEAT), bar_of(END), bar_of(BUTTON)
GATE_STEP = 14
GROOVE_LUFS = -22.5  # the music on its own, before the voice; mix.py masters the sum


def at(k, step, swing=True):
    f = BAR0 + k * BAR + step * STEP + (SWING if swing and step % 2 else 0)
    return int(round(f * SPF))


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def t_(n):
    return np.arange(n) / SR


def place(bus, x, start, gain=1.0, pan=0.0):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        th = (pan + 1) * np.pi / 4
        x = np.vstack([x * np.cos(th), x * np.sin(th)]) * np.sqrt(2)
    if start < 0:
        x, start = x[:, -start:], 0
    n = min(x.shape[1], bus.shape[1] - start)
    if n > 0:
        bus[:, start:start + n] += gain * x[:, :n]


def fade_tail(x, ms=10):
    n = min(x.shape[-1], int(ms * SR / 1000))
    x[..., -n:] *= np.linspace(1, 0, n)
    return x


def noise(n):
    return rng.standard_normal(n)


# ---------------------------------------------------------------- instruments (after audio/reel/score.py, retuned)

def kick(punch=1.0):
    n = int(0.3 * SR); t = t_(n)
    f = 50 + 125 * np.exp(-t / 0.024)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.001) * np.exp(-t / 0.12)
    click = filt(noise(n), 'bandpass', [2200, 7000]) * np.exp(-t / 0.0016) * 0.16 * punch
    return fade_tail(np.tanh(1.4 * (x + click)) / np.tanh(1.4))


def logdrum(m, steps, slide=0.0):
    dur = steps * STEP / FPS
    n = int((dur + 0.06) * SR); t = t_(n)
    semis = 9 * np.exp(-t / 0.009) + slide * (1 - np.exp(-t / 0.07))
    ph = 2 * np.pi * np.cumsum(hz(m) * 2 ** (semis / 12)) / SR
    x = np.sin(ph) + 0.36 * np.sin(2 * ph + 0.5)
    env = np.minimum(1, t / 0.001) * np.exp(-t / 0.18)
    env *= np.clip(1 - (t - dur) / 0.035, 0, 1)
    y = np.tanh(3.0 * x * env) / np.tanh(3.0)
    knock = filt(noise(n), 'bandpass', [800, 2600]) * np.exp(-t / 0.0026) * 0.26
    return fade_tail(filt(y + knock, 'lowpass', 3600))


def clap():
    n = int(0.36 * SR); t = t_(n)
    env = sum(g * (t >= o) * np.exp(-np.maximum(t - o, 0) / 0.0034) for o, g in [(0, .6), (.007, .8), (.015, .9), (.023, 1)])
    env = env + 0.4 * (t >= 0.023) * np.exp(-np.maximum(t - 0.023, 0) / 0.065)
    a, b = filt(noise(n), 'bandpass', [1000, 3200]), filt(noise(n), 'bandpass', [1000, 3200])
    x = np.vstack([0.85 * a + 0.15 * b, 0.15 * a + 0.85 * b]) * env
    return x / np.abs(x).max()


def rim():
    n = int(0.08 * SR); t = t_(n)
    x = np.sin(2 * np.pi * hz(81) * t) * np.exp(-t / 0.012) * 0.6 + filt(noise(n), 'bandpass', [1800, 5200]) * np.exp(-t / 0.004)
    return fade_tail(x / np.abs(x).max(), 4)


def shaker():
    n = int(0.11 * SR); t = t_(n)
    x = filt(noise(n), 'bandpass', [4800, 11500], 3) * (1 - np.exp(-t / 0.005)) * np.exp(-t / 0.028)
    return fade_tail(x / np.abs(x).max(), 5)


def hat(decay=0.07, length=0.28):
    n = int(length * SR); t = t_(n)
    x = filt(noise(n), 'highpass', 7200, 3) * np.minimum(1, t / 0.0005) * np.exp(-t / decay)
    return fade_tail(x / np.abs(x).max())


def conga(m):
    n = int(0.24 * SR); t = t_(n)
    f = hz(m) * (1 + 0.5 * np.exp(-t / 0.006))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.0005) * np.exp(-t / 0.065)
    x += filt(noise(n), 'bandpass', [1000, 3500]) * np.exp(-t / 0.004) * 0.18
    return fade_tail(x)


def ep(m, dur, vel):
    n = int((dur + 0.45) * SR); t = t_(n)
    f = hz(m)
    idx = 1.6 * np.exp(-t / 0.18) + 0.22
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    x += 0.07 * np.exp(-t / 0.06) * np.sin(2 * np.pi * 4 * f * t)
    env = np.minimum(1, t / 0.003) * np.exp(-t / 1.0) * np.where(t < dur, 1, np.exp(-np.maximum(t - dur, 0) / 0.08))
    return fade_tail(x * env * vel)


def pad_note(m, dur):
    n = int((dur + 0.5) * SR); t = t_(n)
    out = np.zeros((2, n))
    for c, det in enumerate([-0.08, 0.08]):
        f = hz(m + det)
        out[c] = sum(np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.28)) / h for h in range(1, 7))
    env = np.minimum(1, t / 0.3) * np.where(t < dur, 1, np.exp(-np.maximum(t - dur, 0) / 0.18))
    return filt(out * env, 'lowpass', 1000)


def room(rt60=1.0, length=1.5):
    n = int(length * SR); t = t_(n)
    ir = np.zeros((2, n))
    for c in range(2):
        tail = filt(noise(n) * np.exp(-6.91 * t / rt60) * np.minimum(1, t / 0.012), 'lowpass', 5200)
        for d, g in [(0.011, 0.5), (0.019, 0.35), (0.029, 0.3), (0.041, 0.22)]:
            tail[int((d + 0.003 * c) * SR)] += g
        ir[c] = tail
    return ir / np.sqrt((ir ** 2).sum(axis=1, keepdims=True))


def reverb(x, ir, wet):
    return wet * np.vstack([signal.fftconvolve(stereo(x)[c], ir[c])[: x.shape[-1]] for c in range(2)])


# ---------------------------------------------------------------- the score

CHORDS = {
    'Am': {'root': 45, 'third': 48, 'keys': [60, 64, 67, 71]},    # Am9: C E G B over A
    'F': {'root': 41, 'third': 45, 'keys': [57, 60, 64, 67]},     # Fmaj9: A C E G over F
    'Dm': {'root': 38, 'third': 41, 'keys': [57, 60, 64, 65]},    # Dm9: A C E F over D
    'Esus': {'root': 40, 'third': 45, 'keys': [57, 59, 62, 64]},  # E7sus4: A B D E over E
    'E': {'root': 40, 'third': 44, 'keys': [56, 59, 62, 64]},     # E7: G# B D E over E
    'Aadd9': {'root': 45, 'third': 48, 'keys': [57, 60, 64, 71]}, # the last hit: A C E B
}
HARMONY = T['HARMONY']
assert len(HARMONY) == K_END + 1 and HARMONY[-1] == 'V'


def chord(k, step=0):
    if k < 0:
        return 'Esus'  # the pickup
    if k >= K_BUTTON:
        return 'Aadd9'
    c = HARMONY[k]
    if c in ('V', 'E'):
        return 'Esus' if step < 8 else 'E'
    return c


def tone(c, which):
    r = CHORDS[c]['root']
    return {'r': r, 'o': r + 12, 'f': r + 7, 't': CHORDS[c]['third'] + 12}[which]


# (step, tone, length in steps, slide in semitones, velocity): the log drum's figures
LOG_A = [
    [(0, 'r', 2, 0, 1.0), (3, 'o', 3, -12, .9), (6, 'r', 1, 0, .75), (7, 'f', 2, 0, .85), (10, 'r', 2, 0, .9), (13, 'o', 3, -7, .85)],
    [(0, 'r', 3, 0, 1.0), (3, 'r', 1, 0, .7), (4, 'f', 2, 0, .8), (8, 'o', 2, -12, .9), (11, 't', 2, 0, .8), (14, 'r', 2, 0, .85)],
]
LOG_B = [(0, 'r', 2, 0, 1.0), (2, 'o', 1, 0, .7), (3, 'r', 2, 0, .85), (6, 'o', 3, -12, .95), (9, 'f', 1, 0, .75), (10, 'r', 2, 0, .9),
         (12, 'o', 1, 0, .7), (13, 't', 2, -5, .85), (15, 'r', 1, 0, .75)]
LOG_END = [(0, 'r', 3, 0, 1.0), (3, 'o', 2, -12, .9), (6, 'f', 2, 0, .8), (8, 'r', 2, 0, .85), (10, 'o', 2, -7, .85), (12, 'r', 2, 0, .8)]
LOG_FILL = [(12, 'r', 1, 0, .6), (13, 'r', 1, 0, .65), (14, 'f', 1, 0, .75), (15, 'o', 1, -12, .85)]
KEYS = [[(0, 2, .9), (3, 1, .65), (6, 2, .8), (8, 1, .6), (11, 3, .85)],
        [(2, 2, .8), (6, 1, .65), (8, 2, .85), (12, 2, .7), (14, 2, .65)]]
CONGA_A = [(5, 64, .55), (9, 60, .5), (15, 67, .55)]
CONGA_B = [(1, 64, .45), (5, 67, .6), (9, 60, .5), (11, 64, .45), (15, 67, .6)]
SHAKE = [.55, .35, .9, .4, .5, .35, .95, .45, .55, .35, .9, .4, .5, .38, 1.0, .5]


def music():
    """Returns (music, kick stem): the groove and the last hit, unducked and unmastered."""
    g = {k: np.zeros((2, N)) for k in ['kick', 'log', 'clap', 'rim', 'shaker', 'hat', 'conga', 'keys', 'pad', 'riser']}
    button = np.zeros((2, N))
    K, KS, CL, RM, SH, CG = kick(), kick(0.6), clap(), rim(), [shaker() for _ in range(6)], {}
    hat_o, hat_c = hat(0.08), hat(0.025, 0.12)
    gate = at(K_END, GATE_STEP, swing=False)
    ok = lambda s: s < gate

    # The pickup: keys swelling on V under the hook words.
    pick = BAR0 / FPS
    for m in CHORDS['Esus']['keys']:
        x = ep(m, pick + 0.05, 0.5)
        x[: int(pick * SR)] *= np.linspace(0.2, 1, int(pick * SR)) ** 2
        place(g['keys'], x, 0, pan=-0.1)

    for k in range(0, K_END + 1):
        intro, busy = k < K_DROP, k >= K_BUSY
        for s, ln, v in KEYS[k % 2]:
            st = at(k, s)
            if not ok(st):
                continue
            c = chord(k, s)
            dur = min(ln * STEP / FPS, (gate - st) / SR)
            for i, m in enumerate(CHORDS[c]['keys']):
                place(g['keys'], ep(m, dur, v * (0.75 if intro else 1)), st + int(i * 0.004 * SR), pan=-0.15 + 0.1 * i)
        for s in range(16):
            st = at(k, s)
            if ok(st):
                place(g['shaker'], SH[(k * 16 + s) % 6], st, SHAKE[s] * rng.uniform(0.85, 1.1) * (0.7 if intro else 1), pan=0.35)
        for s in (4, 12):
            st = at(k, s)
            if ok(st):
                place(g['clap'], CL, st, 0.5 if intro else 1)
                place(g['rim'], RM, st, 0.5)
        for s in (7, 15) if not intro else ():
            st = at(k, s)
            if ok(st):
                place(g['rim'], RM, st, 0.3 * rng.uniform(0.85, 1.1), pan=0.25)
        if intro:
            for s, w, ln, sl, v in LOG_FILL:
                place(g['log'], logdrum(tone(chord(K_DROP), w), ln, sl), at(k, s), v * 0.8)
            # a riser into the drop: noise opening up over the bar
            n = BAR * SPF; t = t_(n)
            f, tt, Z = signal.stft(noise(n), SR, nperseg=1024)
            c = np.interp(tt, [0, n / SR], [np.log(400), np.log(6000)])
            band = np.exp(-((np.log(f[:, None] + 1) - c[None, :]) ** 2) / (2 * 0.6 ** 2))
            _, x = signal.istft(Z * band, SR, nperseg=1024)
            x = x[:n] * (t / t[-1]) ** 2.2
            place(g['riser'], x / np.abs(x).max(), at(k, 0, False), pan=0.0)
            continue
        kicks = (0, 4, 8, 12, 15) if k % 2 else (0, 4, 8, 12)
        for s in kicks:
            st = at(k, s, swing=False)
            if ok(st):
                place(g['kick'], K if s != 15 else KS, st, 1.0 if s in (0, 8) else 0.88 if s != 15 else 0.6)
        pat = LOG_END if k == K_END else (LOG_B if busy else LOG_A[k % 2])
        for s, w, ln, sl, v in pat:
            st = at(k, s)
            if ok(st):
                ln = min(ln, (gate - st) / SPF / STEP)
                place(g['log'], logdrum(tone(chord(k, s), w), ln, sl), st, v)
        for s in (2, 6, 10, 14):
            st = at(k, s)
            if ok(st):
                place(g['hat'], hat_o, st, (0.85 if busy else 0.6) * rng.uniform(0.9, 1.05), pan=-0.4)
        if busy:
            for s in range(16):
                st = at(k, s)
                if ok(st) and s % 4 != 2:
                    place(g['hat'], hat_c, st, 0.28 * SHAKE[s] * rng.uniform(0.85, 1.1), pan=0.45)
        for s, m, v in (CONGA_B if busy else CONGA_A):
            st = at(k, s)
            if ok(st):
                CG.setdefault(m, conga(m))
                place(g['conga'], CG[m], st, v * rng.uniform(0.9, 1.05), pan=0.5 if m >= 64 else -0.5)
        if busy and k < K_END:
            for m in CHORDS[chord(k)]['keys']:
                place(g['pad'], pad_note(m - 12, BAR / FPS - 0.05), at(k, 0, swing=False))

    # The last hit: the tonic on everything, then the room.
    b0 = at(K_BUTTON, 0, swing=False)
    place(button, K, b0, 1.1)
    place(button, logdrum(tone('Aadd9', 'r'), 5, -5), b0, 1.1)
    place(button, CL, b0, 0.9)
    place(button, hat(0.22, 0.7), b0, 0.6, pan=-0.2)
    for i, m in enumerate([57] + CHORDS['Aadd9']['keys'] + [76]):
        place(button, ep(m, 0.5, 0.95), b0 + int(i * 0.006 * SR), pan=-0.2 + 0.07 * i)

    kick_stem = g['kick'].copy()
    gains = {'kick': lin(-6.5), 'log': lin(-6.5), 'clap': lin(-14.5), 'rim': lin(-21), 'shaker': lin(-23), 'hat': lin(-26), 'conga': lin(-19),
             'keys': lin(-17), 'pad': lin(-30), 'riser': lin(-24)}
    sends = {'kick': 0, 'log': 0.04, 'clap': 0.32, 'rim': 0.2, 'shaker': 0.1, 'hat': 0.08, 'conga': 0.2, 'keys': 0.22, 'pad': 0.25, 'riser': 0.3}
    ir = room()
    dry = sum(g[k] * gains[k] for k in g)
    wet = reverb(sum(g[k] * gains[k] * sends[k] for k in g), ir, 1.0)
    bt = button * lin(-7)
    bt = bt + reverb(bt, room(0.9, 1.2), 0.4)
    hp = lambda x: filt(x, 'highpass', 32, 4)
    return hp(dry + wet), hp(bt), kick_stem * gains['kick']


# ---------------------------------------------------------------- effects, in A minor

PENT = [69, 72, 74, 76, 79, 81, 84, 86, 88, 91]  # A4 C5 D5 E5 G5 A5 C6 D6 E6 G6


def whoosh(length=0.32, lo=500, hi=3200, pan_from=0.5, pan_to=-0.5):
    n = int(length * SR); t = t_(n)
    f, tt, Z = signal.stft(noise(n), SR, nperseg=512)
    pk = length * 0.62
    c = np.interp(tt, [0, pk, length], [np.log(lo), np.log(hi), np.log(hi * 0.5)])
    band = np.exp(-((np.log(f[:, None] + 1) - c[None, :]) ** 2) / (2 * 0.5 ** 2))
    _, x = signal.istft(Z * band, SR, nperseg=512)
    x = x[:n]
    env = np.interp(t, [0, pk, length], [0, 1, 0]) ** 1.5
    x = x * env / np.abs(x * env).max()
    pan = np.interp(t, [0, length], [pan_from, pan_to])
    th = (pan + 1) * np.pi / 4
    return np.vstack([x * np.cos(th), x * np.sin(th)]) * np.sqrt(2)


def bell(m, length=0.5, decay=0.18, bright=0.25):
    n = int(length * SR); t = t_(n); f = hz(m)
    x = (np.sin(2 * np.pi * f * t) + bright * np.exp(-t / 0.03) * np.sin(2 * np.pi * 4 * f * t) + 0.12 * np.exp(-t / 0.08) * np.sin(2 * np.pi * 3 * f * t))
    return fade_tail(x * np.exp(-t / decay) * np.minimum(1, t / 0.001))


def sfx(sound, idx):
    """(signal, peak level in dB before the master)."""
    if sound == 'swish':
        # the type whoosh, with a low knock on A where the word lands (its peak is 62% in)
        x = whoosh(0.3)
        n = x.shape[1]; s0 = int(0.3 * 0.62 * SR) - int(0.01 * SR)
        t = t_(n - s0)
        knock = np.sin(2 * np.pi * np.cumsum(hz(45) * (1 + 1.2 * np.exp(-t / 0.01))) / SR) * np.exp(-t / 0.06) * 0.7
        x[:, s0:] += knock
        return x, -24
    if sound == 'draw':
        x = whoosh(0.26, 1500, 7000, -0.3, 0.3)
        return x, -33
    if sound == 'land':
        n = int(0.45 * SR); t = t_(n)
        body = np.sin(2 * np.pi * np.cumsum(hz(45) * (1 + 1.5 * np.exp(-t / 0.012))) / SR) * np.exp(-t / 0.09)
        body += 0.5 * np.sin(2 * np.pi * hz(52) * t) * np.exp(-t / 0.07)
        knock = filt(noise(n), 'bandpass', [600, 2400]) * np.exp(-t / 0.004) * 0.4
        return fade_tail(np.tanh(1.5 * (body + knock))), -21
    if sound == 'dot':
        out = np.zeros(int(0.9 * SR))
        for d, m in [(0, 88), (0.07, 93)]:  # E6 then A6
            y = bell(m, 0.9 - d, 0.26)
            out[int(d * SR): int(d * SR) + len(y)] += y
        return fade_tail(out), -24
    if sound == 'plop':
        n = int(0.16 * SR); t = t_(n); f = hz([81, 84, 86, 88][(idx - 1) % 4])
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t / 0.012))) / SR) * np.exp(-t / 0.05) * np.minimum(1, t / 0.001)
        return fade_tail(x), -27
    if sound == 'hit':
        # a score landing: a pitched low hit, a clap and an Am stab, all at once
        n = int(0.7 * SR); t = t_(n)
        low = np.sin(2 * np.pi * np.cumsum(hz(33) * (1 + 3 * np.exp(-t / 0.015))) / SR) * np.exp(-t / 0.16)
        cl = clap()[:, :n].mean(axis=0)
        cl = np.pad(cl, (0, n - len(cl)))
        stab = sum(ep(m, 0.12, 0.5)[:n] for m in [57, 60, 64, 69])
        stab = np.pad(stab, (0, n - len(stab)))
        x = np.tanh(1.2 * low) + 0.5 * cl + 0.35 * stab
        return fade_tail(x), -19
    if sound == 'ping':
        lane, j = (idx - 1) // 5, (idx - 1) % 5  # each lane's five players climb the scale, a step higher each lane
        return bell(PENT[j + lane] + 12, 0.28, 0.07, 0.35), -34
    if sound == 'chime':
        out = np.zeros(int(1.0 * SR))
        for d, m in [(0, 81), (0.06, 84), (0.12, 88)]:  # A5 C6 E6
            y = bell(m, 1.0 - d, 0.32, 0.3)
            out[int(d * SR): int(d * SR) + len(y)] += y
        return fade_tail(out), -22
    if sound == 'stamp':
        n = int(0.3 * SR); t = t_(n)
        x = np.sin(2 * np.pi * np.cumsum(hz(40) * (1 + 1.0 * np.exp(-t / 0.01))) / SR) * np.exp(-t / 0.07)
        x += filt(noise(n), 'bandpass', [500, 3000]) * np.exp(-t / 0.012) * 0.6
        return fade_tail(np.tanh(1.3 * x)), -22
    if sound == 'tick':
        n = int(0.05 * SR); t = t_(n)
        x = np.sin(2 * np.pi * hz(88 + 3 * ((idx - 1) % 2)) * t) * np.exp(-t / 0.008) * 0.6 + filt(noise(n), 'bandpass', [3000, 8000]) * np.exp(-t / 0.0015)
        return fade_tail(x, 4), -33
    if sound == 'tap':
        n = int(0.07 * SR); t = t_(n)
        x = filt(noise(n), 'bandpass', [1800, 6500]) * np.exp(-t / 0.0022) * 0.8 + np.sin(2 * np.pi * hz(88) * t) * np.exp(-t / 0.012) * 0.35
        return fade_tail(x, 5), -25
    if sound == 'crowd':
        # the winner: a crowd swelling and falling back, a dozen voices on "oh" rising, and two whistles
        n = int(2.4 * SR); t = t_(n)
        out = np.zeros((2, n))
        swell = np.interp(t, [0, 0.12, 0.42, 0.9, 2.4], [0, 0.35, 1, 0.7, 0]) ** 1.3
        for c in range(2):
            roar = filt(noise(n), 'bandpass', [280, 2600])
            babble = 1 + 0.25 * sum(np.sin(2 * np.pi * rng.uniform(2.5, 7) * t + rng.uniform(0, 6.3)) for _ in range(6)) / 6
            out[c] += roar * babble * 0.6
        for v in range(12):
            f0 = rng.uniform(140, 300)
            rise = 1 + 0.25 * np.clip(t / 0.4, 0, 1) - 0.12 * np.clip((t - 0.9) / 1.2, 0, 1)
            ph = 2 * np.pi * np.cumsum(f0 * rise * (1 + 0.02 * np.sin(2 * np.pi * rng.uniform(4.5, 6.5) * t))) / SR
            buzz = signal.sawtooth(ph)
            vo = filt(buzz, 'bandpass', [550, 850]) + 0.6 * filt(buzz, 'bandpass', [950, 1300]) + 0.25 * filt(buzz, 'bandpass', [2400, 3000])
            on = rng.uniform(0.0, 0.25)
            ve = np.clip((t - on) / 0.15, 0, 1) * np.clip((rng.uniform(1.3, 2.2) - t) / 0.4, 0, 1)
            th = (rng.uniform(-0.8, 0.8) + 1) * np.pi / 4
            out[0] += vo * ve * np.cos(th) * 0.5
            out[1] += vo * ve * np.sin(th) * 0.5
        for d, m_end, p in [(0.36, 93, -0.6), (0.84, 88, 0.6)]:  # whistles rising onto A6 and E6
            wn = int(0.55 * SR); wt = t_(wn)
            f = np.interp(wt, [0, 0.18, 0.4, 0.55], [hz(m_end) * 0.62, hz(m_end), hz(m_end), hz(m_end) * 0.85]) * (1 + 0.006 * np.sin(2 * np.pi * 7 * wt))
            w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.interp(wt, [0, 0.05, 0.4, 0.55], [0, 1, 0.8, 0]) * 0.22
            th = (p + 1) * np.pi / 4
            s = int(d * SR)
            out[0, s:s + wn] += w[: n - s] * np.cos(th)
            out[1, s:s + wn] += w[: n - s] * np.sin(th)
        out = out * swell
        return out / np.abs(out).max(), -18
    raise ValueError(sound)


def main():
    mus, button, kick_stem = music()
    k = lin(GROOVE_LUFS - loudness(mus))
    mus, kick_stem = mus * k, kick_stem * k
    mus = compress(mus, true_peak_db(mus) - 8, 2.5, 0.006, 0.15)
    k = lin(GROOVE_LUFS - loudness(mus))
    mus, kick_stem = mus * k, kick_stem * k
    button = button * lin(true_peak_db(mus) + 1 - true_peak_db(button))
    out = mus + button
    tail = int(0.3 * SR)
    out[:, -tail:] *= np.linspace(1, 0, tail) ** 2

    top, duck = np.zeros((2, N)), np.zeros((2, N))
    cues = []
    for cue in T['SFX']:
        idx = int(cue['name'].rsplit('-', 1)[-1]) if cue['name'].rsplit('-', 1)[-1].isdigit() else 1
        x, level = sfx(cue['sound'], idx)
        x = stereo(x)
        x = x * lin(level) / np.abs(x).max()
        place(duck if cue.get('duck') else top, x, cue['at'] * SPF)
        cues.append({'name': cue['name'], 'sound': cue['sound'], 'at': cue['at'], 'duck': bool(cue.get('duck'))})
    write(HERE / 'music.wav', out)
    write(HERE / 'sfx.wav', top)
    write(HERE / 'sfx_duck.wav', duck)
    write(HERE / 'out' / 'kick-stem.wav', kick_stem)
    grid = {'fps': FPS, 'bpm': T['BPM'], 'beatFrames': BEAT, 'bar0': BAR0, 'drop': DROP, 'end': END, 'button': BUTTON,
            'gate': round(at(K_END, GATE_STEP, False) / SPF, 2), 'frames': FRAMES, 'key': 'A minor',
            'kicks': sorted({round(at(k, s, False) / SPF, 3) for k in range(K_DROP, K_END + 1) for s in ((0, 4, 8, 12, 15) if k % 2 else (0, 4, 8, 12))
                             if at(k, s, False) < at(K_END, GATE_STEP, False)} | {BUTTON})}
    (HERE / 'out').mkdir(exist_ok=True)
    (HERE / 'out' / 'score.json').write_text(json.dumps({'grid': grid, 'sfx': cues}, indent=1) + '\n')
    print(f"music {loudness(out):.1f} LUFS, {true_peak_db(out):.1f} dBTP; {len(cues)} effects ({sum(c['duck'] for c in cues)} ducked)")


if __name__ == '__main__':
    main()
