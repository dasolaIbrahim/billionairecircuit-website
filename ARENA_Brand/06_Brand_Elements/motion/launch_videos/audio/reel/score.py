"""The ARENA reels' soundtrack: an original amapiano groove made in code, the effects on picture events, and the
Kokoro voice-over, mixed and mastered as one and split back into files that Remotion places.

    python3 -I audio/reel/score.py             # the 26 s reel; then python3 -I audio/reel/check.py
    python3 -I audio/reel/score.py --cut 15    # the 15 s cut-down, from timing15.ts

Reads src/product/timing.ts or timing15.ts (the clock, harmony, VO and SFX) and audio/vo/vo.json + audio/vo/lines/
(make_vo.py). Writes public/arena/sound/<cut>/{music.wav, vo/<line>.wav, sfx/<cue>.wav}, src/product/sound.json or
sound-15.json (what plays where, for ReelSound) and audio/reel/report.json or report-15.json (the mastering numbers);
stems for the checks go to audio/reel/out/<cut>/.

The groove, 112.5 BPM (16 frames a beat at 30 fps), F major, I vi ii V (Fmaj9 Dm9 Gm9 C13):
- a two-beat pickup on C9sus4 under "Game tonight?", then an intro bar of filtered keys, shaker and claps;
- the drop with the map: a soft four-on-the-floor kick, the log drum (a pitched, saturated knock with its pitch
  falling into each note and sliding on the long ones), claps on 2 and 4, swung shaker sixteenths, off-beat open hats,
  congas, and electric-piano stabs; from the booking the log drum gets busier and a pad comes in;
- the end card on V, the groove gating out two sixteenths early, and a button on the tonic (keys, log drum sliding
  down, kick, clap, hat) that rings out.
Everything is synthesised here from sines and noise; nothing is sampled. The music ducks 9 dB under the voice.
"""

import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy import signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dsp import ROOT, SR, compress, cut_arg, db, filt, lin, loudness, limiter_gain, paths, peaking, read, stereo, timing, true_peak_db, write  # noqa: E402

rng = np.random.default_rng(112)  # fixed: the same track every run

CUT = cut_arg(sys.argv)
P = paths(CUT)
T = timing(CUT)
FPS, BEAT, FRAMES = T['FPS'], T['BEAT'], T['FRAMES']
SPF = SR // FPS
N = FRAMES * SPF
BAR0, DROP, END, BUTTON = T['BAR0'], T['DROP'], T['END'], T['BUTTON']
BAR, STEP = 4 * BEAT, BEAT / 4
SWING = 0.16 * STEP  # odd sixteenths this many frames late
assert BEAT == int(BEAT) and (DROP - BAR0) % BAR == 0 and (END - BAR0) % BAR == 0 and (BUTTON - BAR0) % BAR == 0, 'drop, end and button on downbeats'
bar_of = lambda f: (f - BAR0) // BAR
K_DROP, K_BOOK, K_END, K_BUTTON = bar_of(DROP), bar_of(T['SCENES']['book'][0]), bar_of(END), bar_of(BUTTON)
GATE_STEP = 14  # the groove stops two sixteenths before the button

OUT, PUB = P['out'], P['pub']

DUCK_DB = -9.0
VO_LUFS = -16.0  # each line, before the master
VO_PLR = 9.5  # each line's true peak this far over its loudness
GROOVE_LUFS = -25.0  # the music unducked, 9 LU under the voice; under the voice it sits 18 LU down (the voice over the bed
                     # as in explainer 04: median 21 dB or more in the speech band)
TARGET_LUFS = -14.0
CEILING = -2.5  # dBTP in the files; AAC in the MP4 adds up to about 1.3 dB


def at(k, step, swing=True):
    f = BAR0 + k * BAR + step * STEP + (SWING if swing and step % 2 else 0)
    return int(round(f * SPF))


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def t_(n):
    return np.arange(n) / SR


def place(bus, x, start, gain=1.0, pan=0.0):
    """Add mono or stereo `x` into a (2, n) bus at sample `start`, equal-power panned (0 is centre at unity)."""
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
    n = min(len(x), int(ms * SR / 1000))
    x[-n:] *= np.linspace(1, 0, n)
    return x


