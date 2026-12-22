"""Pitch 05 (ARENA for court owners, the cold-outreach film): the music cue and the effects, made in code from sines
and noise. Nothing is sampled. Explainer 04's cue and instruments, laid out for this film's 48 s and nine lines.

    python3 -I audio/pitch/05/score.py      # then python3 -I audio/pitch/05/mix.py

Reads src/pitch/v5_owner_pitch/timing.ts (the clock, the harmony and the effect cues). Writes, in this folder:
    music.wav   the cue, full length, 48 kHz stereo, not ducked and not mastered (the mix does both)
    sfx.wav     the effects that stay on top of the voice (the pin, the two taps, the booking ticks, the chime)

The cue: 04's calm amapiano, 108 BPM in D flat major. A two-beat pickup of keys under the question, then five bars of
keys, pad and quiet shaker in the minor chords (Bbm9, Gbmaj9, Ebm9) under the problem: the empty court, the calls and
the cash. The groove drops on the map, as ARENA comes in, on Dbmaj9: the soft four-on-the-floor kick, the rounded log
drum, rim clicks on 2 and 4, the shaker and a few congas, with the electric piano carrying it; from the bookings a
small bell line. The end card sits on V; the groove gates out half a beat early and the last hit is the tonic chord,
after the last line, which rings out. Each effect is in D flat major.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # launch_videos/
sys.path.insert(0, str(ROOT / 'audio' / 'reel'))
from dsp import SR, compress, filt, lin, loudness, stereo, true_peak_db, write  # noqa: E402

rng = np.random.default_rng(505)  # fixed: the same cue every run


def timing():
    url = (ROOT / 'src' / 'pitch' / 'v5_owner_pitch' / 'timing.ts').as_uri()
    js = f"import({json.dumps(url)}).then(m => console.log(JSON.stringify(m)))"
    out = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


T = timing()
FPS, FRAMES = T['FPS'], T['FRAMES']
BEAT_S = 60.0 / T['BPM']  # seconds
N = int(round(FRAMES / FPS * SR))
STEP_S = BEAT_S / 4
SWING = 0.14  # odd sixteenths this many steps late
BAR0_B = 2  # the pickup: the bars start two beats in
beat_of = lambda f: f / FPS / BEAT_S
K_DROP = int(round((beat_of(T['DROP']) - BAR0_B) / 4))
K_BOOK = int(round((beat_of(T['SCENES']['book'][0]) - BAR0_B) / 4))
K_BUTTON = int(round((beat_of(T['BUTTON']) - BAR0_B) / 4))
K_END = K_BUTTON - 1  # the V bar
HARMONY = T['HARMONY']
assert len(HARMONY) == K_END + 1 and HARMONY[-1] == 'V', f'a chord for every bar to the V bar ({K_END + 1}), got {len(HARMONY)}'
GATE_STEP = 14  # the groove stops half a beat before the button
MUSIC_LUFS = -24.0


def at(k, step, swing=True):
    """Sample index of sixteenth `step` of bar `k` (bar 0 starts on beat 2)."""
    s = (BAR0_B + 4 * k) * BEAT_S + (step + (SWING if swing and step % 2 else 0)) * STEP_S
    return int(round(s * SR))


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


# ---------------------------------------------------------------- instruments

def kick():
    """A soft, round kick: a sine falling from 140 Hz to 50 Hz with only a breath of click."""
    n = int(0.36 * SR); t = t_(n)
    f = 50 + 90 * np.exp(-t / 0.032)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.002) * np.exp(-t / 0.15)
    click = filt(noise(n), 'bandpass', [1500, 4000]) * np.exp(-t / 0.0015) * 0.05
    return fade_tail(x + click)


def logdrum(m, steps, slide=0.0):
    """The log drum, rounded: a sine with a little second harmonic, falling 7 semitones into the note, gently driven,
    darker and longer than the launch reels' so it hums rather than barks."""
    dur = steps * STEP_S
    n = int((dur + 0.08) * SR); t = t_(n)
    semis = 7 * np.exp(-t / 0.012) + slide * (1 - np.exp(-t / 0.1))
    ph = 2 * np.pi * np.cumsum(hz(m) * 2 ** (semis / 12)) / SR
    x = np.sin(ph) + 0.2 * np.sin(2 * ph + 0.5)
    env = np.minimum(1, t / 0.003) * np.exp(-t / 0.26)
    env *= np.clip(1 - (t - dur) / 0.06, 0, 1)
    y = np.tanh(1.5 * x * env) / np.tanh(1.5)
    knock = filt(noise(n), 'bandpass', [500, 1600]) * np.exp(-t / 0.003) * 0.08
    return fade_tail(filt(y + knock, 'lowpass', 2200))


