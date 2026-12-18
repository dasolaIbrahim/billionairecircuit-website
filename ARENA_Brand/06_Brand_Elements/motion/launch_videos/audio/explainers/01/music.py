"""Explainer 01, GAME TONIGHT?: the music cue and the effects, made in code. revoice.py adds the voice and masters.

    python3 -I audio/explainers/01/music.py
    python3 audio/explainers/revoice.py --video 01 --voice kokoro:am_puck --whisper

Reads src/explainers/v1_game_tonight/timing.ts (the clock, the harmony and the effect cues) and writes, at 48 kHz:
    audio/explainers/01/music.wav      the groove, full length, unducked, at -22.5 LUFS (revoice ducks it 9 dB)
    audio/explainers/01/sfx.wav        the effects that stay on top of the voice, and the music's last hit
    audio/explainers/01/sfx_duck.wav   the effects that duck with the music: the bounces, the murmur, whooshes, the crowd

The cue: "Night court", A minor at 112.5 BPM (16 frames a beat), i VI iv V (Am9 Fmaj9 Dm9 E7). Its own groove,
not the hero's:
- the hook is the court before the music: a ball bouncing on the beat, a murmur, and an Am9 pad opening up under it,
  keys and shaker joining for the bar before the drop;
- the drop with the courts from above: a soft kick on 1 and 3 with ghost kicks, a half-time clap on 3, a rim on the
  off-beats, a log drum that sits low and talks back (long slides down an octave), swung shaker sixteenths at 0.2,
  minor-ninth keys on a push rhythm, and a sub drone of the root;
- from the game (the play scene) the log drum doubles up, congas answer it and a pad of the chord comes in;
- the end card on V (E7sus4 resolving to E7b9), the groove stopping two sixteenths early, and a button on Am9 that
  rings out.
Everything is synthesised from sines and noise. The instruments are the hero reel's (audio/reel/score.py, imported,
not changed); the patterns, the key, the voicings and the new sounds (bounce, murmur, tick, final horn, confirm) are
this video's.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent                 # audio/explainers/01/
ROOT = HERE.parents[2]                                 # launch_videos/
sys.path.insert(0, str(ROOT / 'audio' / 'reel'))
import score as R  # noqa: E402  (instruments: kick, logdrum, clap, shaker, open_hat, conga, ep, pad_note, room, reverb, sfx)
from dsp import SR, compress, filt, lin, loudness, stereo, true_peak_db, write  # noqa: E402

rng = np.random.default_rng(1)  # fixed: the same cue every run


def timing():
    url = (ROOT / 'src' / 'explainers' / 'v1_game_tonight' / 'timing.ts').as_uri()
    js = f"import({json.dumps(url)}).then(m => console.log(JSON.stringify(m)))"
    out = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


T = timing()
FPS, BEAT, FRAMES = T['FPS'], T['BEAT'], T['FRAMES']
SPF = SR // FPS
N = FRAMES * SPF
BAR0, DROP, END, BUTTON = T['BAR0'], T['DROP'], T['END'], T['BUTTON']
BAR, STEP = 4 * BEAT, BEAT / 4
assert BEAT == R.BEAT, 'the instruments are cut for 16 frames a beat'
assert (DROP - BAR0) % BAR == 0 and (END - BAR0) % BAR == 0 and (BUTTON - BAR0) % BAR == 0, 'drop, end and button on downbeats'
SWING = 0.2 * STEP
bar_of = lambda f: (f - BAR0) // BAR
K_DROP, K_PLAY, K_JOIN, K_END, K_BUTTON = bar_of(DROP), bar_of(T['SCENES']['play'][0]), bar_of(T['SCENES']['join'][0]), bar_of(END), bar_of(BUTTON)
GATE_STEP = 14
GROOVE_LUFS = -22.5  # unducked, 6.5 LU under each voice line (-16); revoice ducks it a further 9 dB under the voice


def at(k, step, swing=True):
    f = BAR0 + k * BAR + step * STEP + (SWING if swing and step % 2 else 0)
    return int(round(f * SPF))


hz, t_, place, fade_tail = R.hz, R.t_, R.place, R.fade_tail


def noise(n):
    return rng.standard_normal(n)


# ---------------------------------------------------------------- harmony: A minor

CHORDS = {
    'Am': {'root': 45, 'third': 48, 'keys': [60, 64, 67, 71]},     # Am9: C E G B over A
    'F': {'root': 41, 'third': 45, 'keys': [57, 60, 64, 67]},      # Fmaj9: A C E G over F
    'Dm': {'root': 38, 'third': 41, 'keys': [57, 60, 64, 65]},     # Dm9: A C E F over D
    'E': {'root': 40, 'third': 44, 'keys': [56, 59, 62, 65]},      # E7b9: G# B D F over E
    'Esus': {'root': 40, 'third': 45, 'keys': [57, 59, 62, 64]},   # E7sus4: A B D E over E
}
HARMONY = T['HARMONY']
assert len(HARMONY) == K_END + 1 and HARMONY[-1] == 'V'


def chord(k, step=0):
    if k < 0:
        return 'Am'
    if k >= K_BUTTON:
        return 'Am'
    c = HARMONY[k]
    if c == 'V':
        return 'Esus' if step < 8 else 'E'
    return c


def tone(c, which):
    r = CHORDS[c]['root']
    return {'r': r, 'o': r + 12, 'f': r + 7, 't': CHORDS[c]['third'] + 12, 'l': r - 12}[which]


# (step, tone, length in steps, slide in semitones, velocity). The night pattern: long notes that slide an octave
# down, answered on the "a" of beat 2 and the "e" of beat 4.
LOG_N = [
    [(0, 'r', 3, 0, 1.0), (3, 'o', 1, 0, .7), (4, 'o', 4, -12, .9), (11, 'r', 2, 0, .85), (13, 'f', 3, -7, .8)],
    [(0, 'r', 2, 0, 1.0), (2, 'r', 1, 0, .65), (6, 't', 2, 0, .75), (8, 'o', 4, -12, .9), (13, 'o', 1, 0, .7), (14, 'f', 2, -5, .8)],
]
LOG_GAME = [(0, 'r', 2, 0, 1.0), (2, 'o', 1, 0, .7), (3, 'r', 1, 0, .75), (4, 'o', 3, -12, .9), (7, 'f', 1, 0, .7), (8, 'r', 2, 0, .85),
            (10, 't', 1, 0, .7), (11, 'o', 3, -12, .9), (14, 'r', 1, 0, .7), (15, 'f', 1, 0, .75)]
LOG_END = [(0, 'r', 3, 0, 1.0), (3, 'o', 3, -12, .9), (6, 'f', 2, 0, .8), (8, 'r', 2, 0, .85), (10, 'o', 4, -7, .85)]
LOG_FILL = [(12, 'l', 1, 0, .55), (13, 'r', 1, 0, .65), (14, 'o', 1, 0, .7), (15, 'o', 1, -12, .85)]
KEYS = [[(0, 2, .85), (3, 2, .6), (6, 3, .8), (11, 2, .7), (14, 2, .65)],
        [(0, 3, .85), (4, 2, .6), (7, 2, .7), (10, 4, .8)]]
CONGA = [(2, 64, .5), (7, 57, .55), (10, 60, .5), (15, 64, .55)]
SHAKE = [.55, .3, .85, .4, .55, .3, .95, .4, .55, .3, .85, .45, .6, .35, 1.0, .5]


def rim():
    n = int(0.09 * SR); t = t_(n)
    x = filt(noise(n), 'bandpass', [1800, 5200]) * np.exp(-t / 0.004) * 0.6
    x += (np.sin(2 * np.pi * 1650 * t) + 0.5 * np.sin(2 * np.pi * 420 * t)) * np.exp(-t / 0.018) * 0.5
    return fade_tail(x * np.minimum(1, t / 0.0004), 5)


def sub(m, dur):
    """A sine sub under the log drum, the chord's root an octave down, soft attack."""
    n = int((dur + 0.08) * SR); t = t_(n)
    env = np.minimum(1, t / 0.03) * np.where(t < dur, 1, np.exp(-np.maximum(t - dur, 0) / 0.04))
    return fade_tail(np.sin(2 * np.pi * hz(m) * t) * env)


