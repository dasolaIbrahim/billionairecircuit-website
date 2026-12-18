"""Explainer 02 (BOOK A COURT): the music and the effects, made in code, for audio/explainers/revoice.py to mix.

    python3 -I audio/explainers/02/score.py
    python3 audio/explainers/02/vo.py                                   # the Kokoro takes, vo/<id>.wav
    python3 audio/explainers/revoice.py --video 02 --mix-only --no-mux  # -> public/explainers/02/mix.wav

Reads the clock, the harmony and the effect cues from src/explainers/v2_book_a_court/timing.ts (through Node, so the
picture and the sound share one clock). Writes, at 48 kHz, full length, nothing ducked and nothing mastered:

    music.wav      the groove
    sfx.wav        the effects that stay on top of the voice (taps, the confirm chime, pings, pops)
    sfx_duck.wav   the effects that duck with the music under the voice (the rise, the field flips)

revoice.py's mix ducks the music 9 dB under every line, levels each line to -16 LUFS and masters the sum to -14 LUFS
under a -2.5 dBTP ceiling. Re-voicing (another voice, the same vo_lines.json) needs only that last command.

The groove: amapiano at 116 BPM in E flat major, nothing sampled, everything from sines and noise.
- A two-beat pickup on Cm9 under "Three taps": a keys swell and the shaker rising.
- An intro bar under the hook: keys on a 3-3-2 (tresillo) rhythm, shaker, claps, and a log drum fill into the drop.
- The drop with the phone: a skipping kick (1, the "a" of 2, 3), the log drum (a pitched, driven knock whose pitch
  falls into each note, sliding down an octave or a fourth on the long ones), claps on 2 and 4, a rim on the last
  eighth, swung shaker sixteenths, off-beat hats and the keys.
- From the split, a plucked lead in E flat pentatonic (a marimba-like FM pluck) answers the voice.
- From Booked (on the tonic, E flat maj9), the log drum gets busier and a pad comes in.
- The end bar on B flat (9sus4 to 13), the groove gating out two sixteenths early, and a button on E flat that rings.
Harmony per bar: Cm9 | Abmaj9 Bb13 Gm7 Cm9 | Abmaj9 Ebmaj9 Cm9 | Abmaj9 Fm9 | Bb9sus4-Bb13 | Ebmaj9.
Nobody listened: every check is a measurement (revoice.py writes mix_report.json).
"""

import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

HERE = Path(__file__).resolve().parent          # audio/explainers/02/
ROOT = HERE.parents[2]                          # launch_videos/
SR = 48000
rng = np.random.default_rng(116)                # fixed: the same track every run


def timing():
    url = (ROOT / 'src' / 'explainers' / 'v2_book_a_court' / 'timing.ts').as_uri()
    js = f"import({json.dumps(url)}).then(m => console.log(JSON.stringify(m)))"
    out = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


T = timing()
FPS, BPM, FRAMES = T['FPS'], T['BPM'], T['FRAMES']
SPF = SR // FPS
N = FRAMES * SPF
BEAT_S = 60.0 / BPM                              # the exact grid, in seconds
STEP_S = BEAT_S / 4
BAR_S = 4 * BEAT_S
BAR0_S = T['BAR0_BEATS'] * BEAT_S
K_DROP = (T['DROP_BEATS'] - T['BAR0_BEATS']) // 4
K_BUTTON = (T['BUTTON_BEATS'] - T['BAR0_BEATS']) // 4
K_END = K_BUTTON - 1                             # the V bar
beat_bar = lambda beats: int((beats - T['BAR0_BEATS']) // 4)
K_LEAD = beat_bar(round(T['SPLIT_AT'] / T['BEAT']))   # the lead from the split's bar
K_BUSY = beat_bar(round(T['TAP3'] / T['BEAT']))       # busier from Booked
SWING = 0.14 * STEP_S
GATE_STEP = 14
HARMONY = T['HARMONY']
assert len(HARMONY) == K_END + 1 and HARMONY[-1] == 'V', 'a chord for every bar, V on the end bar'


def at(k, step, swing=True):
    """The sample a sixteenth lands on: bar k from BAR0, step 0-15, odd steps swung."""
    t = BAR0_S + k * BAR_S + step * STEP_S + (SWING if swing and step % 2 else 0)
    return int(round(t * SR))


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def t_(n):
    return np.arange(n) / SR


def noise(n):
    return rng.standard_normal(n)


def filt(x, kind, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype=kind, fs=SR, output='sos'), x, axis=-1)