def rim():
    """A soft rim click with a little body, for 2 and 4."""
    n = int(0.12 * SR); t = t_(n)
    x = np.sin(2 * np.pi * 1700 * t) * np.exp(-t / 0.012) * 0.5 + filt(noise(n), 'bandpass', [1800, 5000]) * np.exp(-t / 0.006)
    return fade_tail(x / np.abs(x).max())


def shaker():
    n = int(0.1 * SR); t = t_(n)
    x = filt(noise(n), 'bandpass', [4000, 9500], 3) * (1 - np.exp(-t / 0.008)) * np.exp(-t / 0.028)
    return fade_tail(x / np.abs(x).max(), 5)


def conga(m):
    n = int(0.28 * SR); t = t_(n)
    f = hz(m) * (1 + 0.35 * np.exp(-t / 0.008))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.001) * np.exp(-t / 0.09)
    x += filt(noise(n), 'bandpass', [800, 2500]) * np.exp(-t / 0.004) * 0.1
    return fade_tail(x)


def ep(m, dur, vel):
    """A warm FM electric piano: 1:1 FM with a gentle index, a soft bell partial, a long release."""
    n = int((dur + 0.6) * SR); t = t_(n)
    f = hz(m)
    idx = 0.9 * np.exp(-t / 0.25) + 0.15
    x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    x += 0.04 * np.exp(-t / 0.08) * np.sin(2 * np.pi * 4 * f * t)
    env = np.minimum(1, t / 0.006) * np.exp(-t / 1.6) * np.where(t < dur, 1, np.exp(-np.maximum(t - dur, 0) / 0.14))
    return fade_tail(x * env * vel)


def bell(m, vel):
    """A soft bell for the top line: sine, a fifth partial and an octave, quick to fade."""
    n = int(1.0 * SR); t = t_(n)
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.exp(-t / 0.12) * np.sin(2 * np.pi * 3 * f * t) + 0.12 * np.exp(-t / 0.05) * np.sin(2 * np.pi * 4.01 * f * t)
    return fade_tail(x * np.minimum(1, t / 0.002) * np.exp(-t / 0.32) * vel)


def pad_note(m, dur):
    n = int((dur + 0.7) * SR); t = t_(n)
    out = np.zeros((2, n))
    for c, det in enumerate([-0.06, 0.06]):
        f = hz(m + det)
        out[c] = sum(np.sin(2 * np.pi * f * h * t + rng.uniform(0, 6.28)) / h ** 1.3 for h in range(1, 6))
    env = np.minimum(1, t / 0.5) * np.where(t < dur, 1, np.exp(-np.maximum(t - dur, 0) / 0.25))
    return filt(out * env, 'lowpass', 1100)


def room(rt60=1.4, length=2.0):
    n = int(length * SR); t = t_(n)
    ir = np.zeros((2, n))
    for c in range(2):
        tail = noise(n) * np.exp(-6.91 * t / rt60) * np.minimum(1, t / 0.015)
        tail = filt(tail, 'lowpass', 4800)
        for d, g in [(0.013, 0.45), (0.021, 0.32), (0.033, 0.26), (0.047, 0.2)]:
            tail[int((d + 0.004 * c) * SR)] += g
        ir[c] = tail
    return ir / np.sqrt((ir ** 2).sum(axis=1, keepdims=True))