def noise(n):
    return rng.standard_normal(n)


# ---------------------------------------------------------------- instruments

def kick():
    n = int(0.32 * SR); t = t_(n)
    f = 47 + 115 * np.exp(-t / 0.028)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.001) * np.exp(-t / 0.13)
    click = filt(noise(n), 'bandpass', [2000, 6000]) * np.exp(-t / 0.0018) * 0.12
    return fade_tail(x + click)


def logdrum(m, steps, slide=0.0):
    """The log drum: a sine with its second harmonic, the pitch dropping 9 semitones into the note in about 10 ms and
    sliding `slide` semitones over a long one, the amplitude through a tanh drive so the attack barks and the tail
    rounds off, plus a short wooden knock."""
    dur = steps * STEP / FPS
    n = int((dur + 0.06) * SR); t = t_(n)
    semis = 9 * np.exp(-t / 0.010) + slide * (1 - np.exp(-t / 0.08))
    ph = 2 * np.pi * np.cumsum(hz(m) * 2 ** (semis / 12)) / SR
    x = np.sin(ph) + 0.32 * np.sin(2 * ph + 0.6)
    env = np.minimum(1, t / 0.0012) * np.exp(-t / 0.2)
    env *= np.clip(1 - (t - dur) / 0.04, 0, 1)  # the note's end
    y = np.tanh(2.6 * x * env) / np.tanh(2.6)
    knock = filt(noise(n), 'bandpass', [700, 2400]) * np.exp(-t / 0.003) * 0.22
    return fade_tail(filt(y + knock, 'lowpass', 3400))


def clap():
    n = int(0.4 * SR); t = t_(n)
    env = sum(g * (t >= o) * np.exp(-np.maximum(t - o, 0) / 0.0038) for o, g in [(0, .65), (.008, .8), (.017, .9), (.026, 1)])
    env = env + 0.42 * (t >= 0.026) * np.exp(-np.maximum(t - 0.026, 0) / 0.075)
    a, b = filt(noise(n), 'bandpass', [900, 2800]), filt(noise(n), 'bandpass', [900, 2800])
    x = np.vstack([0.85 * a + 0.15 * b, 0.15 * a + 0.85 * b]) * env
    return x / np.abs(x).max()


def shaker():
    n = int(0.12 * SR); t = t_(n)
    x = filt(noise(n), 'bandpass', [4500, 11000], 3) * (1 - np.exp(-t / 0.006)) * np.exp(-t / 0.03)
    return fade_tail(x / np.abs(x).max(), 5)


def open_hat(decay=0.08, length=0.3):
    n = int(length * SR); t = t_(n)
    x = filt(noise(n), 'highpass', 7000, 3) * np.minimum(1, t / 0.0005) * np.exp(-t / decay)
    return fade_tail(x / np.abs(x).max())


def conga(m):
    n = int(0.25 * SR); t = t_(n)
    f = hz(m) * (1 + 0.5 * np.exp(-t / 0.006))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.0005) * np.exp(-t / 0.07)
    x += filt(noise(n), 'bandpass', [1000, 3500]) * np.exp(-t / 0.004) * 0.18
    return fade_tail(x)


def ep(m, dur, vel):
    """An FM electric piano note: 1:1 FM with the index falling from bright to round, a small bell partial at 4x."""
    n = int((dur + 0.45) * SR); t = t_(n)
    f = hz(m)
    idx = 1.5 * np.exp(-t / 0.2) + 0.22
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    x += 0.07 * np.exp(-t / 0.06) * np.sin(2 * np.pi * 4 * f * t)
    env = np.minimum(1, t / 0.003) * np.exp(-t / 1.1) * np.where(t < dur, 1, np.exp(-np.maximum(t - dur, 0) / 0.085))
    return fade_tail(x * env * vel)


