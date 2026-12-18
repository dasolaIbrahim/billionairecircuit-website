"""Re-voice an ARENA explainer: regenerate every voice-over line with one engine and voice, fit each line to its beat,
re-mix it over that video's music and effects, master to -14 LUFS, and swap the sound in the rendered MP4.

    python3 audio/explainers/revoice.py --video 01 --voice kokoro:am_puck
    python3 audio/explainers/revoice.py --video 01 --voice yarngpt:idera --whisper
    python3 audio/explainers/revoice.py --video 01 --mix-only           # keep the takes in vo/, re-mix and re-mux
    python3 audio/explainers/revoice.py --video 01 --voice kokoro:am_puck --no-mux --out-tag ng-test

Run it from launch_videos/ (any directory works; paths are resolved from this file).

What one video folder, audio/explainers/<NN>/, holds:

    vo_lines.json   the script: {"voice": "kokoro:am_puck", "fps": 30,
                                 "lines": [{"id": "l1", "text": "...", "start": 45, "max_frames": 90}, ...]}
                    `start` is the frame the line starts on; `max_frames` is the most frames it may run (the beat it
                    has before the next line or cut). Optional per line: "speed" (Kokoro speed, default 1.0).
                    `text` is what is said, spelled the way it should be spoken ("seven PM", "three thousand naira").
    vo/<id>.wav     written here: each take, trimmed to the voice, fitted to max_frames.
    vo/takes.json   written here: what was made (engine, voice, length, tempo change per line).
    music.wav       the video's music, full length, at 48 kHz, NOT ducked and NOT mastered (the cue script makes it).
    sfx.wav         optional: the effects that stay on top of the voice (taps, chimes, pings), full length.
    sfx_duck.wav    optional: the effects that duck with the music (whooshes, crowd, swipes), full length.
    mix.py          optional: if it exists it is run instead of the generic mix below (`python3 -I mix.py`), after the
                    takes are written; it must write public/explainers/<NN>/mix.wav itself.

The generic mix (the default): each line high-passed, de-boomed, given presence, compressed and levelled to -16 LUFS;
the music and sfx_duck ducked 9 dB under every line (100 ms down ending at the line, 350 ms back up from 120 ms after
it); everything summed and mastered with one gain curve to -14 LUFS under a -2.5 dBTP true-peak ceiling (AAC in the MP4
adds up to about 1.3 dB, so the MP4 lands at or under -1 dBTP). It writes:

    public/explainers/<NN>/mix.wav           the master, which the composition plays
    audio/explainers/<NN>/mix_report.json    the measurements below
    audio/explainers/<NN>/out/*.wav          stems for checking (vo, music, sfx), not committed

Then, unless --no-mux, the master replaces the sound in out/arena-final/explainers/ARENA_explainer_<NN>_*.mp4 (video
stream copied, AAC 320 kb/s), and the MP4 is measured with ffmpeg's ebur128.

Engines:
  kokoro:<voice>   kokoro-onnx 0.6.1, model v1.0 in ~/.cache/kokoro (or $KOKORO_DIR); see audio/vo/make_vo.py for
                   the download. Lagos words are fixed at the phoneme level (LEXICON below): naira, Surulere, Ikeja.
  yarngpt:<voice>  YarnGPT through audio/vo/make_vo_ng.py (the Nigerian-voice work). This script imports that file and
                   calls the first of synthesize / synth / say / tts / generate it defines, as fn(text, voice) returning
                   (samples, sample_rate) or a path to a WAV. Or set $YARNGPT_CMD to a shell command with {text},
                   {voice} and {out} in it, which must write a WAV to {out}.

Fitting: a take longer than max_frames is sped up with ffmpeg's atempo (pitch kept) by up to 1.08x; a take that still
does not fit is kept at 1.08x and reported as a warning (and fails the overlap check if it runs into the next line).

--whisper runs openai-whisper "base" on every take and reports each word it did not hear.

Nobody in the loop can listen: every check here is a measurement. A person should listen before anything is posted.
"""

import argparse
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