def music():
    """Returns (groove, button): the groove ducks under the voice; the button sits on top."""
    names = ['kick', 'log', 'clap', 'rim', 'shaker', 'hat', 'conga', 'keys', 'pad', 'sub']
    g = {k: np.zeros((2, N)) for k in names}
    button = np.zeros((2, N))
    K, CL, RIM, SH, CG = R.kick(), R.clap(), rim(), [R.shaker() for _ in range(6)], {}
    hat = R.open_hat(0.06, 0.25)
    gate = at(K_END, GATE_STEP, swing=False)
    ok = lambda s: s < gate

    # The hook, before the drop: an Am9 pad opening from frame 0 (its filter rising into the drop), keys and shaker
    # in the bar before the drop, and the log drum's fill into it.
    pad0 = np.zeros((2, DROP * SPF + SR))
    for m in CHORDS['Am']['keys']:
        place(pad0, R.pad_note(m - 12, DROP / FPS), 0)
    tt = np.arange(pad0.shape[1]) / SR
    # a crude rising filter: crossfade a dark and a bright copy
    dark, bright = filt(pad0, 'lowpass', 380), pad0
    w = np.clip(tt / (DROP / FPS), 0, 1) ** 2
    pad0 = dark * (1 - w) + bright * w
    pad0 *= np.minimum(1, tt / 1.2)
    place(g['pad'], pad0 * 1.4, 0)

    for k in range(0, K_END + 1):
        intro = k < K_DROP
        game = k >= K_PLAY
        c0 = chord(k)
        for s, ln, v in KEYS[k % 2]:
            st = at(k, s)
            if not ok(st):
                continue
            c = chord(k, s)
            dur = min(ln * STEP / FPS, (gate - st) / SR)
            for i, m in enumerate(CHORDS[c]['keys']):
                x = R.ep(m, dur, v * (0.7 if intro else 1))
                if intro:
                    x = filt(x, 'lowpass', 1400)
                place(g['keys'], x, st + int(i * 0.005 * SR), pan=-0.2 + 0.12 * i)
        for s in range(16):
            st = at(k, s)
            if ok(st):
                place(g['shaker'], SH[(k * 16 + s) % 6], st, SHAKE[s] * rng.uniform(0.85, 1.1) * (0.6 if intro else 1), pan=0.3)
        if intro:
            for s, w_, ln, sl, v in LOG_FILL:
                place(g['log'], R.logdrum(tone(chord(K_DROP), w_), ln, sl), at(k, s), v * 0.85)
            continue
        # kick: 1 and 3, a ghost on the "a" of 2 in the game
        for s, v in [(0, 1.0), (8, 0.92)] + ([(7, 0.45)] if game else []):
            st = at(k, s, swing=False)
            if ok(st):
                place(g['kick'], K, st, v)
        # clap: half time, on 3; in the game on 2 and 4 as well, softer
        for s, v in [(8, 1.0)] + ([(4, 0.55), (12, 0.55)] if game else []):
            st = at(k, s)
            if ok(st):
                place(g['clap'], CL, st, v)
        # rim on the off-beats
        for s in (3, 6, 10, 15):
            st = at(k, s)
            if ok(st):
                place(g['rim'], RIM, st, rng.uniform(0.75, 1.0), pan=-0.35)
        pat = LOG_END if k == K_END else (LOG_GAME if game else LOG_N[k % 2])
        for s, w_, ln, sl, v in pat:
            st = at(k, s)
            if ok(st):
                ln = min(ln, (gate - st) / SPF / STEP)
                place(g['log'], R.logdrum(tone(chord(k, s), w_), ln, sl), st, v)
        for s in (2, 6, 10, 14):
            st = at(k, s)
            if ok(st):
                place(g['hat'], hat, st, (0.8 if game else 0.5) * rng.uniform(0.9, 1.05), pan=0.45)
        if game:
            for s, m, v in CONGA:
                st = at(k, s)
                if ok(st):
                    CG.setdefault(m, R.conga(m))
                    place(g['conga'], CG[m], st, v * rng.uniform(0.9, 1.05), pan=0.5 if m >= 62 else -0.5)
        # the sub drone under the whole bar (half a bar on the end bar, before the gate)
        st = at(k, 0, swing=False)
        dur = min(BAR / FPS, (gate - st) / SR) - 0.05
        place(g['sub'], sub(tone(c0, 'l') if c0 != 'Am' else 33, dur), st)
        if k >= K_JOIN and k < K_END:
            for m in CHORDS[c0]['keys']:
                place(g['pad'], R.pad_note(m - 12, BAR / FPS - 0.05), st, 0.8 if game else 0.55)

    # The button: Am9, all together, then the room.
    b0 = at(K_BUTTON, 0, swing=False)
    place(button, K, b0, 1.1)
    place(button, R.logdrum(tone('Am', 'r'), 6, -12), b0, 1.1)
    place(button, CL, b0, 0.9)
    place(button, R.open_hat(0.25, 0.8), b0, 0.5, pan=0.2)
    place(button, sub(33, 1.0), b0, 0.9)
    for i, m in enumerate([57] + CHORDS['Am']['keys'] + [76]):
        place(button, R.ep(m, 0.6, 0.95), b0 + int(i * 0.007 * SR), pan=-0.25 + 0.08 * i)

    gains = {'kick': lin(-8), 'log': lin(-6.5), 'clap': lin(-16), 'rim': lin(-24), 'shaker': lin(-24), 'hat': lin(-29), 'conga': lin(-20),
             'keys': lin(-17), 'pad': lin(-27), 'sub': lin(-19)}
    sends = {'kick': 0, 'log': 0.05, 'clap': 0.45, 'rim': 0.3, 'shaker': 0.1, 'hat': 0.1, 'conga': 0.2, 'keys': 0.3, 'pad': 0.3, 'sub': 0}
    ir = R.room(1.5, 2.0)  # a bigger, darker room than the hero's: the night court
    dry = sum(g[k] * gains[k] for k in g)
    wet = R.reverb(sum(g[k] * gains[k] * sends[k] for k in g), ir, 1.0)
    trem = 1 + 0.2 * np.sin(2 * np.pi * np.arange(N) / (2 * BEAT * SPF))
    dry[0] += g['keys'][0] * gains['keys'] * (trem - 1)
    dry[1] -= g['keys'][1] * gains['keys'] * (trem - 1)
    bt = button * lin(-7)
    bt = bt + R.reverb(bt, R.room(1.4, 1.6), 0.45)
    hp = lambda x: filt(x, 'highpass', 32, 4)
    return hp(dry + wet), hp(bt)