def reverb(x, ir, wet):
    x = stereo(x)
    return wet * np.vstack([signal.fftconvolve(x[c], ir[c])[: x.shape[-1]] for c in range(2)])


# ---------------------------------------------------------------- the score

CHORDS = {
    'Db': {'root': 37, 'keys': [53, 56, 60, 63]},     # Dbmaj9: F Ab C Eb over Db
    'Bbm': {'root': 34, 'keys': [53, 56, 60, 61]},    # Bbm9: F Ab C Db over Bb
    'Gb': {'root': 42, 'keys': [53, 56, 58, 61]},     # Gbmaj9: F Ab Bb Db over Gb
    'Ebm': {'root': 39, 'keys': [54, 58, 61, 65]},    # Ebm9: Gb Bb Db F over Eb
    'Absus': {'root': 32, 'keys': [54, 58, 61, 63]},  # Ab13sus: Gb Bb Db Eb over Ab
    'Ab': {'root': 32, 'keys': [54, 58, 60, 65]},     # Ab13: Gb Bb C F over Ab
}
SCALE = [61, 63, 65, 68, 70, 73, 75, 77, 80]  # D flat pentatonic, Db4 to Ab5


def chord(k, step=0):
    if k < 0:
        return 'Absus'  # the pickup
    if k >= K_BUTTON:
        return 'Db'
    c = HARMONY[k]
    if c == 'V':
        return 'Absus' if step < 8 else 'Ab'
    return c


def tone(c, which):
    r = CHORDS[c]['root']
    return {'r': r, 'o': r + 12, 'f': r + 7}[which]


# (step, tone, length in steps, slide, velocity): sparse, the long notes sliding down an octave
LOG_A = [(0, 'r', 4, 0, 1.0), (6, 'o', 4, -12, .8), (11, 'r', 3, 0, .75), (14, 'f', 2, 0, .6)]
LOG_B = [(0, 'r', 3, 0, 1.0), (3, 'r', 2, 0, .6), (6, 'o', 4, -12, .85), (10, 'f', 2, 0, .7), (12, 'r', 3, 0, .8)]
LOG_END = [(0, 'r', 4, 0, 1.0), (6, 'o', 4, -12, .8), (10, 'f', 3, 0, .7)]
# electric piano: (step, length in steps, velocity), long voicings with one push before the bar
KEYS = [[(0, 6, .9), (6, 2, .55), (10, 4, .7), (14, 2, .5)], [(0, 6, .85), (7, 3, .6), (11, 5, .7)]]
CONGA = [(7, 63, .5), (13, 58, .45)]
SHAKE = [.5, .3, .8, .35, .5, .3, .85, .4, .5, .3, .8, .35, .5, .32, .9, .45]
# the bell line from the bookings: two bars, (bar of 2, step, scale index, velocity)
BELL = [(0, 0, 3, .8), (0, 3, 2, .55), (0, 6, 1, .65), (0, 10, 2, .6), (1, 0, 0, .7), (1, 6, 1, .5), (1, 10, 3, .6), (1, 14, 4, .45)]