def pad_note(m, dur):
    n = int((dur + 0.5) * SR); t = t_(n)
    out = np.zeros((2, n))
    for c, det in enumerate([-0.07, 0.07]):  # semitones apart, left and right
        f = hz(m + det)
        out[c] = sum(np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.28)) / h for h in range(1, 7))
    env = np.minimum(1, t / 0.35) * np.where(t < dur, 1, np.exp(-np.maximum(t - dur, 0) / 0.18))
    return filt(out * env, 'lowpass', 900)


def room(rt60=1.1, length=1.6):
    """A stereo room: decaying noise, darker as it rings, with a few early reflections."""
    n = int(length * SR); t = t_(n)
    ir = np.zeros((2, n))
    for c in range(2):
        tail = noise(n) * np.exp(-6.91 * t / rt60) * np.minimum(1, t / 0.012)
        tail = filt(tail, 'lowpass', 5200)
        for d, g in [(0.011, 0.5), (0.019, 0.35), (0.029, 0.3), (0.041, 0.22)]:
            tail[int((d + 0.003 * c) * SR)] += g
        ir[c] = tail
    return ir / np.sqrt((ir ** 2).sum(axis=1, keepdims=True))


def reverb(x, ir, wet):
    return wet * np.vstack([signal.fftconvolve(stereo(x)[c], ir[c])[: x.shape[-1]] for c in range(2)])


# ---------------------------------------------------------------- the score

CHORDS = {
    'F': {'root': 41, 'third': 45, 'keys': [57, 60, 64, 67]},      # Fmaj9: A C E G over F
    'Dm': {'root': 38, 'third': 41, 'keys': [53, 57, 60, 64]},     # Dm9: F A C E over D
    'Gm': {'root': 43, 'third': 46, 'keys': [58, 62, 65, 69]},     # Gm9: Bb D F A over G
    'C': {'root': 36, 'third': 40, 'keys': [58, 62, 64, 69]},      # C13: Bb D E A over C
    'Csus': {'root': 36, 'third': 41, 'keys': [58, 62, 65, 67]},   # C9sus4: Bb D F G over C
}
HARMONY = T['HARMONY']
assert len(HARMONY) == K_END + 1 and HARMONY[-1] == 'V', 'a chord for every bar, V on the end bar'


def chord(k, step=0):
    if k < 0:
        return 'Csus'  # the pickup
    if k >= K_BUTTON:
        return 'F'
    c = HARMONY[k]
    if c == 'V':
        return 'Csus' if step < 8 else 'C'  # the sus resolving, into the button
    return c


def tone(c, which):
    r = CHORDS[c]['root']
    return {'r': r, 'o': r + 12, 'f': r + 7, 't': CHORDS[c]['third'] + 12}[which]


# (step, tone, length in steps, slide in semitones, velocity)
LOG_A = [
    [(0, 'r', 3, 0, 1.0), (3, 'r', 2, 0, .8), (6, 'o', 3, -12, .9), (10, 'r', 2, 0, .85), (12, 'f', 2, 0, .75), (14, 'o', 2, -5, .8)],
    [(0, 'r', 2, 0, 1.0), (3, 'o', 3, -12, .9), (7, 'r', 2, 0, .8), (10, 'f', 2, 0, .8), (11, 'r', 3, 0, .85), (14, 't', 2, 0, .7)],
]
LOG_B = [(0, 'r', 2, 0, 1.0), (2, 'r', 1, 0, .7), (3, 'o', 3, -12, .95), (6, 'f', 2, 0, .8), (8, 'r', 2, 0, .85), (10, 'o', 1, 0, .75),
         (11, 'o', 3, -7, .9), (14, 'r', 1, 0, .75), (15, 't', 1, 0, .7)]
LOG_END = [(0, 'r', 3, 0, 1.0), (3, 'o', 3, -12, .9), (6, 'f', 2, 0, .8), (8, 'r', 2, 0, .85), (10, 'o', 2, -5, .85), (12, 'r', 2, 0, .8)]
LOG_FILL = [(13, 'r', 1, 0, .6), (14, 'f', 1, 0, .7), (15, 'o', 1, -12, .8)]  # the intro's last beat, into the drop
KEYS = [[(0, 3, .9), (3, 2, .7), (6, 4, .85), (10, 2, .7), (13, 3, .75)],
        [(0, 2, .9), (3, 3, .75), (7, 2, .7), (10, 4, .85), (14, 2, .65)]]