# ---------------------------------------------------------------- effects: this video's, in A minor

def bounce(idx):
    """A basketball on a hard court: the slap, the low body of the ball, its hollow ring, and a slap back off a wall."""
    n = int(0.5 * SR); t = t_(n)
    f = 70 + 90 * np.exp(-t / 0.012)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.045)
    ring = (np.sin(2 * np.pi * 330 * t) + 0.5 * np.sin(2 * np.pi * 517 * t)) * np.exp(-t / 0.05) * 0.35
    slap = filt(noise(n), 'bandpass', [900, 4200]) * np.exp(-t / 0.003) * 0.7
    x = (body + ring + slap) * np.minimum(1, t / 0.0006)
    echo = np.zeros(n); d = int(0.085 * SR)
    echo[d:] = filt(x[:-d], 'bandpass', [300, 2500]) * 0.22
    v = [0.8, 0.85, 0.9, 0.95, 1.0, 1.0][(idx - 1) % 6]
    return np.vstack([fade_tail(x + echo * 0.6), fade_tail(x + echo * 1.0)]) * v, -21


def murmur(idx):
    """People at a court at night, far off: speech-band noise with a slow babble and a few voices, faded in and out."""
    dur = 3.6 if idx == 1 else 4.2
    n = int(dur * SR); t = t_(n)
    out = np.zeros((2, n))
    for c in range(2):
        base = filt(noise(n), 'bandpass', [250, 2200])
        bab = 1 + 0.35 * sum(np.sin(2 * np.pi * rng.uniform(1.5, 5) * t + rng.uniform(0, 6.3)) for _ in range(5)) / 5
        out[c] = base * bab
    for v in range(7):
        f0 = rng.uniform(120, 260)
        on, ln = rng.uniform(0, dur - 0.8), rng.uniform(0.25, 0.7)
        ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.06 * np.sin(2 * np.pi * rng.uniform(3, 6) * t))) / SR
        vo = filt(signal.sawtooth(ph), 'bandpass', [500, 1100])
        env = np.clip((t - on) / 0.06, 0, 1) * np.clip((on + ln - t) / 0.12, 0, 1)
        p = rng.uniform(-0.7, 0.7); th = (p + 1) * np.pi / 4
        out[0] += vo * env * np.cos(th) * 0.35
        out[1] += vo * env * np.sin(th) * 0.35
    out *= np.interp(t, [0, 0.6, dur - 1.0, dur], [0, 1, 1, 0])
    return out / np.abs(out).max(), -30