HERE = Path(__file__).resolve().parent            # audio/explainers/
ROOT = HERE.parents[1]                            # launch_videos/
SR = 48000
MAX_TEMPO = 1.08
DUCK_DB = -9.0
VO_LUFS = -16.0
VO_PLR = 9.5
TARGET_LUFS = -14.0
CEILING = -2.5

# Phoneme fixes for Kokoro (espeak's guesses for Lagos words). Naira is NYE-ra in Lagos; Surulere is shoo-roo-LEH-reh;
# Ikeja is ee-KEH-ja.
LEXICON = {
    'nˈɛɹə': 'nˈaɪɹə',
    'sˈɜːɹuːlɚ': 'ʃˌuːɹuːlˈeɪɹeɪ',
    'ˈaɪkdʒə': 'iːkˈeɪdʒə',
}


# ---------------------------------------------------------------- dsp

def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))


def lin(d):
    return 10 ** (d / 20)


def stereo(x):
    return np.vstack([x, x]) if x.ndim == 1 else x


def filt(x, kind, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype=kind, fs=SR, output='sos'), x, axis=-1)


def peaking(x, f0, gain_db, q=1.0):
    a = 10 ** (gain_db / 40)
    w = 2 * np.pi * f0 / SR
    al = np.sin(w) / (2 * q)
    b = [1 + al * a, -2 * np.cos(w), 1 - al * a]
    den = [1 + al / a, -2 * np.cos(w), 1 - al / a]
    return signal.lfilter(np.array(b) / den[0], np.array(den) / den[0], x, axis=-1)


def loudness(x):
    import pyloudnorm
    return pyloudnorm.Meter(SR).integrated_loudness(stereo(x).T)


def true_peak_env(x):
    x = stereo(x)
    up = signal.resample_poly(x, 4, 1, axis=-1)
    m = np.abs(up).max(axis=0)
    n = x.shape[-1]
    return m[: n * 4].reshape(n, 4).max(axis=1)


def true_peak_db(x):
    return float(db(true_peak_env(x).max()))


def _release(target, release_s):
    r = np.exp(-1 / (release_s * SR))
    out = np.empty_like(target)
    g = 1.0
    for i, t in enumerate(target):
        g = t if t < g else r * g + (1 - r) * t
        out[i] = g
    return out


def limiter_gain(x, ceiling_db, lookahead_s=0.003, release_s=0.08):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    need = np.minimum(1.0, lin(ceiling_db) / np.maximum(true_peak_env(x), 1e-9))
    w = max(1, int(lookahead_s * SR))
    held = minimum_filter1d(need, 2 * w + 1, origin=0)
    smooth = np.minimum(uniform_filter1d(held, w, origin=0), held)
    return _release(smooth, release_s)


def compress(x, threshold_db, ratio, attack_s=0.003, release_s=0.1, knee_db=6):
    env = np.abs(stereo(x)).max(axis=0)
    over = db(env) - threshold_db
    gr = np.where(over <= -knee_db / 2, 0, np.where(over >= knee_db / 2, over * (1 - 1 / ratio), (1 - 1 / ratio) * (over + knee_db / 2) ** 2 / (2 * knee_db)))
    target = lin(-gr)
    a, r = np.exp(-1 / (attack_s * SR)), np.exp(-1 / (release_s * SR))
    g, out = 1.0, np.empty_like(target)
    for i, t in enumerate(target):
        g = a * g + (1 - a) * t if t < g else r * g + (1 - r) * t
        out[i] = g
    return x * out


def read(path):
    x, sr = sf.read(str(path), always_2d=True)
    x = x.T.astype(np.float64)
    if sr != SR:
        from math import gcd
        g = gcd(sr, SR)
        x = signal.resample_poly(x, SR // g, sr // g, axis=-1)
    return x


def write(path, x, subtype='PCM_24'):
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), stereo(x).T.astype(np.float32), SR, subtype=subtype)


def tidy(x, sr):
    """Trim a take to the voice with 30 ms of air either side and 8 ms fades, so its length is its speech."""
    env = np.abs(x)
    on = np.where(env > env.max() * 0.02)[0]
    a, b = max(0, on[0] - int(0.03 * sr)), min(len(x), on[-1] + int(0.03 * sr))
    x = x[a:b].copy()
    n = int(0.008 * sr)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


# ---------------------------------------------------------------- engines

