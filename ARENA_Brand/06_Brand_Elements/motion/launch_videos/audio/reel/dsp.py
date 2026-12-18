"""Shared DSP for the ARENA reels' sound: the clock from timing.ts, filters, loudness (BS.1770 via pyloudnorm), true
peak, the voice compressor and the master limiter."""

import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[2]  # launch_videos/
SR = 48000


CUTS = {'hero': 'timing.ts', '15': 'timing15.ts'}


def cut_arg(argv):
    """`--cut hero` (the 26 s reel, default) or `--cut 15` (the 15 s cut-down)."""
    c = argv[argv.index('--cut') + 1] if '--cut' in argv else 'hero'
    if c not in CUTS:
        raise SystemExit(f'--cut is one of {list(CUTS)}')
    return c


def paths(cut):
    """Where a cut's sound goes: the files Remotion plays, its manifest, the report and the check stems."""
    tag = '' if cut == 'hero' else f'-{cut}'
    return {'pub': ROOT / 'public' / 'arena' / 'sound' / cut, 'url': f'arena/sound/{cut}', 'manifest': ROOT / 'src' / 'product' / f'sound{tag}.json',
            'report': ROOT / 'audio' / 'reel' / f'report{tag}.json', 'out': ROOT / 'audio' / 'reel' / 'out' / cut}


def timing(cut='hero'):
    """src/product/timing.ts (or timing15.ts), read by Node so the picture and the sound share one clock."""
    url = (ROOT / 'src' / 'product' / CUTS[cut]).as_uri()
    js = f"import({json.dumps(url)}).then(m => console.log(JSON.stringify(m)))"
    out = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))


def lin(d):
    return 10 ** (d / 20)


def sos(kind, f, order=2):
    return signal.butter(order, f, btype=kind, fs=SR, output='sos')


def filt(x, kind, f, order=2):
    return signal.sosfilt(sos(kind, f, order), x, axis=-1)


def peaking(x, f0, gain_db, q=1.0):
    """An RBJ peaking EQ."""
    a = 10 ** (gain_db / 40)
    w = 2 * np.pi * f0 / SR
    al = np.sin(w) / (2 * q)
    b = [1 + al * a, -2 * np.cos(w), 1 - al * a]
    den = [1 + al / a, -2 * np.cos(w), 1 - al / a]
    return signal.lfilter(np.array(b) / den[0], np.array(den) / den[0], x, axis=-1)


def stereo(x):
    return np.vstack([x, x]) if x.ndim == 1 else x


def loudness(x):
    import pyloudnorm
    return pyloudnorm.Meter(SR).integrated_loudness(stereo(x).T)


def true_peak_env(x):
    """Per-sample true peak (4x oversampled, BS.1770-4 style) across channels."""
    x = stereo(x)
    up = signal.resample_poly(x, 4, 1, axis=-1)
    m = np.abs(up).max(axis=0)
    n = x.shape[-1]
    return m[: n * 4].reshape(n, 4).max(axis=1)


def true_peak_db(x):
    return float(db(true_peak_env(x).max()))


def follow(target, attack_s, release_s):
    """A gain that drops to `target` within `attack_s` and recovers over `release_s` (one-pole), sample by sample."""
    a = np.exp(-1 / (attack_s * SR))
    r = np.exp(-1 / (release_s * SR))
    out = np.empty_like(target)
    g = 1.0
    for i, t in enumerate(target):
        g = a * g + (1 - a) * t if t < g else r * g + (1 - r) * t
        out[i] = g
    return out


def limiter_gain(x, ceiling_db, lookahead_s=0.003, release_s=0.08):
    """True-peak limiter: the gain needed at each sample, held over the lookahead so it is reached before the peak,
    smoothed with a window as long as the hold, then released slowly. Returns the gain curve."""
    need = np.minimum(1.0, lin(ceiling_db) / np.maximum(true_peak_env(x), 1e-9))
    w = max(1, int(lookahead_s * SR))
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    held = minimum_filter1d(need, 2 * w + 1, origin=0)
    smooth = uniform_filter1d(held, w, origin=0)
    smooth = np.minimum(smooth, held)  # never above what the hold asks
    # Release: the gain may fall at once but rises no faster than the release.
    r = np.exp(-1 / (release_s * SR))
    out = np.empty_like(smooth)
    g = 1.0
    for i, t in enumerate(smooth):
        g = t if t < g else r * g + (1 - r) * t
        out[i] = g
    return out


def compress(x, threshold_db, ratio, attack_s=0.005, release_s=0.12, knee_db=6):
    """A feed-forward compressor on the peak envelope (for the voice), returning the processed signal."""
    env = np.abs(stereo(x)).max(axis=0)
    lvl = db(env)
    over = lvl - threshold_db
    gr = np.where(over <= -knee_db / 2, 0, np.where(over >= knee_db / 2, over * (1 - 1 / ratio), (1 - 1 / ratio) * (over + knee_db / 2) ** 2 / (2 * knee_db)))
    target = lin(-gr)
    g = follow(target, attack_s, release_s)
    return x * g


def write(path, x, subtype='PCM_24'):
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, stereo(x).T.astype(np.float32), SR, subtype=subtype)


def read(path):
    x, sr = sf.read(path, always_2d=True)
    if sr != SR:
        from math import gcd
        g = gcd(sr, SR)
        x = signal.resample_poly(x, SR // g, sr // g, axis=0)
    return x.T.astype(np.float64)