def stereo(x):
    return np.vstack([x, x]) if x.ndim == 1 else x


def lin(d):
    return 10 ** (d / 20)


def loudness(x):
    import pyloudnorm
    return pyloudnorm.Meter(SR).integrated_loudness(stereo(x).T)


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


# ---------------------------------------------------------------- instruments

def kick():
    n = int(0.3 * SR); t = t_(n)
    f = 49 + 120 * np.exp(-t / 0.026)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.001) * np.exp(-t / 0.12)
    click = filt(noise(n), 'bandpass', [2200, 6500]) * np.exp(-t / 0.0016) * 0.12
    return fade_tail(x + click)


def logdrum(m, steps, slide=0.0):
    """A pitched, driven knock: a sine and its second harmonic, the pitch falling 8 semitones into the note in about
    10 ms and sliding `slide` semitones over a long note, through a tanh drive, with a short wooden click."""
    dur = steps * STEP_S
    n = int((dur + 0.06) * SR); t = t_(n)
    semis = 8 * np.exp(-t / 0.011) + slide * (1 - np.exp(-t / 0.09))
    ph = 2 * np.pi * np.cumsum(hz(m) * 2 ** (semis / 12)) / SR
    x = np.sin(ph) + 0.36 * np.sin(2 * ph + 0.4)
    env = np.minimum(1, t / 0.0012) * np.exp(-t / 0.22)
    env *= np.clip(1 - (t - dur) / 0.04, 0, 1)
    y = np.tanh(2.8 * x * env) / np.tanh(2.8)
    knock = filt(noise(n), 'bandpass', [800, 2600]) * np.exp(-t / 0.0028) * 0.2
    return fade_tail(filt(y + knock, 'lowpass', 3200))


def clap():
    n = int(0.36 * SR); t = t_(n)
    env = sum(g * (t >= o) * np.exp(-np.maximum(t - o, 0) / 0.0036) for o, g in [(0, .6), (.007, .8), (.015, .9), (.024, 1)])
    env = env + 0.4 * (t >= 0.024) * np.exp(-np.maximum(t - 0.024, 0) / 0.07)
    a, b = filt(noise(n), 'bandpass', [1000, 3000]), filt(noise(n), 'bandpass', [1000, 3000])
    x = np.vstack([0.8 * a + 0.2 * b, 0.2 * a + 0.8 * b]) * env
    return x / np.abs(x).max()


def rim():
    n = int(0.08 * SR); t = t_(n)
    x = np.sin(2 * np.pi * hz(79) * t) * np.exp(-t / 0.012) + filt(noise(n), 'bandpass', [2500, 7000]) * np.exp(-t / 0.002) * 0.6
    return fade_tail(x / np.abs(x).max())


def shaker():
    n = int(0.11 * SR); t = t_(n)
    x = filt(noise(n), 'bandpass', [5000, 11500], 3) * (1 - np.exp(-t / 0.005)) * np.exp(-t / 0.028)
    return fade_tail(x / np.abs(x).max(), 5)


def hat(decay=0.05, length=0.2):
    n = int(length * SR); t = t_(n)
    x = filt(noise(n), 'highpass', 7500, 3) * np.minimum(1, t / 0.0005) * np.exp(-t / decay)
    return fade_tail(x / np.abs(x).max())


def ep(m, dur, vel):
    """An FM electric piano note, bright on the attack and round after."""
    n = int((dur + 0.4) * SR); t = t_(n)
    f = hz(m)
    idx = 1.4 * np.exp(-t / 0.18) + 0.2
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    x += 0.06 * np.exp(-t / 0.05) * np.sin(2 * np.pi * 4 * f * t)
    env = np.minimum(1, t / 0.003) * np.exp(-t / 1.0) * np.where(t < dur, 1, np.exp(-np.maximum(t - dur, 0) / 0.08))
    return fade_tail(x * env * vel)


def pluck(m, vel=1.0):
    """A marimba-like pluck: 1:4 FM, the index falling fast, a short body."""
    n = int(0.45 * SR); t = t_(n)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t + 1.1 * np.exp(-t / 0.03) * np.sin(2 * np.pi * 4 * f * t))
    x += 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.05)
    return fade_tail(x * np.minimum(1, t / 0.002) * np.exp(-t / 0.16) * vel)