class KokoroEngine:
    def __init__(self, voice):
        from kokoro_onnx import Kokoro
        d = Path(os.environ.get('KOKORO_DIR', Path.home() / '.cache' / 'kokoro'))
        model, voices = d / 'kokoro-v1.0.onnx', d / 'voices-v1.0.bin'
        if not model.exists() or not voices.exists():
            sys.exit(f'No Kokoro model in {d}: see the setup at the top of audio/vo/make_vo.py.')
        self.k = Kokoro(str(model), str(voices))
        self.voice = voice
        self.lang = 'en-gb' if voice.startswith('b') else 'en-us'

    def say(self, text, speed=1.0):
        ph = self.k.tokenizer.phonemize(text, self.lang)
        for a, b in LEXICON.items():
            ph = ph.replace(a, b)
        audio, sr = self.k.create(ph, voice=self.voice, speed=speed, lang=self.lang, is_phonemes=True)
        return np.asarray(audio, dtype=np.float64), sr, {'phonemes': ph, 'speed': speed}


class YarnEngine:
    """YarnGPT, through the Nigerian-voice agent's audio/vo/make_vo_ng.py, or $YARNGPT_CMD."""
    NAMES = ['synthesize', 'synth', 'say', 'tts', 'generate']

    def __init__(self, voice):
        self.voice = voice
        self.cmd = os.environ.get('YARNGPT_CMD')
        self.fn = None
        if self.cmd:
            return
        path = ROOT / 'audio' / 'vo' / 'make_vo_ng.py'
        if not path.exists():
            sys.exit(f'yarngpt: {path.relative_to(ROOT)} is not there yet, and $YARNGPT_CMD is not set. '
                     'Use kokoro:am_puck until the Nigerian-voice script is in place.')
        spec = importlib.util.spec_from_file_location('make_vo_ng', path)
        mod = importlib.util.module_from_spec(spec)
        sys.argv_saved, sys.argv = sys.argv, [str(path)]  # keep its argparse (if any, at import) away from ours
        try:
            spec.loader.exec_module(mod)
        finally:
            sys.argv = sys.argv_saved
        for n in self.NAMES:
            if callable(getattr(mod, n, None)):
                self.fn = getattr(mod, n)
                break
        if not self.fn:
            found = [n for n in dir(mod) if callable(getattr(mod, n)) and not n.startswith('_')]
            sys.exit(f'yarngpt: make_vo_ng.py defines none of {self.NAMES} (it has {found}). '
                     'Set $YARNGPT_CMD="python3 audio/vo/make_vo_ng.py ... {text} {voice} {out}" instead.')

    def say(self, text, speed=1.0):
        if self.cmd:
            with tempfile.TemporaryDirectory() as d:
                out = Path(d) / 'take.wav'
                cmd = self.cmd.format(text=shlex.quote(text), voice=shlex.quote(self.voice), out=shlex.quote(str(out)))
                subprocess.run(cmd, shell=True, check=True, cwd=ROOT)
                x, sr = sf.read(str(out), always_2d=True)
                return x.mean(axis=1), sr, {}
        r = self.fn(text, self.voice)
        if isinstance(r, (str, Path)):
            x, sr = sf.read(str(r), always_2d=True)
            return x.mean(axis=1), sr, {}
        x, sr = r[0], r[1]
        x = np.asarray(x, dtype=np.float64).reshape(-1) if np.ndim(x) == 1 or min(np.shape(x)) == 1 else np.asarray(x, dtype=np.float64).mean(axis=0)
        return x, int(sr), {}


def engine(spec):
    kind, _, voice = spec.partition(':')
    if kind == 'kokoro':
        return KokoroEngine(voice or 'am_puck')
    if kind == 'yarngpt':
        return YarnEngine(voice or 'idera')
    sys.exit(f'--voice is kokoro:<voice> or yarngpt:<voice>, not {spec!r}')


def atempo(x, sr, tempo):
    """Speed a take up by `tempo` with ffmpeg's atempo, keeping the pitch."""
    with tempfile.TemporaryDirectory() as d:
        a, b = Path(d) / 'a.wav', Path(d) / 'b.wav'
        sf.write(str(a), x.astype(np.float32), sr, subtype='FLOAT')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(a), '-af', f'atempo={tempo:.5f}', str(b)], check=True)
        y, _ = sf.read(str(b))
    return np.asarray(y, dtype=np.float64)