def music():
    parts = {k: np.zeros((2, N)) for k in ['kick', 'log', 'rim', 'shaker', 'conga', 'keys', 'bell', 'pad']}
    button = np.zeros((2, N))
    K, RM, SH = kick(), rim(), [shaker() for _ in range(6)]
    CG = {m: conga(m) for _, m, _ in CONGA}
    gate = at(K_END, GATE_STEP, swing=False)
    ok = lambda s: s < gate

    # The pickup: Ab sus on the keys swelling in under "Do you own a court".
    p_len = BAR0_B * BEAT_S
    for i, m in enumerate(CHORDS['Absus']['keys']):
        x = ep(m, p_len + 0.05, 0.55)
        n = int(p_len * SR)
        x[:n] *= np.linspace(0.2, 1, n) ** 2
        place(parts['keys'], x, int(i * 0.012 * SR), pan=-0.2 + 0.12 * i)
    for k in range(0, K_END + 1):
        intro = k < K_DROP
        busy = k >= K_BOOK
        # keys
        for s, ln, v in KEYS[k % 2]:
            st = at(k, s)
            if not ok(st):
                continue
            c = chord(k, s)
            dur = min(ln * STEP_S, (gate - st) / SR)
            for i, m in enumerate(CHORDS[c]['keys']):
                place(parts['keys'], ep(m, dur, v), st + int(i * 0.008 * SR), pan=-0.22 + 0.14 * i)
        # pad all the way, quieter in the groove
        if k < K_END:
            for m in CHORDS[chord(k)]['keys']:
                place(parts['pad'], pad_note(m - 12, 4 * BEAT_S - 0.05), at(k, 0, False), 1.0 if intro else 0.75)
        # shaker
        for s in range(16):
            st = at(k, s)
            if ok(st):
                place(parts['shaker'], SH[(k * 16 + s) % 6], st, SHAKE[s] * rng.uniform(0.85, 1.1) * (0.6 if intro else 1), pan=0.3)
        if intro:
            continue
        # kick, four on the floor
        for s in (0, 4, 8, 12):
            st = at(k, s, swing=False)
            if ok(st):
                place(parts['kick'], K, st, 1.0 if s in (0, 8) else 0.85)
        # rim on 2 and 4
        for s in (4, 12):
            st = at(k, s)
            if ok(st):
                place(parts['rim'], RM, st, 1.0, pan=-0.15)
        # log drum
        pat = LOG_END if k == K_END else (LOG_B if busy else LOG_A)
        for s, w, ln, sl, v in pat:
            st = at(k, s)
            if ok(st):
                ln = min(ln, (gate - st) / SR / STEP_S)
                place(parts['log'], logdrum(tone(chord(k, s), w), ln, sl), st, v)
        # congas
        for s, m, v in CONGA:
            st = at(k, s)
            if ok(st):
                place(parts['conga'], CG[m], st, v * rng.uniform(0.9, 1.05), pan=0.45 if m > 60 else -0.45)
        # the bell line, from the bookings to the end bar
        if busy and k < K_END:
            for half, s, idx, v in BELL:
                if half == (k - K_BOOK) % 2:
                    place(parts['bell'], bell(SCALE[idx + 2], v), at(k, s), pan=0.25)

    # The last hit: the tonic chord on the keys, a soft kick, the log drum sliding down, and the room.
    b0 = at(K_BUTTON, 0, swing=False)
    place(button, K, b0, 1.0)
    place(button, logdrum(tone('Db', 'r'), 6, -5), b0, 0.9)
    for i, m in enumerate([49] + CHORDS['Db']['keys'] + [68, 72]):
        place(button, ep(m, 0.9, 0.85), b0 + int(i * 0.01 * SR), pan=-0.25 + 0.08 * i)
    place(button, bell(73, 0.6), b0 + int(0.06 * SR), pan=0.2)

    gains = {'kick': lin(-9), 'log': lin(-8.5), 'rim': lin(-24), 'shaker': lin(-27), 'conga': lin(-22), 'keys': lin(-14.5), 'bell': lin(-22), 'pad': lin(-27)}
    sends = {'kick': 0, 'log': 0.03, 'rim': 0.3, 'shaker': 0.12, 'conga': 0.25, 'keys': 0.3, 'bell': 0.45, 'pad': 0.3}
    ir = room()
    dry = sum(parts[k] * gains[k] for k in parts)
    wet = reverb(sum(parts[k] * gains[k] * sends[k] for k in parts), ir, 1.0)
    trem = 0.14 * np.sin(2 * np.pi * np.arange(N) / (2 * BEAT_S * SR))  # a suitcase tremolo, one cycle every 2 beats
    dry[0] += parts['keys'][0] * gains['keys'] * trem
    dry[1] -= parts['keys'][1] * gains['keys'] * trem
    bt = button * lin(-10)
    bt = bt + reverb(bt, room(1.6, 2.0), 0.45)
    hp = lambda x: filt(x, 'highpass', 32, 4)
    mus = hp(dry + wet) + hp(bt)
    tail = int(0.35 * SR)
    mus[:, -tail:] *= np.linspace(1, 0, tail) ** 2
    return mus, parts['kick'] * gains['kick']