def pad_note(m, dur):
    n = int((dur + 0.5) * SR); t = t_(n)
    out = np.zeros((2, n))
    for c, det in enumerate([-0.08, 0.08]):
        f = hz(m + det)
        out[c] = sum(np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.28)) / h for h in range(1, 7))
    env = np.minimum(1, t / 0.3) * np.where(t < dur, 1, np.exp(-np.maximum(t - dur, 0) / 0.2))
    return filt(out * env, 'lowpass', 1000)


def room(rt60=1.0, length=1.5):
    n = int(length * SR); t = t_(n)
    ir = np.zeros((2, n))
    for c in range(2):
        tail = filt(noise(n) * np.exp(-6.91 * t / rt60) * np.minimum(1, t / 0.01), 'lowpass', 5500)
        for d, g in [(0.012, 0.5), (0.021, 0.35), (0.031, 0.28), (0.043, 0.2)]:
            tail[int((d + 0.003 * c) * SR)] += g
        ir[c] = tail
    return ir / np.sqrt((ir ** 2).sum(axis=1, keepdims=True))


def reverb(x, ir, wet):
    x = stereo(x)
    return wet * np.vstack([signal.fftconvolve(x[c], ir[c])[: x.shape[-1]] for c in range(2)])


# ---------------------------------------------------------------- harmony

CHORDS = {   # log drum root (MIDI), third above it, and the keys' rootless voicing
    'Eb': {'root': 39, 'third': 43, 'keys': [55, 58, 62, 65]},    # Ebmaj9: G Bb D F
    'Cm': {'root': 36, 'third': 39, 'keys': [55, 58, 62, 63]},    # Cm9: G Bb D Eb
    'Ab': {'root': 32, 'third': 36, 'keys': [55, 58, 60, 63]},    # Abmaj9: G Bb C Eb
    'Bb': {'root': 34, 'third': 38, 'keys': [56, 60, 62, 67]},    # Bb13: Ab C D G
    'Bbs': {'root': 34, 'third': 39, 'keys': [56, 60, 63, 65]},   # Bb9sus4: Ab C Eb F
    'Gm': {'root': 43, 'third': 46, 'keys': [53, 58, 62, 65]},    # Gm7: F Bb D F
    'Fm': {'root': 41, 'third': 44, 'keys': [56, 60, 63, 67]},    # Fm9: Ab C Eb G
}


def chord(k, step=0):
    if k < 0:
        return 'Cm'
    if k >= K_BUTTON:
        return 'Eb'
    c = HARMONY[k]
    if c == 'V':
        return 'Bbs' if step < 8 else 'Bb'
    return c


def tone(c, which):
    r = CHORDS[c]['root']
    return {'r': r, 'o': r + 12, 'f': r + 7, 't': CHORDS[c]['third'] + 12}[which]


# (step, tone, length in steps, slide, velocity): its own patterns, a 3-3-2 feel against the kick.
LOG_A = [
    [(0, 'r', 3, 0, 1.0), (3, 'r', 2, 0, .75), (6, 'o', 4, -12, .95), (11, 'f', 2, 0, .8), (14, 'r', 2, 0, .8)],
    [(0, 'r', 2, 0, 1.0), (2, 'o', 1, 0, .7), (3, 'r', 3, 0, .85), (6, 'f', 2, 0, .8), (9, 'o', 3, -5, .9), (12, 'r', 2, 0, .8), (14, 't', 2, 0, .7)],
]
LOG_B = [(0, 'r', 2, 0, 1.0), (2, 'r', 1, 0, .7), (3, 'o', 3, -12, .95), (6, 'f', 1, 0, .75), (7, 'r', 2, 0, .85), (9, 'o', 2, 0, .8),
         (11, 'o', 3, -7, .9), (14, 't', 1, 0, .75), (15, 'f', 1, 0, .7)]
LOG_END = [(0, 'r', 3, 0, 1.0), (3, 'o', 3, -12, .9), (6, 'f', 2, 0, .8), (8, 'r', 2, 0, .85), (10, 'o', 2, -5, .85), (12, 'r', 2, 0, .8)]
LOG_FILL = [(12, 'r', 1, 0, .6), (13, 'f', 1, 0, .65), (14, 'o', 1, 0, .7), (15, 'o', 1, -12, .8)]
KEYS = [(0, 3, .9), (6, 3, .8), (12, 2, .75)]                 # tresillo: 3 + 3 + 2 eighths
KEYS_B = [(0, 3, .9), (6, 2, .75), (10, 2, .7), (12, 3, .8)]
# The lead, two bars, E flat pentatonic (Eb F G Bb C), answering on the off-beats.
LEAD = [[(2, 82, .8), (5, 84, .7), (8, 87, .9), (11, 84, .7), (14, 82, .75)],
        [(2, 79, .8), (5, 82, .7), (7, 84, .75), (10, 82, .7), (13, 79, .65)]]
