"""Video 2's voice-over with Kokoro: every line in vo_lines.json to vo/<id>.wav, trimmed to the voice.

    python3 audio/explainers/02/vo.py              # all lines, in the voice vo_lines.json names (kokoro:am_puck)
    python3 audio/explainers/02/vo.py l3 l4        # only these lines
    python3 audio/explainers/02/vo.py --words      # also print whisper's word timings per take (to line up the taps)

The model files live in ~/.cache/kokoro (setup: audio/vo/make_vo.py). Each take is written as it comes out of the
model (24 kHz, mono), and its length is printed against its max_frames. The shared audio/explainers/revoice.py mixes
them over music.wav, sfx.wav and sfx_duck.wav (score.py) into public/explainers/02/mix.wav:

    python3 -I audio/explainers/02/score.py
    python3 audio/explainers/02/vo.py
    python3 audio/explainers/revoice.py --video 02 --mix-only --no-mux

revoice.py can also re-voice the same vo_lines.json with another engine (a Nigerian voice when there is one).
Note: revoice.py's own Kokoro lexicon does not have the two fixes below, so for a Kokoro take use this file.

Nobody listened to these takes. They were checked with whisper "base" only: a person should listen before posting.
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
KOKORO_DIR = Path(os.environ.get('KOKORO_DIR', Path.home() / '.cache' / 'kokoro'))
FPS = 30

# espeak's guesses for Lagos words, fixed at the phoneme level. Naira is NYE-rah, Yaba is YAH-bah. With espeak's
# own "nerra" and "YAH-buh", whisper base heard "Nira" and "Yalba"; with these it hears "Naira" and "Yaba".
LEXICON = [
    ('nˈɛɹə', 'nˈaɪɹɑː'),
    ('nˈaɪɹə', 'nˈaɪɹɑː'),
    ('jˈɑːbə', 'jˈabɑ'),
]


def tidy(x, sr):
    """Trim to the voice, with 30 ms of air either side and 8 ms fades, so a take's length is its speech."""
    env = np.abs(x)
    on = np.where(env > env.max() * 0.02)[0]
    a, b = max(0, on[0] - int(0.03 * sr)), min(len(x), on[-1] + int(0.03 * sr))
    x = x[a:b].copy()
    n = int(0.008 * sr)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def word_times(path):
    import whisper
    ckpt = Path.home() / '.cache' / 'whisper' / 'base-from-hf.pt'
    m = whisper.load_model(str(ckpt) if ckpt.exists() else 'base')
    r = m.transcribe(str(path), language='en', fp16=False, temperature=0, word_timestamps=True)
    return [(w['word'].strip(), round(w['start'] * FPS), round(w['end'] * FPS)) for s in r['segments'] for w in s['words']]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    spec = json.loads((HERE / 'vo_lines.json').read_text())
    kind, _, voice = spec['voice'].partition(':')
    if kind != 'kokoro':
        sys.exit(f"vo.py makes Kokoro takes only; for {spec['voice']} use audio/explainers/revoice.py")
    from kokoro_onnx import Kokoro
    k = Kokoro(str(KOKORO_DIR / 'kokoro-v1.0.onnx'), str(KOKORO_DIR / 'voices-v1.0.bin'))
    (HERE / 'vo').mkdir(exist_ok=True)
    takes = []
    for line in spec['lines']:
        if args and line['id'] not in args:
            continue
        ph = k.tokenizer.phonemize(line['text'], 'en-us')
        for a, b in LEXICON:
            ph = ph.replace(a, b)
        speed = line.get('speed', 1.0)
        x, sr = k.create(ph, voice=voice, speed=speed, lang='en-us', is_phonemes=True)
        x = tidy(np.asarray(x, dtype=np.float64), sr)
        out = HERE / 'vo' / f"{line['id']}.wav"
        sf.write(str(out), x.astype(np.float32), sr, subtype='PCM_24')
        frames = int(np.ceil(len(x) / sr * FPS))
        ok = 'ok' if frames <= line['max_frames'] else f"OVER by {frames - line['max_frames']} f"
        print(f"{line['id']:>3}  {len(x) / sr:5.2f} s  {frames:3d}/{line['max_frames']:3d} f  {ok:12s} {line['text']}")
        takes.append({'id': line['id'], 'text': line['text'], 'start': line['start'], 'max_frames': line['max_frames'],
                      'seconds': round(len(x) / sr, 3), 'frames': frames, 'tempo': 1.0, 'phonemes': ph, 'speed': speed})
        if '--words' in sys.argv:
            print('     ', ' '.join(f'{w}@{line["start"] + a}' for w, a, _ in word_times(out)))
    if not args:
        (HERE / 'vo' / 'takes.json').write_text(json.dumps({'voice': spec['voice'], 'fps': FPS, 'lines': takes}, indent=1, ensure_ascii=False) + '\n')
    words = sum(len(l['text'].split()) for l in spec['lines'])
    print(f'{words} words')


if __name__ == '__main__':
    main()