# ---------------------------------------------------------------- effects, in D flat major, soft

def sfx(sound, idx):
    if sound == 'tap':
        n = int(0.09 * SR); t = t_(n)
        x = filt(noise(n), 'bandpass', [1500, 5000]) * np.exp(-t / 0.002) * 0.6 + np.sin(2 * np.pi * hz(85) * t) * np.exp(-t / 0.018) * 0.4  # Db6
        return fade_tail(x, 5), -27
    if sound == 'pin':
        # the pin landing: a soft wooden plop on Ab4 over a low thud
        n = int(0.3 * SR); t = t_(n)
        x = np.sin(2 * np.pi * np.cumsum(hz(68) * (1 + 0.4 * np.exp(-t / 0.01))) / SR) * np.exp(-t / 0.07)
        x += 0.8 * np.sin(2 * np.pi * np.cumsum(90 + 60 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.06)
        return fade_tail(x * np.minimum(1, t / 0.001)), -25
    if sound == 'tick':
        # a booking: a marimba-like tick, rising Db5 Eb5 F5 Ab5
        n = int(0.4 * SR); t = t_(n); f = hz([73, 75, 77, 80][(idx - 1) % 4])
        x = (np.sin(2 * np.pi * f * t) + 0.3 * np.exp(-t / 0.02) * np.sin(2 * np.pi * 4 * f * t)) * np.exp(-t / 0.11)
        x += filt(noise(n), 'bandpass', [2000, 6000]) * np.exp(-t / 0.0015) * 0.15
        return fade_tail(x * np.minimum(1, t / 0.0008)), -25
    if sound == 'chime':
        # verified: Db6 F6 Ab6, a soft bell arpeggio
        out = np.zeros(int(1.3 * SR))
        for d, m in [(0, 85), (0.07, 89), (0.14, 92)]:
            n = len(out) - int(d * SR); t = t_(n); f = hz(m)
            out[int(d * SR):] += (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.15)) * np.exp(-t / 0.4) * np.minimum(1, t / 0.002)
        return fade_tail(out), -24
    raise ValueError(sound)


def main():
    mus, kick_stem = music()
    # the cue at MUSIC_LUFS before the mix (1.5 dB under 04's -22.5, so the voice sits as high over this busier
    # cue as it does in 04), its transients held in a little
    mus = mus * lin(MUSIC_LUFS - loudness(mus))
    mus = compress(mus, true_peak_db(mus) - 7, 2.0, 0.008, 0.2)
    k = lin(MUSIC_LUFS - loudness(mus))
    mus, kick_stem = mus * k, kick_stem * k
    fx = np.zeros((2, N))
    for cue in T['SFX']:
        idx = int(cue['name'].rsplit('-', 1)[1]) if cue['name'].rsplit('-', 1)[-1].isdigit() else 1
        x, level = sfx(cue['sound'], idx)
        x = stereo(x)
        place(fx, x * lin(level) / np.abs(x).max(), int(round(cue['at'] / FPS * SR)))
    write(HERE / 'music.wav', mus)
    write(HERE / 'sfx.wav', fx)
    out = HERE / 'out'
    write(out / 'kick-stem.wav', kick_stem)
    info = {'bpm': T['BPM'], 'key': 'D flat major', 'seconds': round(N / SR, 3), 'musicLufs': round(float(loudness(mus)), 2), 'musicPeakDbtp': round(true_peak_db(mus), 2),
            'drop': T['DROP'], 'end': T['END'], 'button': T['BUTTON'], 'harmony': HARMONY, 'sfx': [c['name'] for c in T['SFX']]}
    (HERE / 'score.json').write_text(json.dumps(info, indent=1) + '\n')
    print(json.dumps(info))


if __name__ == '__main__':
    main()
