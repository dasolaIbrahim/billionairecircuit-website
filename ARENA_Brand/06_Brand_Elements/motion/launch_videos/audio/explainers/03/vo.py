"""Video 3's voice-over with Kokoro: every line in vo_lines.json to vo/<id>.wav, trimmed to the voice.

    python3 audio/explainers/03/vo.py              # all lines, in the voice vo_lines.json names (kokoro:am_puck)
    python3 audio/explainers/03/vo.py l2 l5        # only these lines

The model files live in ~/.cache/kokoro (setup: audio/vo/make_vo.py). This writes the takes as they come out of the
model (24 kHz, mono) and prints each one's length against its max_frames; mix.py places them. The shared
audio/explainers/revoice.py can re-voice the same vo_lines.json with another engine and then runs mix.py.
Nobody listened to these takes: a person should listen before anything is posted.
"""

import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
KOKORO_DIR = Path(os.environ.get('KOKORO_DIR', Path.home() / '.cache' / 'kokoro'))

# espeak's guesses for Lagos words, fixed at the phoneme level (the same fixes as audio/explainers/revoice.py):
# Surulere is shoo-roo-LAY-ray, Ikeja is ee-KAY-ja.
LEXICON = {
    'nˈɛɹə': 'nˈaɪɹə',
    'sˈɜːɹuːlɚ': 'ʃˌuːɹuːlˈeɪɹeɪ',
    'ˈaɪkdʒə': 'iːkˈeɪdʒə',
}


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


def main():
    spec = json.loads((HERE / 'vo_lines.json').read_text())
    kind, _, voice = spec['voice'].partition(':')
    if kind != 'kokoro':
        sys.exit(f"vo.py makes Kokoro takes only; for {spec['voice']} use audio/explainers/revoice.py")
    from kokoro_onnx import Kokoro
    k = Kokoro(str(KOKORO_DIR / 'kokoro-v1.0.onnx'), str(KOKORO_DIR / 'voices-v1.0.bin'))
    only = set(sys.argv[1:])
    (HERE / 'vo').mkdir(exist_ok=True)
    fps = spec['fps']
    for line in spec['lines']:
        if only and line['id'] not in only:
            continue
        ph = k.tokenizer.phonemize(line['text'], 'en-us')
        for a, b in LEXICON.items():
            ph = ph.replace(a, b)
        x, sr = k.create(ph, voice=voice, speed=line.get('speed', 1.0), lang='en-us', is_phonemes=True)
        x = tidy(np.asarray(x, dtype=np.float32), sr)
        sf.write(HERE / 'vo' / f"{line['id']}.wav", x, sr, subtype='PCM_24')
        frames = int(np.ceil(len(x) / sr * fps))
        flag = '' if frames <= line['max_frames'] else f'  OVER by {frames - line["max_frames"]} f'
        print(f"{line['id']}  {len(x) / sr:5.2f} s  {frames:3d}/{line['max_frames']} f  start {line['start']}  {ph}{flag}")


if __name__ == '__main__':
    main()