CONGA_A = [(7, 60, .6), (9, 57, .5), (15, 65, .55)]
CONGA_B = [(3, 60, .55), (7, 62, .6), (9, 57, .5), (11, 60, .45), (15, 65, .6)]
SHAKE = [.5, .35, .9, .4, .5, .35, .95, .45, .5, .35, .9, .4, .5, .38, 1.0, .5]


def music():
    """Returns (groove, button, kick stem): the groove ducks under the voice; the button does not."""
    groove = {k: np.zeros((2, N)) for k in ['kick', 'log', 'clap', 'shaker', 'hat', 'conga', 'keys', 'pad']}
    button = np.zeros((2, N))
    K, CL, SH, CG = kick(), clap(), [shaker() for _ in range(6)], {}
    hat_a, hat_b = open_hat(), open_hat()
    last = K_END  # the last groove bar
    gate = at(K_END, GATE_STEP, swing=False)

    def ok(s):
        return s < gate

    # The pickup: a keys swell on V and the shaker coming in, under "Game tonight?".
    for m in CHORDS['Csus']['keys']:
        x = ep(m, (BAR0 / FPS) + 0.05, 0.5)
        x[: int(BAR0 / FPS * SR)] *= np.linspace(0.15, 1, int(BAR0 / FPS * SR)) ** 2
        place(groove['keys'], x, 0, pan=-0.1)
    for s in range(16):
        f = BAR0 - BAR + s * STEP + (SWING if s % 2 else 0)
        if f >= 0:
            place(groove['shaker'], SH[s % 6], int(f * SPF), 0.25 + 0.6 * (f / BAR0) * SHAKE[s], pan=0.35)

    for k in range(0, last + 1):
        intro = k < K_DROP
        busy = k >= K_BOOK
        # keys: stabs, filtered darker in the intro
        for s, ln, v in KEYS[k % 2]:
            st = at(k, s)
            if not ok(st):
                continue
            c = chord(k, s)
            dur = min(ln * STEP / FPS, (gate - st) / SR)
            for i, m in enumerate(CHORDS[c]['keys']):
                place(groove['keys'], ep(m, dur, v * (0.8 if intro else 1)), st + int(i * 0.004 * SR), pan=-0.15 + 0.1 * i)
        # shaker, every sixteenth
        for s in range(16):
            st = at(k, s)
            if ok(st):
                place(groove['shaker'], SH[(k * 16 + s) % 6], st, SHAKE[s] * rng.uniform(0.85, 1.1) * (0.8 if intro else 1), pan=0.35)
        # claps on 2 and 4
        for s in (4, 12):
            st = at(k, s)
            if ok(st):
                place(groove['clap'], CL, st, 0.6 if intro else 1)
        if intro:
            for s, w, ln, sl, v in LOG_FILL:
                place(groove['log'], logdrum(tone(chord(K_DROP), w), ln, sl), at(k, s), v * 0.8)
            continue
        # kick, four on the floor
        for s in (0, 4, 8, 12):
            st = at(k, s, swing=False)
            if ok(st):
                place(groove['kick'], K, st, 1.0 if s in (0, 8) else 0.9)
        # log drum
        pat = LOG_END if k == K_END else (LOG_B if busy else LOG_A[k % 2])
        for s, w, ln, sl, v in pat:
            st = at(k, s)
            if ok(st):
                ln = min(ln, (gate - st) / SPF / STEP)
                place(groove['log'], logdrum(tone(chord(k, s), w), ln, sl), st, v)
        # open hats on the off-beats
        for s in (2, 6, 10, 14):
            st = at(k, s)
            if ok(st):
                place(groove['hat'], hat_a if s % 4 else hat_b, st, (0.85 if busy else 0.55) * rng.uniform(0.9, 1.05), pan=-0.4)
        # congas
        for s, m, v in (CONGA_B if busy else CONGA_A):
            st = at(k, s)
            if ok(st):
                CG.setdefault(m, conga(m))
                place(groove['conga'], CG[m], st, v * rng.uniform(0.9, 1.05), pan=0.5 if m >= 62 else -0.5)
        # a pad from the booking, under everything
        if busy and k < K_END:
            for m in CHORDS[chord(k)]['keys']:
                place(groove['pad'], pad_note(m - 12, BAR / FPS - 0.05), at(k, 0, swing=False))

    # The button: the tonic, all together, then the room.
    b0 = at(K_BUTTON, 0, swing=False)
    place(button, K, b0, 1.1)
    place(button, logdrum(tone('F', 'r'), 5, -5), b0, 1.1)
    place(button, CL, b0, 0.9)
    place(button, open_hat(0.22, 0.7), b0, 0.6, pan=-0.2)
    for i, m in enumerate([53] + CHORDS['F']['keys'] + [72]):
        place(button, ep(m, 0.5, 0.95), b0 + int(i * 0.006 * SR), pan=-0.2 + 0.07 * i)

    kick_stem = groove['kick'].copy()
    gains = {'kick': lin(-7), 'log': lin(-6.5), 'clap': lin(-15), 'shaker': lin(-23), 'hat': lin(-27), 'conga': lin(-19), 'keys': lin(-17), 'pad': lin(-30)}
    sends = {'kick': 0, 'log': 0.04, 'clap': 0.35, 'shaker': 0.1, 'hat': 0.08, 'conga': 0.2, 'keys': 0.22, 'pad': 0.25}
    ir = room()
    dry = sum(groove[k] * gains[k] for k in groove)
    wet = reverb(sum(groove[k] * gains[k] * sends[k] for k in groove), ir, 1.0)
    keys_trem = 1 + 0.18 * np.sin(2 * np.pi * np.arange(N) / (2 * BEAT * SPF))  # suitcase tremolo, a cycle every 2 beats
    dry[0] += groove['keys'][0] * gains['keys'] * (keys_trem - 1)
    dry[1] -= groove['keys'][1] * gains['keys'] * (keys_trem - 1)
    bt = button * lin(-7)
    bt = bt + reverb(bt, room(0.9, 1.2), 0.4)
    hp = lambda x: filt(x, 'highpass', 32, 4)  # nothing under 30 Hz
    return hp(dry + wet), hp(bt), kick_stem * gains['kick']