# ---------------------------------------------------------------- the takes

def make_takes(vdir, voice_spec, only=None):
    spec = json.loads((vdir / 'vo_lines.json').read_text())
    fps = spec.get('fps', 30)
    eng = engine(voice_spec)
    (vdir / 'vo').mkdir(exist_ok=True)
    takes, warnings = [], []
    for line in spec['lines']:
        if only and line['id'] not in only:
            continue
        x, sr, meta = eng.say(line['text'], line.get('speed', 1.0))
        x = tidy(x, sr)
        frames = int(np.ceil(len(x) / sr * fps))
        tempo = 1.0
        if frames > line['max_frames']:
            raw = x
            tempo = min(len(x) / sr * fps / (line['max_frames'] - 0.5), MAX_TEMPO)
            while True:  # re-trimming after the stretch can leave a frame over: nudge until it fits or hits the cap
                x = tidy(atempo(raw, sr, tempo), sr)
                frames = int(np.ceil(len(x) / sr * fps))
                if frames <= line['max_frames'] or tempo >= MAX_TEMPO:
                    break
                tempo = min(tempo + 0.01, MAX_TEMPO)
            if frames > line['max_frames']:
                warnings.append(f"{line['id']}: {frames} frames at {tempo:.2f}x, {frames - line['max_frames']} over max_frames {line['max_frames']}")
        sf.write(str(vdir / 'vo' / f"{line['id']}.wav"), x.astype(np.float32), sr, subtype='PCM_24')
        takes.append({'id': line['id'], 'text': line['text'], 'start': line['start'], 'max_frames': line['max_frames'],
                      'seconds': round(len(x) / sr, 3), 'frames': frames, 'tempo': round(tempo, 3), **meta})
        print(f"  {line['id']:>6}  {len(x) / sr:5.2f} s  {frames:3d}/{line['max_frames']:3d} f  x{tempo:.2f}  {line['text']}")
    old = json.loads((vdir / 'vo' / 'takes.json').read_text()) if only and (vdir / 'vo' / 'takes.json').exists() else {'lines': []}
    keep = [t for t in old['lines'] if t['id'] not in {t['id'] for t in takes}]
    order = [l['id'] for l in spec['lines']]
    allt = sorted(keep + takes, key=lambda t: order.index(t['id']) if t['id'] in order else 1e9)
    (vdir / 'vo' / 'takes.json').write_text(json.dumps({'voice': voice_spec, 'fps': fps, 'lines': allt}, indent=1, ensure_ascii=False) + '\n')
    spec['voice'] = voice_spec
    (vdir / 'vo_lines.json').write_text(json.dumps(spec, indent=1, ensure_ascii=False) + '\n')
    for w in warnings:
        print('  WARNING', w)
    return warnings


# ---------------------------------------------------------------- the mix

def duck_curve(n, spans):
    t = np.arange(n) / SR
    g = np.zeros(n)
    for s, e in spans:
        down = np.clip((t - (s - 0.1)) / 0.1, 0, 1)
        up = np.clip(1 - (t - (e + 0.12)) / 0.35, 0, 1)
        g = np.minimum(g, DUCK_DB * np.minimum(down, up))
    return lin(g)


def rms_db(x):
    return float(db(np.sqrt(np.mean(np.square(x))) + 1e-12))