SHAKE = [.45, .35, .8, .4, .5, .35, .85, .45, .45, .35, .8, .4, .5, .38, .95, .5]


def music():
    g = {k: np.zeros((2, N)) for k in ['kick', 'log', 'clap', 'rim', 'shaker', 'hat', 'keys', 'lead', 'pad']}
    button = np.zeros((2, N))
    K, CL, RM, SH = kick(), clap(), rim(), [shaker() for _ in range(6)]
    H1, H2 = hat(), hat(0.08, 0.3)
    gate = at(K_END, GATE_STEP, swing=False)
    ok = lambda s: s < gate

    # The pickup: a Cm9 swell and the shaker rising under "Three taps".
    pick = int(BAR0_S * SR)
    for m in CHORDS['Cm']['keys']:
        x = ep(m, BAR0_S + 0.05, 0.55)
        x[:pick] *= np.linspace(0.2, 1, pick) ** 2
        place(g['keys'], x, 0, pan=-0.1)
    for s in range(-8, 0):
        st = int(round((BAR0_S + s * STEP_S + (SWING if s % 2 else 0)) * SR))
        if st >= 0:
            place(g['shaker'], SH[s % 6], st, 0.3 + 0.08 * (s + 8), pan=0.3)

    for k in range(0, K_END + 1):
        intro = k < K_DROP
        busy = k >= K_BUSY
        for s, ln, v in (KEYS_B if busy else KEYS):
            st = at(k, s)
            if not ok(st):
                continue
            c = chord(k, s)
            dur = min(ln * STEP_S * 2, (gate - st) / SR)
            for i, m in enumerate(CHORDS[c]['keys']):
                place(g['keys'], ep(m, dur, v * (0.8 if intro else 1)), st + int(i * 0.005 * SR), pan=-0.18 + 0.12 * i)
        for s in range(16):
            st = at(k, s)
            if ok(st):
                place(g['shaker'], SH[(k * 16 + s) % 6], st, SHAKE[s] * rng.uniform(0.85, 1.1), pan=0.3)
        for s in (4, 12):
            st = at(k, s)
            if ok(st):
                place(g['clap'], CL, st, 0.65 if intro else 1)
        if intro:
            for s, w, ln, sl, v in LOG_FILL:
                place(g['log'], logdrum(tone(chord(K_DROP), w), ln, sl), at(k, s), v * 0.8)
            continue
        for s, v in ((0, 1.0), (7, 0.55), (8, 0.95)) if k % 2 == 0 else ((0, 1.0), (8, 0.95), (11, 0.5)):
            st = at(k, s, swing=False)
            if ok(st):
                place(g['kick'], K, st, v)
        st = at(k, 14)
        if ok(st):
            place(g['rim'], RM, st, 0.8 if k % 2 else 0.6, pan=0.25)
        pat = LOG_END if k == K_END else (LOG_B if busy else LOG_A[k % 2])
        for s, w, ln, sl, v in pat:
            st = at(k, s)
            if ok(st):
                ln = min(ln, (gate - st) / SR / STEP_S)
                place(g['log'], logdrum(tone(chord(k, s), w), ln, sl), st, v)
        for s in (2, 6, 10, 14):
            st = at(k, s)
            if ok(st):
                place(g['hat'], H1 if s % 4 else H2, st, (0.8 if busy else 0.55) * rng.uniform(0.9, 1.05), pan=-0.35)
        if k >= K_LEAD and k < K_END:
            for s, m, v in LEAD[(k - K_LEAD) % 2]:
                st = at(k, s)
                if ok(st):
                    place(g['lead'], pluck(m, v), st, pan=0.2)
        if busy and k < K_END:
            for m in CHORDS[chord(k)]['keys']:
                place(g['pad'], pad_note(m - 12, BAR_S - 0.05), at(k, 0, swing=False))

    # The button: E flat, all together, then the room.
    b0 = at(K_BUTTON, 0, swing=False)
    place(button, K, b0, 1.1)
    place(button, logdrum(tone('Eb', 'o'), 6, -12), b0, 1.1)
    place(button, CL, b0, 0.9)
    place(button, hat(0.22, 0.7), b0, 0.6, pan=-0.2)
    for i, m in enumerate([51] + CHORDS['Eb']['keys'] + [70]):
        place(button, ep(m, 0.5, 0.95), b0 + int(i * 0.006 * SR), pan=-0.2 + 0.07 * i)
    place(button, pluck(87, 0.8), b0 + int(0.02 * SR), pan=0.2)

    gains = {'kick': lin(-7), 'log': lin(-6.5), 'clap': lin(-15), 'rim': lin(-22), 'shaker': lin(-24), 'hat': lin(-27), 'keys': lin(-17),
             'lead': lin(-19), 'pad': lin(-30)}
    sends = {'kick': 0, 'log': 0.04, 'clap': 0.35, 'rim': 0.2, 'shaker': 0.1, 'hat': 0.08, 'keys': 0.22, 'lead': 0.3, 'pad': 0.25}
    ir = room()
    dry = sum(g[k] * gains[k] for k in g)
    wet = reverb(sum(g[k] * gains[k] * sends[k] for k in g), ir, 1.0)
    trem = 1 + 0.16 * np.sin(2 * np.pi * np.arange(N) / (2 * BEAT_S * SR))   # suitcase tremolo, a cycle every 2 beats
    dry[0] += g['keys'][0] * gains['keys'] * (trem - 1)
    dry[1] -= g['keys'][1] * gains['keys'] * (trem - 1)
    bt = button * lin(-7)
    bt = bt + reverb(bt, room(0.9, 1.2), 0.4)
    hp = lambda x: filt(x, 'highpass', 32, 4)
    return hp(dry + wet), hp(bt)