# ---------------------------------------------------------------- effects (in F major, short and quiet)

def sfx(sound, idx):
    pent = [72, 74, 77, 79, 81, 84]  # C5 D5 F5 G5 A5 C6
    if sound == 'whoosh':
        # Noise through a band that sweeps up into the cut and back down, panned right to left with the whip.
        n = int(0.46 * SR); t = t_(n)
        f, tt, Z = signal.stft(noise(n), SR, nperseg=1024)
        c = np.interp(tt, [0, 0.233, 0.46], [np.log(450), np.log(2600), np.log(1100)])
        band = np.exp(-((np.log(f[:, None] + 1) - c[None, :]) ** 2) / (2 * 0.55 ** 2))
        _, x = signal.istft(Z * band, SR, nperseg=1024)
        x = x[:n]
        env = np.interp(t, [0, 0.233, 0.46], [0, 1, 0]) ** 1.6
        x = x * env / np.abs(x * env).max()
        pan = np.interp(t, [0, 0.46], [0.6, -0.6])
        th = (pan + 1) * np.pi / 4
        return np.vstack([x * np.cos(th), x * np.sin(th)]) * np.sqrt(2), -28
    if sound == 'notify':
        out = np.zeros(int(0.7 * SR))
        for d, m in [(0, 84), (0.085, 89)]:  # C6 then F6
            n = len(out) - int(d * SR); t = t_(n); f = hz(m)
            out[int(d * SR):] += (np.sin(2 * np.pi * f * t) + 0.25 * np.exp(-t / 0.02) * np.sin(2 * np.pi * 4 * f * t)) * np.exp(-t / 0.22) * np.minimum(1, t / 0.001)
        return fade_tail(out), -22
    if sound == 'pin':
        n = int(0.16 * SR); t = t_(n); f = hz(pent[(idx - 1) % 5])
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t / 0.012))) / SR) * np.exp(-t / 0.05) * np.minimum(1, t / 0.001)
        return fade_tail(x), -29
    if sound == 'swipe':
        n = int(0.28 * SR); t = t_(n)
        x = filt(noise(n), 'bandpass', [1200, 4500]) * np.interp(t, [0, 0.1, 0.28], [0, 1, 0]) ** 2
        return x / np.abs(x).max(), -32
    if sound == 'card':
        n = int(0.12 * SR); t = t_(n); f = hz([65, 69, 72, 77][(idx - 1) % 4])  # F4 A4 C5 F5
        x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.035) + filt(noise(n), 'bandpass', [1500, 5000]) * np.exp(-t / 0.002) * 0.3
        return fade_tail(x * np.minimum(1, t / 0.0005)), -29
    if sound == 'tap':
        n = int(0.07 * SR); t = t_(n)
        x = filt(noise(n), 'bandpass', [1800, 6500]) * np.exp(-t / 0.0022) * 0.8 + np.sin(2 * np.pi * hz(89) * t) * np.exp(-t / 0.012) * 0.35
        return fade_tail(x, 5), -23
    if sound == 'chime':
        # The booked confirm: F5 A5 C6 rising, a soft bell.
        out = np.zeros(int(1.0 * SR))
        for d, m in [(0, 77), (0.06, 81), (0.12, 84)]:
            n = len(out) - int(d * SR); t = t_(n); f = hz(m)
            out[int(d * SR):] += (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.15) + 0.08 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.05)) * np.exp(-t / 0.35) * np.minimum(1, t / 0.002)
        return fade_tail(out), -21
    if sound == 'pop':
        n = int(0.12 * SR); t = t_(n); f = hz([77, 79, 81, 84][(idx - 1) % 4])
        x = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * (1 - np.exp(-t / 0.02)))) / SR) * np.exp(-t / 0.04) * np.minimum(1, t / 0.001)
        return fade_tail(x), -28
    if sound == 'crowd':
        # The goal: a crowd swelling and falling back. A roar of speech-band noise with a slow babble, a dozen voices
        # shouting on "oh" with their pitches rising, and two fans whistling.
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
            vib = 1 + 0.02 * np.sin(2 * np.pi * rng.uniform(4.5, 6.5) * t)
            ph = 2 * np.pi * np.cumsum(f0 * rise * vib) / SR
            buzz = signal.sawtooth(ph)
            vo = filt(buzz, 'bandpass', [550, 850]) + 0.6 * filt(buzz, 'bandpass', [950, 1300]) + 0.25 * filt(buzz, 'bandpass', [2400, 3000])
            on = rng.uniform(0.0, 0.25)
            ve = np.clip((t - on) / 0.15, 0, 1) * np.clip((rng.uniform(1.3, 2.2) - t) / 0.4, 0, 1)
            p = rng.uniform(-0.8, 0.8); th = (p + 1) * np.pi / 4
            out[0] += vo * ve * np.cos(th) * 0.5
            out[1] += vo * ve * np.sin(th) * 0.5
        for d, m_end, p in [(0.38, 96, -0.6), (0.86, 93, 0.6)]:  # whistles rising onto C7 and A6
            wn = int(0.55 * SR); wt = t_(wn)
            f = np.interp(wt, [0, 0.18, 0.4, 0.55], [hz(m_end) * 0.62, hz(m_end), hz(m_end), hz(m_end) * 0.85]) * (1 + 0.006 * np.sin(2 * np.pi * 7 * wt))
            w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.interp(wt, [0, 0.05, 0.4, 0.55], [0, 1, 0.8, 0]) * 0.22
            th = (p + 1) * np.pi / 4
            s = int(d * SR)
            out[0, s:s + wn] += w[: n - s] * np.cos(th)
            out[1, s:s + wn] += w[: n - s] * np.sin(th)
        out = out * swell
        out = out / np.abs(out).max()
        return out, -19
    raise ValueError(sound)


