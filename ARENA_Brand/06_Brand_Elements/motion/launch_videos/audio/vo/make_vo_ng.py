"""ARENA voice-over in Nigerian-accented English, made with YarnGPT2 (an alternative to the Kokoro voice in make_vo.py).

    python3 audio/vo/make_vo_ng.py --say "Book seven PM, three thousand naira." --voice idera --out take.wav
    python3 audio/vo/make_vo_ng.py --samples        # all 12 voices on the same lines, the Whisper word check, the
                                                    # measurements and the sample reel, to out/arena-final/voices_ng/

From Python (audio/explainers/revoice.py --voice yarngpt:<voice> calls this):

    from make_vo_ng import synthesize
    samples, sample_rate = synthesize("Game tonight? There's one near you.", "idera")

YarnGPT2 is Saheed Azeez's Nigerian-accented English text-to-speech model (https://huggingface.co/saheedniyi/YarnGPT2,
Apache-2.0; code https://github.com/saheedniyi02/yarngpt, MIT). It is a SmolLM2-360M language model that writes
WavTokenizer audio codes word by word, after a short reference clip of the chosen speaker. The codes are turned into
24 kHz audio by WavTokenizer (Ji et al., https://github.com/jishengpeng/WavTokenizer, MIT), through OuteTTS 0.2.3's
decoder. The twelve English voices are zainab, idera, regina, chinenye, joke and remi (female) and jude, tayo, umar,
osagie, onye and emma (male).

Setup, once. Nothing here goes into git: the models stay in ~/.cache.

    python3 -m venv ~/.cache/yarngpt/venv
    ~/.cache/yarngpt/venv/bin/pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
    ~/.cache/yarngpt/venv/bin/pip install transformers==4.47.1 outetts==0.2.3 uroman inflect soundfile librosa \\
        pyloudnorm scipy pillow
    git clone https://github.com/saheedniyi02/yarngpt ~/.cache/yarngpt/yarngpt       # tested at 8bb0eb2
    cd ~/.cache/yarngpt
    curl -LO https://huggingface.co/novateur/WavTokenizer-medium-speech-75token/resolve/main/wavtokenizer_mediumdata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml
    # YarnGPT's checkpoint, wavtokenizer_large_speech_320_24k.ckpt (1,754,880,958 bytes). It was removed from the
    # WavTokenizer repo's main branch in March 2025, so it is fetched from the last revision that had it:
    curl -LO https://huggingface.co/novateur/WavTokenizer-large-speech-75token/resolve/c5512c1bd34afef082035923e4bae245f3da9e5f/wavtokenizer_large_speech_320_24k.ckpt
    # The YarnGPT2 weights (~730 MB) and Whisper base for the word check land in ~/.cache/huggingface on first use.

The venv keeps YarnGPT's pinned transformers away from everything else. When this file is imported by a Python that
cannot load YarnGPT (the system python3, say), synthesize() runs each take in the venv ($YARNGPT_PYTHON overrides
~/.cache/yarngpt/venv/bin/python). Torch uses $YARNGPT_THREADS threads, 2 by default (the CPUs are shared).

How a take is made:
- The text is spelt for speaking first (SAY below): YarnGPT lower-cases, turns digits into words and drops all
  punctuation, so "PM" has to be written as the letters.
- Take 0 is the model card's setting: temperature 0.1 and repetition penalty 1.1, which transformers runs greedily
  (do_sample is off), so it is the same every run. Takes 1, 2 ... sample at temperature 0.1 with seed 1000 + take, so
  a garbled line can be regenerated and every take is reproducible.
- Pauses inside a take longer than 0.5 s are shortened to 0.3 s (YarnGPT sometimes holds a word's slot for a second or
  more of silence). Then the take is trimmed to the voice with 30 ms either side, like make_vo.py's.
- synthesize(..., check=True) runs Whisper base on the take and, if a word is missed, tries up to `tries` takes and
  keeps the one with the most words heard (the earliest on a tie).

Nobody in the loop can listen: the voice choice and every check here are measurements. A person should listen to the
sample reel before a voice is used.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent                    # audio/vo/
ROOT = HERE.parents[1]                                    # launch_videos/
CACHE = Path(os.environ.get('YARNGPT_DIR', Path.home() / '.cache' / 'yarngpt'))
VENV_PY = Path(os.environ.get('YARNGPT_PYTHON', CACHE / 'venv' / 'bin' / 'python'))
MODEL = os.environ.get('YARNGPT_MODEL', 'saheedniyi/YarnGPT2')
WAVTOK_CKPT = CACHE / 'wavtokenizer_large_speech_320_24k.ckpt'
WAVTOK_CFG = CACHE / 'wavtokenizer_mediumdata_frame75_3s_nq1_code4096_dim512_kmeans200_attn.yaml'
THREADS = int(os.environ.get('YARNGPT_THREADS', '2'))
SR = 24000
CODES_PER_S = 75

FEMALE = ['zainab', 'idera', 'regina', 'chinenye', 'joke', 'remi']
MALE = ['jude', 'tayo', 'umar', 'osagie', 'onye', 'emma']
VOICES = FEMALE + MALE

TEMPERATURE = 0.1        # the model card's
REPETITION_PENALTY = 1.1  # the model card's

# Spelling for speech. YarnGPT reads words, not abbreviations: "PM" becomes the two letters.
SAY = [(r'\bPM\b', 'P M'), (r'\bAM\b', 'A M')]

# The sample reel: the same three lines in every voice. Two are the hero reel's; the third (explainer 03's) has the
# Lagos place names.
SAMPLE_LINES = [
    ('hook', "Game tonight? There's one near you."),
    ('book', "Book your slot. Seven PM, three thousand naira."),
    ('teams', "Pull in four teams from Ikeja, Surulere, Yaba and Lekki."),
]
SAMPLES_OUT = ROOT / 'out' / 'arena-final' / 'voices_ng'

_ENGINE = None


def spell(text):
    for a, b in SAY:
        text = re.sub(a, b, text)
    return text


# ---------------------------------------------------------------- the model

def _engine():
    """YarnGPT2 (in bfloat16, as the model card loads it) and WavTokenizer (float32), loaded once."""
    global _ENGINE
    if _ENGINE is None:
        import torch
        torch.set_num_threads(THREADS)
        DTYPE = getattr(torch, os.environ.get('YARNGPT_DTYPE', 'bfloat16'))
        sys.path.insert(0, str(CACHE))  # ~/.cache/yarngpt/yarngpt is the cloned repo
        from transformers import AutoModelForCausalLM
        from yarngpt.audiotokenizer import AudioTokenizerV2
        for f in (WAVTOK_CKPT, WAVTOK_CFG, CACHE / 'yarngpt' / 'audiotokenizer.py'):
            if not f.exists():
                sys.exit(f'{f} is missing: see the setup at the top of audio/vo/make_vo_ng.py')
        at = AudioTokenizerV2(MODEL, str(WAVTOK_CKPT), str(WAVTOK_CFG))
        model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=DTYPE).eval()
        _ENGINE = (at, model)
    return _ENGINE


def _in_process():
    try:
        import transformers  # noqa: F401
        import outetts  # noqa: F401
        return transformers.__version__.startswith('4.')
    except Exception:
        return False


def generate(text, voice, take=0):
    """One raw take, as the model wrote it: {'words': [[word, [codes]], ...], 'capped': bool, 'seconds_to_make': s}.
    The codes are WavTokenizer's, 75 a second, grouped by the word they say."""
    import time
    import torch
    at, model = _engine()
    if voice not in at.speakers_eng:
        raise ValueError(f'{voice!r} is not a YarnGPT English voice: {VOICES}')
    prompt = at.create_prompt(spell(text), lang='english', speaker_name=voice)
    ids = at.tokenize_prompt(prompt)
    n_words = len(at.process_text(spell(text)))
    # Room for 1 s a word plus 3 s, at 75 codes a second plus each word's own tokens: a take that runs out is a runaway.
    budget = int(CODES_PER_S * (n_words * 1.0 + 3) + 12 * n_words)
    kw = dict(do_sample=False) if take == 0 else dict(do_sample=True, temperature=TEMPERATURE)
    torch.manual_seed(1000 + take)
    t0 = time.time()
    with torch.inference_mode():
        out = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=budget,
                             repetition_penalty=REPETITION_PENALTY, pad_token_id=at.tokenizer.eos_token_id, **kw)
    new = out[0][ids.shape[1]:]
    gen = at.tokenizer.decode(new)
    words = [[w, [int(c) for c in re.findall(r'<\|(\d+)\|>', cs)]]
             for w, cs in re.findall(r"([a-z']+)<\|t_[\d.]+\|><\|code_start\|>(.*?)<\|code_end\|>", gen, re.S)]
    return {'text': text, 'voice': voice, 'take': take, 'words': words, 'capped': len(new) >= budget,
            'seconds_to_make': round(time.time() - t0, 1)}