# ---------------------------------------------------------------- effects, in E flat major

PENT = [75, 77, 79, 82, 84, 87, 89, 91, 94, 96]   # Eb5 F5 G5 Bb5 C6 Eb6 F6 G6 Bb6 C7


def bell(notes, length, decay=0.3):
    out = np.zeros(int(length * SR))
    for d, m in notes:
        n = len(out) - int(d * SR); t = t_(n); f = hz(m)
        out[int(d * SR):] += (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.12)
                              + 0.08 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.04)) * np.exp(-t / decay) * np.minimum(1, t / 0.002)
    return fade_tail(out)


def sfx(sound, idx):
    """An effect and its peak level in dB before the mix."""
    if sound == 'slam':      # the 3 slamming in: a low thud on E flat and a short burst of air
        n = int(0.4 * SR); t = t_(n)
        f = hz(39) * (1 + 1.5 * np.exp(-t / 0.02))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.14) + filt(noise(n), 'bandpass', [400, 3000]) * np.exp(-t / 0.02) * 0.35
        return fade_tail(x * np.minimum(1, t / 0.001)), -22
    if sound == 'thump':     # COURT landing on the first downbeat
        n = int(0.5 * SR); t = t_(n)
        f = 52 + 100 * np.exp(-t / 0.03)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18) * np.minimum(1, t / 0.001)
        c = clap().mean(axis=0)
        x[:len(c)] += 0.4 * c
        return fade_tail(x), -21
    if sound == 'dot':       # the three tap marks: Eb5, G5, Bb5
        n = int(0.22 * SR); t = t_(n); m = [75, 79, 82][(idx - 1) % 3]
        x = np.sin(2 * np.pi * hz(m) * t + 0.8 * np.exp(-t / 0.02) * np.sin(2 * np.pi * 4 * hz(m) * t)) * np.exp(-t / 0.07) * np.minimum(1, t / 0.001)
        x += filt(noise(n), 'bandpass', [2000, 6000]) * np.exp(-t / 0.002) * 0.4
        return fade_tail(x), -24
    if sound == 'whoosh':    # the phone rising: a band of noise sweeping up into the drop
        n = int(0.42 * SR); t = t_(n)
        f, tt, Z = signal.stft(noise(n), SR, nperseg=1024)
        c = np.interp(tt, [0, 0.27, 0.42], [np.log(400), np.log(2800), np.log(1200)])
        band = np.exp(-((np.log(f[:, None] + 1) - c[None, :]) ** 2) / (2 * 0.5 ** 2))
        _, x = signal.istft(Z * band, SR, nperseg=1024)
        x = x[:n] * np.interp(t, [0, 0.27, 0.42], [0, 1, 0]) ** 1.6
        return x / np.abs(x).max(), -27
    if sound == 'flip':      # the field cutting: a short swish of air, left to right
        n = int(0.2 * SR); t = t_(n)
        x = filt(noise(n), 'bandpass', [1500, 7000]) * np.interp(t, [0, 0.03, 0.2], [0, 1, 0]) ** 2
        pan = np.interp(t, [0, 0.2], [-0.5, 0.5]); th = (pan + 1) * np.pi / 4
        x = x / np.abs(x).max()
        return np.vstack([x * np.cos(th), x * np.sin(th)]) * np.sqrt(2), -30
    if sound == 'tap':       # a finger on glass
        n = int(0.07 * SR); t = t_(n)
        x = filt(noise(n), 'bandpass', [1800, 6500]) * np.exp(-t / 0.0022) * 0.8 + np.sin(2 * np.pi * hz(87) * t) * np.exp(-t / 0.012) * 0.35
        return fade_tail(x, 5), -22
    if sound == 'row':       # a row landing: Eb5 G5 Bb5 C6
        n = int(0.12 * SR); t = t_(n); m = [75, 79, 82, 84][(idx - 1) % 4]
        x = np.sin(2 * np.pi * hz(m) * t) * np.exp(-t / 0.035) + filt(noise(n), 'bandpass', [1500, 5000]) * np.exp(-t / 0.002) * 0.3
        return fade_tail(x * np.minimum(1, t / 0.0005)), -30
    if sound == 'player':    # the ten players filling in, up the pentatonic
        n = int(0.08 * SR); t = t_(n); m = PENT[(idx - 1) % len(PENT)]
        x = np.sin(2 * np.pi * hz(m) * t) * np.exp(-t / 0.025) * np.minimum(1, t / 0.0005)
        return fade_tail(x), -32
    if sound == 'ping':      # the share landing: Bb5 then Eb6
        return bell([(0, 82), (0.07, 87)], 0.8, 0.22), -23
    if sound == 'chime':     # Booked: Eb6 G6 Bb6, a soft bell rising, on the tap
        return bell([(0.0, 87), (0.065, 91), (0.13, 94)], 1.1, 0.38), -20
    if sound == 'pop':       # the team told
        n = int(0.12 * SR); t = t_(n)
        x = np.sin(2 * np.pi * np.cumsum(hz(79) * (1 + 0.6 * (1 - np.exp(-t / 0.02)))) / SR) * np.exp(-t / 0.04) * np.minimum(1, t / 0.001)
        return fade_tail(x), -27
    if sound == 'notify':    # the reminder: G5 then Eb6
        return bell([(0, 79), (0.09, 87)], 0.75, 0.24), -22
    if sound == 'land':      # the lockup landing on the end card
        n = int(0.6 * SR); t = t_(n)
        f = 55 + 70 * np.exp(-t / 0.04)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.2) * np.minimum(1, t / 0.001)
        x += bell([(0.02, 94)], 0.6, 0.18)[:n] * 0.3
        return fade_tail(x), -23
    raise ValueError(sound)


