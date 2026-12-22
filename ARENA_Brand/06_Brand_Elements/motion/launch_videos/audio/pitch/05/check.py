"""Pitch 05 (ARENA for court owners): the checks on the rendered MP4, explainer 04's, by measurement only.

    python3 -I audio/pitch/05/check.py [out/arena-final/pitch/ARENA_owner_pitch.mp4] [strip.png]

- streams and length (ffprobe)
- loudness, true peak and LRA of the muxed AAC (ffmpeg ebur128); target -14 +/- 0.5 LUFS, at most -1 dBTP
- clipping: samples at full scale in the decoded audio
- whisper "base" on each voice line cut from the MP4's own audio (music and effects under it): every scripted word
  must be heard. Numbers are compared as words ("8" is "eight", "p.m." is "pm"), spelled letters as one word ("U S S D"
  is "ussd"). Uses openai-whisper if its model
  file is cached, else the same base weights through transformers (HF cache), offline either way.
- the frame strip: the twelve STILLS frames from timing.ts (one on each voice beat), in two rows of six:
  out/arena-final/pitch/ARENA_owner_pitch_strip.png, or the path given second
- the jump and energy checks (scripts/frame-jumps.mjs, scripts/energy.mjs)
Writes check.json beside this file and exits 1 on a failure.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MP4 = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'out' / 'arena-final' / 'pitch' / 'ARENA_owner_pitch.mp4'
STRIP = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT / 'out' / 'arena-final' / 'pitch' / 'ARENA_owner_pitch_strip.png'
TIMING = (ROOT / 'src' / 'pitch' / 'v5_owner_pitch' / 'timing.ts').as_uri()

NUM = {'0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '6': 'six', '7': 'seven', '8': 'eight', '9': 'nine'}


def words(s):
    s = s.lower().replace('’', "'")
    s = re.sub(r'p\.?\s?m\.?', ' pm ', s)
    s = re.sub(r'(\d)', lambda m: f' {NUM[m.group(1)]} ', s)
    s = re.sub(r"[^a-z' ]+", ' ', s)
    out, run = [], False
    for w in (w.strip("'") for w in s.split()):
        letter = len(w) == 1 and w != 'a'
        if w and letter and run:
            out[-1] += w  # a spelled run, as U S S D
        elif w:
            out.append(w)
        run = letter
    return out


def ffprobe():
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,bit_rate:format=duration',
                          '-of', 'json', str(MP4)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def ebur128():
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(MP4), '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    s = err[err.rfind('Summary:'):]
    return {'lufs': float(re.search(r'I:\s+(-?[\d.]+) LUFS', s).group(1)), 'truePeakDbtp': float(re.search(r'Peak:\s+(-?[\d.]+) dBFS', s).group(1)),
            'lra': float(re.search(r'LRA:\s+(-?[\d.]+) LU', s).group(1))}


def decode(sr=48000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(MP4), '-map', '0:a', '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def asr_model():
    cached = Path.home() / '.cache' / 'whisper' / 'base.pt'
    if cached.exists():
        import whisper
        m = whisper.load_model('base')
        return 'openai-whisper base', lambda x: m.transcribe(x, language='en', fp16=False, temperature=0)['text']
    os.environ.setdefault('HF_HUB_OFFLINE', '1')
    os.environ.setdefault('TRANSFORMERS_OFFLINE', '1')
    from transformers import pipeline
    p = pipeline('automatic-speech-recognition', model='openai/whisper-base', device='cpu')
    # return_timestamps lets it take the whole track (over 30 s) in one call too
    return 'whisper base (transformers, openai/whisper-base)', lambda x: p({'raw': x, 'sampling_rate': 16000}, return_timestamps=True, generate_kwargs={'language': 'en', 'task': 'transcribe'})['text']


def main():
    rep, fails = {'file': str(MP4.relative_to(ROOT)) if MP4.is_relative_to(ROOT) else str(MP4)}, []
    pr = ffprobe()
    v = next(s for s in pr['streams'] if s['codec_type'] == 'video')
    a = next(s for s in pr['streams'] if s['codec_type'] == 'audio')
    rep['streams'] = {'video': f"{v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']}", 'audio': f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']} ch {int(a.get('bit_rate', 0)) // 1000} kb/s",
                      'seconds': round(float(pr['format']['duration']), 3)}
    loud = ebur128()
    rep['loudness'] = loud
    if abs(loud['lufs'] + 14) > 0.5:
        fails.append(f"loudness {loud['lufs']} LUFS")
    if loud['truePeakDbtp'] > -1.0:
        fails.append(f"true peak {loud['truePeakDbtp']} dBTP")
    x = decode()
    rep['clipping'] = {'samplesAtFullScale': int((np.abs(x) >= 0.999).sum()), 'samplePeakDbfs': round(float(20 * np.log10(np.abs(x).max() + 1e-12)), 2)}
    if rep['clipping']['samplesAtFullScale']:
        fails.append('clipped samples')

    # whisper, line by line on the MP4's own audio, and on the whole track
    spec = json.loads((HERE / 'vo_lines.json').read_text())
    takes = json.loads((HERE / 'vo' / 'takes.json').read_text())['lines'] if (HERE / 'vo' / 'takes.json').exists() else []
    frames = {t['id']: t['frames'] for t in takes}
    from scipy import signal
    mono16 = signal.resample_poly(x.mean(axis=1), 1, 3).astype(np.float32)
    name, asr = asr_model()
    rows, total, heard = [], 0, 0
    for line in spec['lines']:
        s0 = max(0, int((line['start'] - 3) / 30 * 16000))
        s1 = int((line['start'] + frames.get(line['id'], line['max_frames']) + 6) / 30 * 16000)
        got = asr(mono16[s0:s1])
        want, gw = words(line['text']), set(words(got))
        missing = [w for w in want if w not in gw]
        total += len(want)
        heard += len(want) - len(missing)
        rows.append({'id': line['id'], 'said': line['text'], 'heard': got.strip(), 'missing': missing})
        print(f"{line['id']:>3} {'ok  ' if not missing else 'MISS'} heard: {got.strip()}" + (f'   missing: {missing}' if missing else ''), flush=True)
    rep['whisper'] = {'model': name, 'words': total, 'heard': heard, 'lines': rows, 'wholeTrack': asr(mono16).strip()}
    if heard < total:
        fails.append(f'whisper heard {heard}/{total} words')

    # the strip: the STILLS frames (one on each voice beat), two rows of six
    stills = json.loads(subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e', f"import({json.dumps(TIMING)}).then(m => console.log(JSON.stringify(m.STILLS)))"],
                                       cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    sel = '+'.join(f'eq(n\\,{f})' for f in stills)
    STRIP.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(MP4), '-vf', f"select='{sel}',scale=360:-1,tile=6x{(len(stills) + 5) // 6}:padding=6:color=0x333333", '-fps_mode', 'passthrough',
                    '-frames:v', '1', str(STRIP)], check=True)
    rep['stripFrames'] = stills
    rep['strip'] = str(STRIP)

    # jumps and energy
    spec_t = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e',
                             f"import({json.dumps(TIMING)}).then(m => console.log(JSON.stringify({{s: m.SCENES, steps: m.STEPS ?? []}})))"],
                            cwd=ROOT, capture_output=True, text=True, check=True)
    tm = json.loads(spec_t.stdout)
    cuts = sorted({v[0] for v in tm['s'].values() if v[0] > 0})
    j = subprocess.run(['node', 'scripts/frame-jumps.mjs', str(MP4), '--scripted', ','.join(map(str, tm['steps'] or [0]))], cwd=ROOT, capture_output=True, text=True)
    e = subprocess.run(['node', 'scripts/energy.mjs', str(MP4), '--cuts', ','.join(map(str, cuts)), '--fps', '30', '--hold-end', '30'], cwd=ROOT, capture_output=True, text=True)
    rep['jumps'] = j.stdout.strip()
    rep['energy'] = e.stdout.strip()
    print(rep['jumps'])
    print(rep['energy'])
    (HERE / 'check.json').write_text(json.dumps(rep, indent=1, ensure_ascii=False) + '\n')
    print(json.dumps({k: rep[k] for k in ['streams', 'loudness', 'clipping']}))
    print(f"whisper ({name}): {heard}/{total} words heard; strip {rep['strip']}")
    for f in fails:
        print('FAIL', f)
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