def tick(idx):
    """The score flipping: a click and a short A5 or C6."""
    n = int(0.16 * SR); t = t_(n); f = hz([81, 84][(idx - 1) % 2])
    x = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.04) + filt(noise(n), 'bandpass', [2000, 7000]) * np.exp(-t / 0.0015) * 0.5
    return fade_tail(x * np.minimum(1, t / 0.0004)), -26


def thud(idx):
    """The final: a low hit and a soft horn on A and E, short, filtered, under the score landing."""
    n = int(0.9 * SR); t = t_(n)
    f = 45 + 80 * np.exp(-t / 0.03)
    hit = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18) * np.minimum(1, t / 0.001)
    horn = sum(signal.square(2 * np.pi * hz(m) * t, 0.5) * a for m, a in [(45, 0.6), (52, 0.45), (57, 0.3)])
    horn = filt(horn, 'lowpass', 900) * np.interp(t, [0, 0.02, 0.38, 0.55, 0.9], [0, 1, 0.8, 0, 0]) * 0.35
    x = hit + horn
    return fade_tail(x / np.abs(x).max()), -22


def chime(idx):
    """You're in: E5, A5 and E6, a soft bell."""
    out = np.zeros(int(1.0 * SR))
    for d, m in [(0, 76), (0.06, 81), (0.12, 88)]:
        n = len(out) - int(d * SR); t = t_(n); f = hz(m)
        out[int(d * SR):] += (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.15)) * np.exp(-t / 0.35) * np.minimum(1, t / 0.002)
    return fade_tail(out), -21