def decode(raw, first=0, last=None):
    """The audio of words first..last of a raw take (float32 mono, 24 kHz), cleaned up."""
    at, _ = _engine()
    codes = [c for _, cs in raw['words'][first:last] for c in cs]
    if not codes:
        return np.zeros(SR // 10, np.float32)
    x = at.get_audio(codes).squeeze().numpy().astype(np.float32)
    return tidy(squeeze_pauses(x))


# ---------------------------------------------------------------- clean-up

def squeeze_pauses(x, sr=SR, longest=0.5, keep=0.3):
    """Shorten every pause inside the take longer than `longest` seconds to `keep` seconds (a 20 ms cross-fade)."""
    h = int(0.01 * sr)
    n = len(x) // h
    if n < 3:
        return x
    e = np.sqrt((x[: n * h].reshape(n, h) ** 2).mean(axis=1))
    quiet = 20 * np.log10(e + 1e-9) < 20 * np.log10(e.max() + 1e-9) - 40
    on = np.where(~quiet)[0]
    if not len(on):
        return x
    first, last = on[0], on[-1]
    cuts, i = [], first
    while i <= last:
        if quiet[i]:
            j = i
            while j <= last and quiet[j]:
                j += 1
            if (j - i) * h > longest * sr:
                cuts.append((i * h, j * h))
            i = j
        else:
            i += 1
    if not cuts:
        return x
    f = int(0.02 * sr)
    k = int(keep * sr)
    parts, prev = [], 0
    for a, b in cuts:
        mid = a + k // 2
        parts.append(x[prev:mid])
        prev = b - (k - k // 2)
    parts.append(x[prev:])
    y = parts[0]
    for p in parts[1:]:
        fade = min(f, len(y), len(p))
        w = np.linspace(0, 1, fade)
        y = np.concatenate([y[: len(y) - fade], y[len(y) - fade:] * (1 - w) + p[:fade] * w, p[fade:]])
    return y.astype(np.float32)


def tidy(x, sr=SR):
    """Trim to the voice, with 30 ms of air either side and 8 ms fades (as make_vo.py does)."""
    env = np.abs(x)
    on = np.where(env > env.max() * 0.02)[0]
    if not len(on):
        return x
    a, b = max(0, on[0] - int(0.03 * sr)), min(len(x), on[-1] + int(0.03 * sr))
    x = x[a:b].copy()
    n = min(int(0.008 * sr), len(x) // 2)
    x[:n] *= np.linspace(0, 1, n)
    x[-n:] *= np.linspace(1, 0, n)
    return x


# ---------------------------------------------------------------- the word check (Whisper base)

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'twenty thirty forty fifty sixty seventy eighty ninety'.split()


def spoken(n):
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
    """Words to compare, as revoice.py has them: lower case, digits spelt out ("7 PM" -> seven pm), "p.m." -> pm."""
    s = s.lower().replace('’', "'").replace('₦', ' naira ').replace('p.m.', 'pm').replace('a.m.', 'am')
    s = re.sub(r'(\d),(\d{3})', r'\1\2', s)
    s = re.sub(r'\d+', lambda m: ' ' + spoken(int(m.group())) + ' ', s)
    s = re.sub(r'\b([a-z]) ([a-z])\b', r'\1\2', s)  # "p m" heard as letters is "pm"
    s = re.sub(r"[^a-z' ]+", ' ', s)
    return [w.strip("'") for w in s.split() if w.strip("'")]


_ASR = None


def transcribe(x, sr=SR):
    """Whisper base (OpenAI's openai/whisper-base weights, through transformers), English, greedy."""
    global _ASR
    import torch
    from scipy import signal
    if _ASR is None:
        torch.set_num_threads(THREADS)
        from transformers import pipeline
        _ASR = pipeline('automatic-speech-recognition', model='openai/whisper-base', device='cpu')
    g = np.gcd(sr, 16000)
    y = signal.resample_poly(np.asarray(x, np.float64), 16000 // g, sr // g).astype(np.float32)
    return _ASR({'raw': y, 'sampling_rate': 16000}, generate_kwargs={'language': 'en', 'task': 'transcribe'})['text'].strip()


def word_check(said, heard):
    """The script's words Whisper did not hear, in order (a word said twice must be heard twice)."""
    got = words(heard)
    missing = []
    for w in words(said):
        if w in got:
            got.remove(w)
        else:
            missing.append(w)
    return missing


# ---------------------------------------------------------------- the API

def take(text, voice, n=0):
    """Take `n` of a line, cleaned up: (samples, info)."""
    raw = generate(text, voice, n)
    x = decode(raw)
    return x, {'take': n, 'model_words': [w for w, _ in raw['words']], 'capped': raw['capped'], 'seconds': round(len(x) / SR, 3)}


def best_take(text, voice, tries=3, log=print):
    """Takes 0, 1, ... until Whisper hears every word (at most `tries`); the take with the most words heard wins."""
    best = None
    for n in range(tries):
        x, info = take(text, voice, n)
        heard = transcribe(x)
        missing = word_check(text, heard)
        info.update(heard=heard, missing=missing)
        bad = info['capped'] or len(x) < 0.2 * SR
        log(f'    {voice:9s} take {n}  {len(x) / SR:5.2f} s  heard: {heard!r}' + (f'  missing: {missing}' if missing else '') + ('  RUNAWAY' if info['capped'] else ''))
        score = (not bad, -len(missing))
        if best is None or score > best[0]:
            best = (score, x, info)
        if not missing and not bad:
            break
    info = best[2]
    info['takes_tried'] = n + 1
    return best[1], info


def synthesize(text, voice='idera', check=True, tries=3):
    """A take of `text` in YarnGPT2 voice `voice`, as (float32 mono samples, 24000). With `check`, Whisper base listens
    and a take that misses a word is regenerated (up to `tries` takes; the one with the most words heard is kept).
    Runs in this Python if it can load YarnGPT, else in ~/.cache/yarngpt/venv."""
    if _in_process():
        x, _ = best_take(text, voice, tries if check else 1, log=lambda s: print(s, file=sys.stderr))
        return x, SR
    if not VENV_PY.exists():
        sys.exit(f'No YarnGPT venv at {VENV_PY}: see the setup at the top of audio/vo/make_vo_ng.py')
    import soundfile as sf
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / 'take.wav'
        cmd = [str(VENV_PY), '-I', str(Path(__file__).resolve()), '--say', text, '--voice', voice, '--out', str(out), '--tries', str(tries if check else 1)]
        subprocess.run(cmd, check=True)
        x, sr = sf.read(str(out), dtype='float32')
    return x, sr


# ---------------------------------------------------------------- the sample reel

GAP_S = 0.45       # between the lines of a voice's sample
LEAD_S = 0.9       # silence before each voice in the reel
TAIL_S = 0.6       # after it
SAMPLE_LUFS = -18.0  # every sample at the same loudness, so they compare by ear
SECOND_OPINION = 'openai/whisper-large-v3-turbo'


def _raw(voice, lid, text, n):
    """A take from the cache in voices_ng/raw/, or made now and cached (so a re-run re-decodes, not regenerates)."""
    f = SAMPLES_OUT / 'raw' / f'{voice}_{lid}_t{n}.json'
    if f.exists():
        r = json.loads(f.read_text())
        if r['text'] == text:
            return r
    r = generate(text, voice, n)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(r) + '\n')
    return r


def _loud(x):
    import pyloudnorm
    return pyloudnorm.Meter(SR).integrated_loudness(np.asarray(x, np.float64))


def _true_peak_db(x):
    from scipy import signal
    return float(20 * np.log10(np.abs(signal.resample_poly(np.asarray(x, np.float64), 4, 1)).max() + 1e-12))


def _level(x, lufs=SAMPLE_LUFS, ceiling=-1.5):
    y = x * 10 ** ((lufs - _loud(x)) / 20)
    tp = _true_peak_db(y)
    return (y * 10 ** ((ceiling - tp) / 20) if tp > ceiling else y).astype(np.float32)


def measure(x, n_words):
    """The intelligibility proxies used for the Kokoro pick, plus clipping, on a voice's unlevelled sample."""
    import librosa
    from scipy import signal
    x = np.asarray(x, np.float64)
    h = int(0.01 * SR)
    n = len(x) // h
    e = 20 * np.log10(np.sqrt((x[: n * h].reshape(n, h) ** 2).mean(axis=1)) + 1e-9)
    speech_s = float((e > e.max() - 35).sum() * 0.01)  # the time the voice is sounding, pauses left out
    f0, voiced, _ = librosa.pyin(x.astype(np.float32), fmin=60, fmax=500, sr=SR, frame_length=1024, hop_length=240)
    f = f0[voiced & ~np.isnan(f0)]
    st = 12 * np.log2(f / np.median(f))
    fr, P = signal.welch(x, SR, nperseg=2048)
    band = lambda lo, hi: P[(fr >= lo) & (fr < hi)].sum()
    return {
        'seconds': round(len(x) / SR, 2),
        'words_per_s': round(n_words / speech_s, 2),
        'pitch_median_hz': int(np.median(f)),
        'pitch_span_st': round(float(np.percentile(st, 90) - np.percentile(st, 10)), 1),
        'speech_band_db': round(float(10 * np.log10(band(300, 4000) / band(50, 12000))), 2),   # share of the energy in 300 Hz-4 kHz
        'presence_db': round(float(10 * np.log10(band(2000, 5000) / band(100, 500))), 1),    # consonants against body
        'peak_dbfs': round(float(20 * np.log10(np.abs(x).max() + 1e-12)), 1),
        'clipped': int((np.abs(x) >= 0.999).sum()),
        'clicks': int((np.abs(np.diff(x)) > 0.3).sum()),
    }


def _second_opinion():
    """A stronger recogniser (Whisper large-v3-turbo), only to tell a garbled take from one Whisper base mishears."""
    import torch
    from transformers import pipeline
    torch.set_num_threads(THREADS)
    try:
        asr = pipeline('automatic-speech-recognition', model=SECOND_OPINION, device='cpu')
    except Exception as e:
        print(f'  (no second opinion: {type(e).__name__})')
        return None
    from scipy import signal

    def run(x):
        g = np.gcd(SR, 16000)
        y = signal.resample_poly(np.asarray(x, np.float64), 16000 // g, SR // g).astype(np.float32)
        return asr({'raw': y, 'sampling_rate': 16000}, generate_kwargs={'language': 'en', 'task': 'transcribe'})['text'].strip()
    return run


def samples(voices, tries=1):
    """Every voice on SAMPLE_LINES: takes (cached), the Whisper base word check per line, the best take per line, the
    voice's sample WAV, the measurements and voices_ng/report.json. Then reel() makes the MP4."""
    import soundfile as sf
    out = SAMPLES_OUT
    (out / 'lines').mkdir(parents=True, exist_ok=True)
    rep_f = out / 'report.json'
    report = json.loads(rep_f.read_text()) if rep_f.exists() else {}
    for v in voices:
        print(f'{v}:', flush=True)
        lines = []
        for lid, text in SAMPLE_LINES:
            best = None
            for n in range(tries):
                raw = _raw(v, lid, text, n)
                x = decode(raw)
                heard = transcribe(x)
                missing = word_check(text, heard)
                print(f'  {lid:6s} take {n}  {len(x) / SR:4.2f} s  ({raw["seconds_to_make"]:.0f} s to make)  heard: {heard!r}' + (f'  MISSING {missing}' if missing else ''), flush=True)
                score = (not raw['capped'], -len(missing))
                if best is None or score > best[0]:
                    best = (score, x, {'id': lid, 'text': text, 'take': n, 'heard': heard, 'missing': missing, 'capped': raw['capped'],
                                       'seconds': round(len(x) / SR, 2), 'model_words': [w for w, _ in raw['words']]})
                if not missing and not raw['capped']:
                    break
            lines.append(best)
        gap = np.zeros(int(GAP_S * SR), np.float32)
        said = ' '.join(t for _, t in SAMPLE_LINES)
        x = np.concatenate([p for b in lines for p in (b[1], gap)][:-1])
        heard = transcribe(x)
        mode = 'line by line'
        # The same lines as one take, cut at the model's own word boundaries: on short lines YarnGPT2 rushes (5-7
        # words a second); with the longer text it paces as it does on the model card's examples. Keep the better.
        raw = _raw(v, 'all', said, 0)
        at, _ = _engine()
        counts = [len(at.process_text(spell(t))) for _, t in SAMPLE_LINES]
        if [w for w, _ in raw['words']] == at.process_text(spell(said)):
            parts, i = [], 0
            for (lid, text), n in zip(SAMPLE_LINES, counts):
                parts.append((lid, text, decode(raw, i, i + n)))
                i += n
            xj = np.concatenate([p for _, _, y in parts for p in (y, gap)][:-1])
            hj = transcribe(xj)
            print(f'  one take, split: {len(xj) / SR:4.2f} s  heard: {hj!r}', flush=True)
            if len(word_check(said, hj)) < len(word_check(said, heard)):
                mode, x, heard = 'one take, split at word boundaries', xj, hj
                lines = []
                for lid, text, y in parts:
                    h = transcribe(y)
                    lines.append((None, y, {'id': lid, 'text': text, 'take': 0, 'heard': h, 'missing': word_check(text, h), 'capped': raw['capped'],
                                            'seconds': round(len(y) / SR, 2), 'from': 'one take'}))
        else:
            print(f"  one take: the model's words {[w for w, _ in raw['words']]} do not match the script; not used", flush=True)
        n_words = sum(len(words(t)) for _, t in SAMPLE_LINES)
        m = measure(x, n_words)
        sf.write(out / f'{v}.wav', _level(x), SR, subtype='PCM_24')
        for b in lines:
            sf.write(out / 'lines' / f"{v}_{b[2]['id']}.wav", _level(b[1]), SR, subtype='PCM_24')
        report[v] = {'voice': v, 'sex': 'female' if v in FEMALE else 'male', 'made': mode, 'lines': [b[2] for b in lines],
                     'sample_heard': heard, 'sample_missing': word_check(said, heard), 'words': n_words, **m}
        rep_f.write_text(json.dumps(report, indent=1, ensure_ascii=False) + '\n')
        print(f"  sample heard: {heard!r}  missing {report[v]['sample_missing']}", flush=True)
    return report


def judge():
    """Adds the second opinion, scores every voice and picks the best female and male voice (report.json, picks)."""
    import soundfile as sf
    rep_f = SAMPLES_OUT / 'report.json'
    report = json.loads(rep_f.read_text())
    run = _second_opinion()
    said = ' '.join(t for _, t in SAMPLE_LINES)
    for v, r in report.items():
        if v.startswith('_'):
            continue
        if run:
            x, _ = sf.read(SAMPLES_OUT / f'{v}.wav', dtype='float32')
            r['second_opinion_heard'] = run(x)
            r['second_opinion_missing'] = word_check(said, r['second_opinion_heard'])
        # Words heard per line (each take checked on its own) and over the whole sample.
        r['base_line_errors'] = sum(len(l['missing']) for l in r['lines'])
        r['base_sample_errors'] = len(r['sample_missing'])
        r['base_accuracy'] = round(1 - min(r['base_line_errors'], r['base_sample_errors']) / r['words'], 3)
        if run:
            r['second_opinion_accuracy'] = round(1 - len(r['second_opinion_missing']) / r['words'], 3)
        print(f"{v:9s} base {r['base_accuracy']:.2f} (line misses {r['base_line_errors']}, sample misses {r['base_sample_errors']})"
              + (f"  large-v3-turbo {r['second_opinion_accuracy']:.2f} {r['second_opinion_missing']}" if run else ''), flush=True)
    voices = [r for v, r in report.items() if not v.startswith('_')]
    z = lambda key, sign=1: {r['voice']: sign * (r[key] - np.mean([q[key] for q in voices])) / (np.std([q[key] for q in voices]) + 1e-9) for r in voices}
    pace = {r['voice']: -abs(r['words_per_s'] - 3.0) for r in voices}  # Kokoro's pick read at ~3.8 words/s with pauses; 3 is clear
    zp = {k: (v - np.mean(list(pace.values()))) / (np.std(list(pace.values())) + 1e-9) for k, v in pace.items()}
    zs, zb = z('pitch_span_st'), z('speech_band_db')
    for r in voices:
        v = r['voice']
        words_ok = r['base_accuracy'] + r.get('second_opinion_accuracy', 0)
        r['delivery'] = round(float((zs[v] + zp[v] + zb[v]) / 3), 2)
        r['score'] = round(float(10 * words_ok + r['delivery'] - 5 * (r['clipped'] > 0)), 2)
    picks = {}
    for sex in ('female', 'male'):
        best = sorted([r for r in voices if r['sex'] == sex], key=lambda r: -r['score'])
        picks[sex] = [r['voice'] for r in best]
    report['_picks'] = picks
    rep_f.write_text(json.dumps(report, indent=1, ensure_ascii=False) + '\n')
    keys = ['voice', 'sex', 'base_accuracy', 'second_opinion_accuracy', 'words_per_s', 'pitch_span_st', 'pitch_median_hz', 'speech_band_db', 'presence_db', 'peak_dbfs', 'clipped', 'clicks', 'delivery', 'score']
    print(' | '.join(keys))
    for r in sorted(voices, key=lambda r: -r['score']):
        print(' | '.join(str(r.get(k, '')) for k in keys))
    print('picks:', picks)
    return report


def reel(voices=VOICES):
    """voices_ng/ARENA_nigerian_voice_samples.mp4: each voice's sample after a short silence, its name on a Black card
    in Chalk, Inter Tight."""
    import soundfile as sf
    from PIL import Image, ImageDraw, ImageFont
    out = SAMPLES_OUT
    cards = out / 'cards'
    cards.mkdir(exist_ok=True)
    font = ROOT / 'public' / 'fonts' / 'InterTight.ttf'
    BLACK, CHALK = (0x0A, 0x0B, 0x0A), (0xF3, 0xF1, 0xEA)
    W = H = 1080

    def face(size, weight):
        f = ImageFont.truetype(str(font), size)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
        return f

    big, small = face(150, 700), face(38, 450)
    audio, concat = [], []
    for i, v in enumerate(voices):
        x, sr = sf.read(out / f'{v}.wav', dtype='float32')
        seg = np.concatenate([np.zeros(int(LEAD_S * SR), np.float32), x, np.zeros(int(TAIL_S * SR), np.float32)])
        audio.append(seg)
        im = Image.new('RGB', (W, H), BLACK)
        d = ImageDraw.Draw(im)
        d.text((W / 2, H / 2 - 20), v.capitalize(), font=big, fill=CHALK, anchor='mm')
        sub = f"{'Female' if v in FEMALE else 'Male'} voice  ·  {i + 1} of {len(voices)}"
        d.text((W / 2, H / 2 + 110), sub, font=small, fill=CHALK, anchor='mm')
        d.text((W / 2, H - 90), 'YarnGPT2  ·  Nigerian-accented English', font=small, fill=CHALK, anchor='mm')
        p = cards / f'{i + 1:02d}_{v}.png'
        im.save(p)
        concat += [f"file '{p}'", f'duration {len(seg) / SR:.4f}']
    concat.append(f"file '{p}'")
    wav = out / 'reel_audio.wav'
    sf.write(wav, np.concatenate(audio), SR, subtype='PCM_24')
    lst = out / 'cards' / 'concat.txt'
    lst.write_text('\n'.join(concat) + '\n')
    mp4 = out / 'ARENA_nigerian_voice_samples.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-i', str(wav),
                    '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-tune', 'stillimage',
                    '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-shortest', '-movflags', '+faststart', str(mp4)], check=True)
    wav.unlink()
    print(f'wrote {mp4.relative_to(ROOT)} ({sum(len(a) for a in audio) / SR:.1f} s)')
    return mp4


# ---------------------------------------------------------------- CLI

def _say(a):
    import soundfile as sf
    x, info = best_take(a.say, a.voice, a.tries, log=lambda s: print(s, file=sys.stderr))
    sf.write(a.out, x, SR, subtype='PCM_24')
    print(json.dumps({k: v for k, v in info.items() if k != 'model_words'}, ensure_ascii=False))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--say', help='the text of one take')
    ap.add_argument('--voice', default='idera')
    ap.add_argument('--out', default='take.wav')
    ap.add_argument('--tries', type=int, default=3, help='takes to try until Whisper hears every word (1: take 0 only)')
    ap.add_argument('--samples', action='store_true', help='every voice on the sample lines: takes, word checks, WAVs')
    ap.add_argument('--judge', action='store_true', help='second opinion, scores and picks (after --samples)')
    ap.add_argument('--reel', action='store_true', help='the sample reel MP4 (after --samples)')
    ap.add_argument('--voices', help='comma-separated voices (default: all 12)')
    a = ap.parse_args()
    vs = a.voices.split(',') if a.voices else VOICES
    if a.say:
        _say(a)
    if a.samples:
        samples(vs, a.tries)
    if a.judge:
        judge()
    if a.reel:
        reel(vs)
    if not (a.say or a.samples or a.judge or a.reel):
        ap.print_help()