def write(path, x):
    sf.write(str(path), stereo(x).T.astype(np.float32), SR, subtype='PCM_24')


def main():
    groove, button = music()
    groove = groove * lin(-22.5 - loudness(groove))           # the bed, 6.5 LU under the voice before ducking
    peak = np.abs(groove).max()
    button = button * (peak * lin(1) / np.abs(button).max())  # the last hit as hard as a downbeat, and no harder
    mus = groove + button
    tail = int(0.3 * SR)
    mus[:, -tail:] *= np.linspace(1, 0, tail) ** 2
    top, duck = np.zeros((2, N)), np.zeros((2, N))
    idx = {}
    for cue in T['SFX']:
        idx[cue['sound']] = idx.get(cue['sound'], 0) + 1
        x, level = sfx(cue['sound'], idx[cue['sound']])
        x = stereo(np.asarray(x, dtype=np.float64))
        x = x * lin(level) / np.abs(x).max()
        place(duck if cue.get('duck') else top, x, cue['at'] * SPF)
    write(HERE / 'music.wav', mus)
    write(HERE / 'sfx.wav', top)
    write(HERE / 'sfx_duck.wav', duck)
    print(f"music {loudness(mus):.1f} LUFS, peak {20 * np.log10(np.abs(mus).max()):.1f} dBFS; {len(T['SFX'])} effects; "
          f"{N / SR:.2f} s at {BPM} BPM, {T['KEY']}; lead from bar {K_LEAD}, busy from bar {K_BUSY}, button bar {K_BUTTON}")


if __name__ == '__main__':
    main()