OWN = {'bounce': bounce, 'murmur': murmur, 'tick': tick, 'thud': thud, 'chime': chime}


def effect(sound, idx):
    if sound in OWN:
        return OWN[sound](idx)
    return R.sfx(sound, idx)  # whoosh, notify, pin, swipe, card, tap, pop, crowd: pitched on C D F G A, all in A minor


def main():
    groove, button = music()
    k = lin(GROOVE_LUFS - loudness(groove))
    groove = groove * k
    groove = compress(groove, true_peak_db(groove) - 8, 2.5, 0.006, 0.15)
    groove = groove * lin(GROOVE_LUFS - loudness(groove))
    button = button * lin(true_peak_db(groove) + 1 - true_peak_db(button))
    tail = int(0.3 * SR)
    button[:, -tail:] *= np.linspace(1, 0, tail) ** 2

    top, ducked = np.zeros((2, N)), np.zeros((2, N))
    import re
    for cue in T['SFX']:
        m = re.search(r'(\d+)$', cue['name'])
        x, level = effect(cue['sound'], int(m.group(1)) if m else 1)
        x = stereo(x)
        x = x * lin(level) / np.abs(x).max()
        place(ducked if cue.get('duck') else top, x, cue['at'] * SPF)
    top += button

    write(HERE / 'music.wav', groove)
    write(HERE / 'sfx.wav', top)
    write(HERE / 'sfx_duck.wav', ducked)
    print(json.dumps({'grooveLufs': round(float(loudness(groove)), 2), 'grooveTp': round(true_peak_db(groove), 2), 'buttonTp': round(true_peak_db(button), 2),
                      'sfxTp': round(true_peak_db(top), 2), 'sfxDuckTp': round(true_peak_db(ducked), 2), 'seconds': N / SR, 'cues': len(T['SFX']),
                      'gate': round(at(K_END, GATE_STEP, False) / SPF, 2), 'key': T['KEY'], 'bpm': T['BPM']}))
    print('wrote audio/explainers/01/{music,sfx,sfx_duck}.wav')


if __name__ == '__main__':
    main()
