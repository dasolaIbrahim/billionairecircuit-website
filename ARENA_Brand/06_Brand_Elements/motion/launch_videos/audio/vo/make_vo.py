"""The ARENA reels' voice-over, made with Kokoro TTS (kokoro-onnx).

    python3 audio/vo/make_vo.py                 # the final lines, in VOICE, to audio/vo/lines/ and audio/vo/vo.json
    python3 audio/vo/make_vo.py --try am_michael,af_heart,am_fenrir,bf_emma,am_puck --out /tmp/vo-try
                                                # the same lines in each voice, with the measurements that chose VOICE

Setup, once (the model files stay out of git, in ~/.cache/kokoro or $KOKORO_DIR):

    pip install kokoro-onnx soundfile librosa
    mkdir -p ~/.cache/kokoro && cd ~/.cache/kokoro
    curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
    curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin

The lines are written to be said, one per story beat. src/product/timing.ts places each one (VO) and reads vo.json for
the lengths; audio/reel/score.py mixes them over the music. Nobody listened to the takes: the voice was chosen by
measurement (--try prints the table), so a person should listen before posting.
"""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
KOKORO_DIR = Path(os.environ.get('KOKORO_DIR', Path.home() / '.cache' / 'kokoro'))
FPS = 30

# The voice: American male "Puck". Of the five tried (am_michael, af_heart, am_fenrir, bf_emma, am_puck) it scores
# highest on energy plus warmth: the warmest by a clear margin (most low-mid against presence, lowest spectral centroid)
# and second on energy (the fastest read; Fenrir moves its pitch more). See --try for the table.
VOICE = 'am_puck'
SPEED = 1.0
LANG = 'en-us'

# One line per beat. `id` is what timing.ts (the 26 s reel) and timing15.ts (the 15 s cut) place.
SCRIPT = [
    ('hook', "Game tonight? There's one near you."),
    ('find', "Open ARENA and find a court close by, right there on the map."),
    ('who', "See who's already playing, and how many slots are left."),
    ('book', "Book your slot. Seven PM, three thousand naira."),
    ('booked', "You're in."),
    ('play', "Now go and play."),
    ('win', "Winner stays on."),
    ('share', "Then drop the score in the group chat."),
    ('end', "ARENA. Get the app. Launching in Lagos."),
    # The 15 s cut's own lines (it reuses "You're in." and "Now go and play.").
    ('hook15', "Game tonight?"),
    ('find15', "Find a court near you."),
    ('book15', "Book seven PM, three thousand naira."),
    ('end15', "ARENA. Launching in Lagos."),
]
CUTS = {
    'hero': ['hook', 'find', 'who', 'book', 'booked', 'play', 'win', 'share', 'end'],  # 61 words
    'cut15': ['hook15', 'find15', 'book15', 'booked', 'play', 'end15'],  # 23 words
}

# A touch faster where a line has to fit its beat: the end line finishes before the music's last hit.
SPEEDS = {'end': 1.08}

# Words the phonemiser gets wrong for Lagos. Naira is said NYE-ra there; espeak says NAIR-a.
LEXICON = {'nˈɛɹə': 'nˈaɪɹə'}


def load():
    from kokoro_onnx import Kokoro
    model, voices = KOKORO_DIR / 'kokoro-v1.0.onnx', KOKORO_DIR / 'voices-v1.0.bin'
    if not model.exists() or not voices.exists():
        sys.exit(f'No Kokoro model in {KOKORO_DIR}. Download kokoro-v1.0.onnx and voices-v1.0.bin (see the top of this file).')
    return Kokoro(str(model), str(voices))


def say(k, text, voice, speed=SPEED, lang=LANG):
    ph = k.tokenizer.phonemize(text, lang)
    for a, b in LEXICON.items():
        ph = ph.replace(a, b)
    audio, sr = k.create(ph, voice=voice, speed=speed, lang=lang, is_phonemes=True)
    return np.asarray(audio, dtype=np.float32), sr, ph