def generic_mix(vdir, nn):
    spec = json.loads((vdir / 'vo_lines.json').read_text())
    fps = spec.get('fps', 30)
    spf = SR // fps
    if not (vdir / 'music.wav').exists():
        sys.exit(f'{vdir.relative_to(ROOT)}/music.wav is missing: run the video\'s music cue script first.')
    music = stereo(read(vdir / 'music.wav'))
    n = music.shape[1]
    sfx = stereo(read(vdir / 'sfx.wav'))[:, :n] if (vdir / 'sfx.wav').exists() else np.zeros((2, n))
    sfx_duck = stereo(read(vdir / 'sfx_duck.wav'))[:, :n] if (vdir / 'sfx_duck.wav').exists() else np.zeros((2, n))
    pad = lambda x: np.pad(x, ((0, 0), (0, n - x.shape[1])))
    sfx, sfx_duck = pad(sfx), pad(sfx_duck)

    clips = []
    for line in spec['lines']:
        x = read(vdir / 'vo' / f"{line['id']}.wav")[0]
        x = filt(x, 'highpass', 90, 2)
        x = peaking(x, 220, -1.5, 0.8)
        x = peaking(x, 3200, 2.5, 0.9)
        x = compress(x, db(np.abs(x).max()) - 12, 4.0, 0.003, 0.1)
        x = x * lin(VO_LUFS - loudness(x))
        x = x * limiter_gain(x, VO_LUFS + VO_PLR, 0.0015, 0.05)
        x = x * lin(VO_LUFS - loudness(x))
        clips.append({**line, 'x': stereo(x), 'frames': int(np.ceil(len(x) / spf))})

    duck = duck_curve(n, [(c['start'] / fps, c['start'] / fps + c['x'].shape[1] / SR) for c in clips])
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
    pub = ROOT / 'public' / 'explainers' / nn
    write(pub / 'mix.wav', mix)
    out = vdir / 'out'
    write(out / 'vo-stem.wav', vo * G)
    write(out / 'music-stem.wav', mus * G)
    write(out / 'sfx-stem.wav', sfx * G)

    # The measurements.
    rep = {'video': nn, 'voice': spec.get('voice'), 'lufs': round(float(loudness(mix)), 2), 'truePeakDbtp': round(true_peak_db(mix), 2),
           'ceilingDbtp': CEILING, 'limiterMaxDb': round(float(-db(gl.min())), 2), 'masterGainDb': round(float(offset), 2),
           'clipped': int((np.abs(mix) >= 0.999).sum()), 'duckDb': DUCK_DB, 'voLufsEachLine': VO_LUFS, 'seconds': round(n / SR, 3)}
    issues = []
    for i, c in enumerate(clips):
        end = c['start'] + c['frames']
        if i + 1 < len(clips) and end > clips[i + 1]['start']:
            issues.append(f"{c['id']} runs {end - clips[i + 1]['start']} f into {clips[i + 1]['id']}")
        if c['frames'] > c['max_frames']:
            issues.append(f"{c['id']} is {c['frames'] - c['max_frames']} f over its max_frames")
        if end * spf > n:
            issues.append(f"{c['id']} runs past the end")
    gaps = [clips[i + 1]['start'] - (c['start'] + c['frames']) for i, c in enumerate(clips[:-1])]
    rep['voiceLines'] = {'issues': issues, 'smallestGapFrames': min(gaps) if gaps else None,
                         'lines': [{'id': c['id'], 'start': c['start'], 'frames': c['frames'], 'max': c['max_frames']} for c in clips]}
    band = lambda x: filt(x.mean(axis=0), 'bandpass', [300, 4000], 4)
    v, bg = band(vo * G), band((mus + sfx) * G)
    per = []
    for c in clips:
        a, b = c['start'] * spf, (c['start'] + c['frames']) * spf
        per.append(round(rms_db(v[a:b]) - rms_db(bg[a:b]), 1))
    rep['voiceOverBedDb'] = {'perLine': per, 'lowest': min(per), 'median': float(np.median(per))}
    m = music.mean(axis=0) * duck
    um = music.mean(axis=0)
    d = []
    for c in clips:
        a = c['start'] * spf
        if a > int(0.5 * SR):
            pre, dur = um[a + int(0.1 * SR): a + int(0.4 * SR)], m[a + int(0.1 * SR): a + int(0.4 * SR)]
            d.append(rms_db(pre) - rms_db(dur))
    rep['duckMeasuredDb'] = round(float(np.median(d)), 1) if d else None
    rep['sub30Dbfs'] = round(rms_db(filt(mix.mean(axis=0), 'lowpass', 30, 8)), 1)
    rep['over5kDbfs'] = round(rms_db(filt(mix.mean(axis=0), 'highpass', 5000, 8)), 1)
    (vdir / 'mix_report.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n')
    return rep


