"""Pitch 05 (ARENA for court owners, the cold-outreach film): the voice-over takes, made with Kokoro from vo_lines.json.

    python3 -I audio/pitch/05/vo.py             # every line, in the voice vo_lines.json names (kokoro:<voice>)

Writes vo/<id>.wav (trimmed to the voice) and vo/takes.json. A line's optional `say` is its text spelled for speech. The shared audio/explainers/revoice.py can re-voice the
same vo_lines.json with another engine later; this script only covers Kokoro. Nobody listened to the takes: a person
should listen before anything is posted.
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
KOKORO_DIR = Path(os.environ.get('KOKORO_DIR', Path.home() / '.cache' / 'kokoro'))

# espeak's guesses for Lagos words, fixed at the phoneme level (the same fixes as audio/explainers/revoice.py).
LEXICON = {'nˈɛɹə': 'nˈaɪɹə', 'sˈɜːɹuːlɚ': 'ʃˌuːɹuːlˈeɪɹeɪ'}


def tidy(x, sr):
    env = np.abs(x)
    on = np.where(env > env.max() * 0.02)[0]
    a, b = max(0, on[0] - int(0.03 * sr)), min(len(x), on[-1] + int(0.03 * sr))
    x = x[a:b].copy()
    n = int(0.008 * sr)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


def main():
    spec = json.loads((HERE / 'vo_lines.json').read_text())
    kind, _, voice = spec['voice'].partition(':')
    if kind != 'kokoro':
        sys.exit(f"vo.py only makes Kokoro takes; use audio/explainers/revoice.py for {spec['voice']}")
    from kokoro_onnx import Kokoro
    k = Kokoro(str(KOKORO_DIR / 'kokoro-v1.0.onnx'), str(KOKORO_DIR / 'voices-v1.0.bin'))
    fps = spec['fps']
    out = HERE / 'vo'
    out.mkdir(exist_ok=True)
    takes = []
    for line in spec['lines']:
        # `say` is the text spelled for speech (U S S D), when it differs from the script's `text`
        ph = k.tokenizer.phonemize(line.get('say', line['text']), 'en-us')
        for a, b in LEXICON.items():
            ph = ph.replace(a, b)
        speed = line.get('speed', 1.0)
        x, sr = k.create(ph, voice=voice, speed=speed, lang='en-us', is_phonemes=True)
        x = tidy(np.asarray(x, dtype=np.float64), sr)
        sf.write(out / f"{line['id']}.wav", x.astype(np.float32), sr, subtype='PCM_24')
        frames = int(np.ceil(len(x) / sr * fps))
        takes.append({'id': line['id'], 'text': line['text'], 'start': line['start'], 'max_frames': line['max_frames'],
                      'seconds': round(len(x) / sr, 3), 'frames': frames, 'tempo': 1.0, 'phonemes': ph, 'speed': speed})
        flag = '' if frames <= line['max_frames'] else f'  OVER by {frames - line["max_frames"]} f'
        print(f"{line['id']:>4} {len(x) / sr:5.2f} s {frames:4d}/{line['max_frames']:3d} f  {line['text']}{flag}")
    words = sum(len(l['text'].split()) for l in spec['lines'])
    (out / 'takes.json').write_text(json.dumps({'voice': spec['voice'], 'fps': fps, 'words': words, 'lines': takes}, indent=1, ensure_ascii=False) + '\n')
    print(f'{words} words')


if __name__ == '__main__':
    main()