DUCKED_SFX = {'whoosh', 'crowd', 'swipe'}  # ambience ducks with the music
SFX_DUCK = 5 / 9  # taps, pins, chimes and pops stay on top, but dip 5 dB under a line so the voice stays clear


# ---------------------------------------------------------------- the voice

def voice():
    meta = json.loads((ROOT / 'audio' / 'vo' / 'vo.json').read_text())
    lines = {l['id']: l for l in meta['lines']}
    clips = []
    for cue in T['VO']:
        x = read(ROOT / 'audio' / 'vo' / 'lines' / f"{cue['id']}.wav")[0]
        x = filt(x, 'highpass', 90, 2)
        x = peaking(x, 220, -1.5, 0.8)    # less boom
        x = peaking(x, 3200, 2.5, 0.9)    # presence, to sit over the keys
        x = compress(x, db(np.abs(x).max()) - 12, 4.0, 0.003, 0.1)
        x = x * lin(VO_LUFS - loudness(x))
        x = x * limiter_gain(x, VO_LUFS + VO_PLR, 0.0015, 0.05)
        x = x * lin(VO_LUFS - loudness(x))
        frames = int(np.ceil(len(x) / SPF))
        clips.append({'id': cue['id'], 'at': cue['at'], 'x': stereo(x), 'frames': frames, 'text': lines[cue['id']]['text']})
    return clips, meta