def find_mp4(nn):
    d = ROOT / 'out' / 'arena-final' / 'explainers'
    c = sorted(p for p in d.glob(f'ARENA_explainer_{nn}_*.mp4') if not re.search(r'_(ng|picture|silent|tmp)', p.stem))
    return c[0] if c else None


def ebur128(path):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    s = err[err.rfind('Summary:'):]
    return {'lufs': float(re.search(r'I:\s+(-?[\d.]+) LUFS', s).group(1)), 'truePeakDbtp': float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s).group(1)),
            'lra': float(re.search(r'LRA:\s+(-?[\d.]+) LU', s).group(1))}


def mux(mp4, wav, out=None):
    out = out or mp4
    tmp = mp4.with_name(mp4.stem + '.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mp4), '-i', str(wav), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-shortest', '-movflags', '+faststart', str(tmp)], check=True)
    tmp.replace(out)
    return out


# ---------------------------------------------------------------- whisper

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'twenty thirty forty fifty sixty seventy eighty ninety'.split()


def spoken(n):
    """A whole number as words, so "7 PM" and "3,000" heard by whisper match "seven PM" and "three thousand"."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10 - 2] + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' ' + spoken(n % 100))
    if n < 1_000_000:
        return spoken(n // 1000) + ' thousand' + ('' if n % 1000 == 0 else ' ' + spoken(n % 1000))
    return str(n)


def words(s):
    s = s.lower().replace('’', "'").replace('₦', ' naira ').replace('p.m.', 'pm').replace('a.m.', 'am')
    s = re.sub(r'(\d),(\d{3})', r'\1\2', s)
    s = re.sub(r'\d+', lambda m: ' ' + spoken(int(m.group())) + ' ', s)
    s = re.sub(r"[^a-z' ]+", ' ', s).replace('-', ' ')
    return [w.strip("'") for w in s.split() if w.strip("'")]


def whisper_model(model='base'):
    """Whisper "base": openai-whisper's own checkpoint if it is cached or can be fetched, else the same model from
    OpenAI's Hugging Face repo (openai/whisper-base) through transformers. Returns fn(samples_16k) -> text."""
    if (Path.home() / '.cache' / 'whisper' / f'{model}.pt').exists():
        import whisper
        m = whisper.load_model(model)
        return lambda x: m.transcribe(x, language='en', fp16=False, temperature=0)['text'], f'openai-whisper {model}'
    # openai-whisper's checkpoint host can be blocked by the network policy; the same weights are in OpenAI's Hugging
    # Face repo. Xet transfers can be blocked too, so fetch over plain LFS.
    os.environ.setdefault('HF_HUB_DISABLE_XET', '1')
    from transformers import pipeline
    asr = pipeline('automatic-speech-recognition', model=f'openai/whisper-{model}', device='cpu')
    return lambda x: asr({'raw': x, 'sampling_rate': 16000}, generate_kwargs={'language': 'en', 'task': 'transcribe'})['text'], f'openai/whisper-{model} (transformers)'