def tidy(x, sr):
    """Trim to the voice, with 30 ms of air either side and short fades, so a clip's length is its speech."""
    env = np.abs(x)
    on = np.where(env > env.max() * 0.02)[0]
    a, b = max(0, on[0] - int(0.03 * sr)), min(len(x), on[-1] + int(0.03 * sr))
    x = x[a:b].copy()
    n = int(0.008 * sr)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def measure(xs, sr, words):
    import librosa
    x = np.concatenate(xs)
    dur = len(x) / sr
    f0, voiced, _ = librosa.pyin(x, fmin=60, fmax=500, sr=sr, frame_length=1024, hop_length=240)
    f = f0[voiced & ~np.isnan(f0)]
    st = 12 * np.log2(f / np.median(f))
    S = np.abs(librosa.stft(x, n_fft=2048, hop_length=512)) ** 2
    fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    band = lambda lo, hi: S[(fr >= lo) & (fr < hi)].sum()
    rms = librosa.feature.rms(y=x, frame_length=1024, hop_length=240)[0]
    rdb = 20 * np.log10(rms[rms > rms.max() * 0.05] + 1e-9)
    return {
        'seconds': round(dur, 2),
        'words_per_s': round(words / dur, 2),
        'pitch_span_st': round(float(np.percentile(st, 90) - np.percentile(st, 10)), 1),
        'dynamics_db': round(float(rdb.std()), 1),
        'warmth_db': round(float(10 * np.log10(band(100, 500) / band(2000, 5000))), 1),
        'centroid_hz': int(librosa.feature.spectral_centroid(y=x, sr=sr).mean()),
    }


def trial(voices, out):
    """Every line in every voice, then a table. Energy is pitch span, pace and dynamics; warmth is low-mid over
    presence and a low spectral centroid. Each is a z-score across the voices tried."""
    k = load()
    out.mkdir(parents=True, exist_ok=True)
    hero = [(i, t) for i, t in SCRIPT if i in CUTS['hero']]
    words = sum(len(t.split()) for _, t in hero)
    rows = []
    for v in voices:
        lang = 'en-gb' if v.startswith('b') else 'en-us'
        xs = []
        for lid, text in hero:
            x, sr, _ = say(k, text, v, lang=lang)
            x = tidy(x, sr)
            sf.write(out / f'{v}-{lid}.wav', x, sr)
            xs.append(x)
        rows.append({'voice': v, **measure(xs, sr, words)})
    z = lambda key, sign=1: [sign * (r[key] - np.mean([q[key] for q in rows])) / (np.std([q[key] for q in rows]) + 1e-9) for r in rows]
    energy = np.mean([z('pitch_span_st'), z('words_per_s'), z('dynamics_db')], axis=0)
    warmth = np.mean([z('warmth_db'), z('centroid_hz', -1)], axis=0)
    for r, e, w in zip(rows, energy, warmth):
        r['energy'], r['warmth'], r['score'] = round(float(e), 2), round(float(w), 2), round(float(e + w), 2)
    rows.sort(key=lambda r: -r['score'])
    keys = list(rows[0])
    print(' | '.join(keys))
    for r in rows:
        print(' | '.join(str(r[c]) for c in keys))
    print(f'\nPick: {rows[0]["voice"]} (highest energy plus warmth). Takes in {out}')


def final():
    k = load()
    lines = HERE / 'lines'
    lines.mkdir(exist_ok=True)
    meta = []
    for lid, text in SCRIPT:
        x, sr, ph = say(k, text, VOICE, speed=SPEEDS.get(lid, SPEED))
        x = tidy(x, sr)
        sf.write(lines / f'{lid}.wav', x, sr, subtype='PCM_24')
        sec = len(x) / sr
        meta.append({'id': lid, 'text': text, 'speed': SPEEDS.get(lid, SPEED), 'phonemes': ph, 'seconds': round(sec, 3), 'frames': int(np.ceil(sec * FPS))})
        print(f'{lid:7s} {sec:5.2f} s  {text}')
    text = dict(SCRIPT)
    words = {cut: sum(len(text[i].split()) for i in ids) for cut, ids in CUTS.items()}
    doc = {'voice': VOICE, 'speed': SPEED, 'lang': LANG, 'sampleRate': sr, 'words': words, 'cuts': CUTS, 'lines': meta}
    (HERE / 'vo.json').write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n')
    print(f'words per cut: {words}; wrote audio/vo/lines/*.wav and audio/vo/vo.json')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--try', dest='voices', help='comma-separated voices to compare')
    ap.add_argument('--out', default='/tmp/arena-vo-try')
    a = ap.parse_args()
    if a.voices:
        trial(a.voices.split(','), Path(a.out))
    else:
        final()