def duck_curve(clips):
    """The music's gain under the voice: down 9 dB over 100 ms ending as each line starts, held, and back up over
    350 ms starting 120 ms after it ends. Lines closer than that stay ducked between them."""
    t = np.arange(N) / SR
    g = np.zeros(N)
    for c in clips:
        s, e = c['at'] / FPS, c['at'] / FPS + c['x'].shape[1] / SR
        down = np.clip((t - (s - 0.1)) / 0.1, 0, 1)
        up = np.clip(1 - (t - (e + 0.12)) / 0.35, 0, 1)
        g = np.minimum(g, DUCK_DB * np.minimum(down, up))
    return lin(g)


# ---------------------------------------------------------------- mix and master

def main():
    groove, button, kick_stem = music()
    # Levels by loudness: the groove to GROOVE_LUFS, its kick and log drum transients pulled in, and the button's peak
    # at the groove's, so the last hit lands as hard as a downbeat and no harder.
    k = lin(GROOVE_LUFS - loudness(groove))
    groove, kick_stem = groove * k, kick_stem * k
    groove = compress(groove, true_peak_db(groove) - 7, 2.0, 0.008, 0.2)  # held in as lightly as explainer 04's cue
    k = lin(GROOVE_LUFS - loudness(groove))
    groove, kick_stem = groove * k, kick_stem * k
    button = button * lin(true_peak_db(groove) + 1 - true_peak_db(button))
    clips, meta = voice()
    duck = duck_curve(clips)
    mus = groove * duck + button
    tail = int(0.3 * SR)  # the ring fades to nothing by the last frame
    mus[:, -tail:] *= np.linspace(1, 0, tail) ** 2

    vo_bus = np.zeros((2, N))
    for c in clips:
        place(vo_bus, c['x'], c['at'] * SPF)
    fx = []
    sfx_bus = np.zeros((2, N))
    for cue in T['SFX']:
        idx = int(re.search(r'(\d+)$', cue['name']).group(1)) if re.search(r'\d+$', cue['name']) else 1
        x, level = sfx(cue['sound'], idx)
        x = stereo(x)
        x = x * lin(level) / np.abs(x).max()
        s0 = cue['at'] * SPF
        d = duck[max(0, s0): s0 + x.shape[1]]
        x = x[:, : len(d)] * (d if cue['sound'] in DUCKED_SFX else d ** SFX_DUCK)
        fx.append({**cue, 'x': x})
        place(sfx_bus, x, cue['at'] * SPF)

    raw = mus + vo_bus + sfx_bus
    offset = TARGET_LUFS - loudness(raw)
    for p in range(8):
        x = raw * lin(offset)
        gl = limiter_gain(x, CEILING)
        G = gl * lin(offset)
        L = loudness(raw * G)
        print(f'master pass {p}: gain {offset:+.2f} dB, limiter up to {-db(gl.min()):.2f} dB, mix {L:.2f} LUFS')
        if abs(L - TARGET_LUFS) < 0.03:
            break
        offset += TARGET_LUFS - L

    # The files: each is its part of the mastered mix, so Remotion's sum is the master.
    PUB.mkdir(parents=True, exist_ok=True)
    for d in ('vo', 'sfx'):
        for f in (PUB / d).glob('*.wav'):
            f.unlink()
    def ceil(y):
        """A file can peak over the mix where the parts under it cancel; hold each file under the ceiling too."""
        return y * limiter_gain(y, CEILING) if true_peak_db(y) > CEILING - 0.05 else y

    write(PUB / 'music.wav', ceil(mus * G))
    manifest = {'cut': CUT, 'sampleRate': SR, 'fps': FPS, 'music': {'file': f"{P['url']}/music.wav", 'frames': FRAMES}, 'vo': [], 'sfx': []}
    for c in clips:
        s = c['at'] * SPF
        y = ceil(c['x'] * G[s: s + c['x'].shape[1]])
        write(PUB / 'vo' / f"{c['id']}.wav", y)
        manifest['vo'].append({'id': c['id'], 'text': c['text'], 'file': f"{P['url']}/vo/{c['id']}.wav", 'at': c['at'], 'frames': c['frames']})
    for c in fx:
        s = c['at'] * SPF
        y = ceil(c['x'][:, : max(0, N - s)] * G[s: s + c['x'].shape[1]])
        write(PUB / 'sfx' / f"{c['name']}.wav", y)
        manifest['sfx'].append({'name': c['name'], 'file': f"{P['url']}/sfx/{c['name']}.wav", 'at': c['at'], 'frames': int(np.ceil(y.shape[1] / SPF))})
    P['manifest'].write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + '\n')

    OUT.mkdir(parents=True, exist_ok=True)
    mix = raw * G
    write(OUT / 'preview-mix.wav', mix)
    write(OUT / 'music-stem.wav', mus * G)
    write(OUT / 'vo-stem.wav', vo_bus * G)
    write(OUT / 'sfx-stem.wav', sfx_bus * G)
    write(OUT / 'kick-stem.wav', kick_stem)
    np.save(OUT / 'duck.npy', duck.astype(np.float32))
    report = {
        'lufs': round(float(loudness(mix)), 2), 'truePeakDbtp': round(true_peak_db(mix), 2), 'ceilingDbtp': CEILING,
        'masterGainDb': round(float(offset), 2), 'limiterMaxDb': round(float(-db(gl.min())), 2),
        'cut': CUT, 'duckDb': DUCK_DB, 'voLufsEachLine': VO_LUFS, 'voice': meta['voice'], 'words': meta['words']['hero' if CUT == 'hero' else 'cut15'],
        'script': ' '.join(c['text'] for c in clips),
        'grid': {'fps': FPS, 'bpm': T['BPM'], 'beatFrames': BEAT, 'bar0': BAR0, 'drop': DROP, 'end': END, 'button': BUTTON, 'gate': round(at(K_END, GATE_STEP, False) / SPF, 2), 'frames': FRAMES, 'key': 'F major'},
        'kicks': sorted({round(at(k, s, False) / SPF, 3) for k in range(K_DROP, K_END + 1) for s in (0, 4, 8, 12) if at(k, s, False) < at(K_END, GATE_STEP, False)} | {BUTTON}),
    }
    P['report'].write_text(json.dumps(report, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: report[k] for k in ['lufs', 'truePeakDbtp', 'limiterMaxDb', 'masterGainDb']}))
    print(f"wrote {P['pub'].relative_to(ROOT)}/ (music, {len(clips)} lines, {len(fx)} effects), {P['manifest'].relative_to(ROOT)}, {P['report'].relative_to(ROOT)}")


if __name__ == '__main__':
    main()