def whisper_check(vdir, model='base'):
    transcribe, name = whisper_model(model)
    spec = json.loads((vdir / 'vo_lines.json').read_text())
    rows, total, heard = [], 0, 0
    for line in spec['lines']:
        x, sr = sf.read(str(vdir / 'vo' / f"{line['id']}.wav"))
        if x.ndim > 1:
            x = x.mean(axis=1)
        if sr != 16000:
            from math import gcd
            g = gcd(sr, 16000)
            x = signal.resample_poly(x, 16000 // g, sr // g)
        text = transcribe(x.astype(np.float32))
        r = {'text': text}
        want, got = words(line['text']), words(r['text'])
        gotset = set(got)
        from difflib import SequenceMatcher
        missing, near = [], []
        for w in want:
            if w in gotset:
                continue
            # A place name heard close to its spelling ("Lecki" for Lekki) is reported as near, not as missed.
            best = max(got, key=lambda g: SequenceMatcher(None, w, g).ratio(), default='')
            (near if best and SequenceMatcher(None, w, best).ratio() >= 0.6 else missing).append(f'{w}~{best}' if best else w)
        total += len(want)
        heard += len(want) - len(missing) - len(near)
        rows.append({'id': line['id'], 'said': line['text'], 'heard': r['text'].strip(), 'missing': missing, 'near': near})
        tag = 'ok  ' if not missing and not near else ('near' if not missing else 'MISS')
        print(f"  {line['id']:>6}  {tag}  heard: {r['text'].strip()}" + (f"   near: {near}" if near else '') + (f"   missing: {missing}" if missing else ''))
    rep = {'model': name, 'words': total, 'heard': heard, 'near': sum(len(r['near']) for r in rows), 'lines': rows}
    (vdir / 'whisper.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n')
    print(f"  {name}: {heard}/{total} words heard exactly, {rep['near']} near (names), {total - heard - rep['near']} missed")
    return rep


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--video', required=True, help='01, 02, 03 or 04')
    ap.add_argument('--voice', help='kokoro:<voice> or yarngpt:<voice> (default: the voice in vo_lines.json)')
    ap.add_argument('--lines', help='only regenerate these line ids, comma-separated')
    ap.add_argument('--mix-only', action='store_true', help='keep the takes in vo/, re-mix and re-mux')
    ap.add_argument('--no-mux', action='store_true', help='do not touch the MP4')
    ap.add_argument('--mp4', help='the MP4 to re-mux (default: out/arena-final/explainers/ARENA_explainer_<NN>_*.mp4)')
    ap.add_argument('--out-tag', help='write the re-muxed MP4 next to the original as <name>_<tag>.mp4 instead of replacing it')
    ap.add_argument('--whisper', action='store_true', help='transcribe every take with whisper base and report missed words')
    a = ap.parse_args()
    nn = f'{int(a.video):02d}'
    vdir = HERE / nn
    if not (vdir / 'vo_lines.json').exists():
        sys.exit(f'No {vdir.relative_to(ROOT)}/vo_lines.json')
    spec = json.loads((vdir / 'vo_lines.json').read_text())
    voice = a.voice or spec.get('voice', 'kokoro:am_puck')
    warnings = []
    if not a.mix_only:
        print(f'video {nn}: voicing {len(spec["lines"])} lines with {voice}')
        warnings = make_takes(vdir, voice, set(a.lines.split(',')) if a.lines else None)
    if a.whisper:
        whisper_check(vdir)
    if (vdir / 'mix.py').exists():
        print(f'video {nn}: running its own mix.py')
        subprocess.run([sys.executable, '-I', str(vdir / 'mix.py')], check=True, cwd=ROOT)
        rep = json.loads((vdir / 'mix_report.json').read_text()) if (vdir / 'mix_report.json').exists() else {}
    else:
        rep = generic_mix(vdir, nn)
    print(f"video {nn}: mix {rep.get('lufs')} LUFS, {rep.get('truePeakDbtp')} dBTP, limiter {rep.get('limiterMaxDb')} dB, "
          f"voice over bed lowest {rep.get('voiceOverBedDb', {}).get('lowest')} dB, duck {rep.get('duckMeasuredDb')} dB")
    for i in rep.get('voiceLines', {}).get('issues', []):
        print('  ISSUE', i)
    wav = ROOT / 'public' / 'explainers' / nn / 'mix.wav'
    if not a.no_mux:
        mp4 = Path(a.mp4) if a.mp4 else find_mp4(nn)
        if mp4 and mp4.exists():
            out = mp4.with_name(f'{mp4.stem}_{a.out_tag}.mp4') if a.out_tag else None
            res = mux(mp4, wav, out)
            m = ebur128(res)
            rep['mp4'] = {'file': str(res.relative_to(ROOT)), **m}
            (vdir / 'mix_report.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n')
            ok = abs(m['lufs'] - TARGET_LUFS) <= 0.5 and m['truePeakDbtp'] <= -1.0
            print(f"video {nn}: {res.relative_to(ROOT)}: {m['lufs']} LUFS, {m['truePeakDbtp']} dBTP, LRA {m['lra']} LU  {'ok' if ok else 'OUT OF SPEC'}")
        else:
            print(f'video {nn}: no MP4 to re-mux yet (render it first, then run with --mix-only)')
    bad = rep.get('voiceLines', {}).get('issues') or warnings
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
