"""Web copies of every ARENA film for the video gallery in the web version of the brand book.

Reads 06_Brand_Elements/motion/launch_videos/out/arena-final (read only) and writes small H.264 copies with poster frames
to 05_Logo_Book/final/video. A copy is only re-encoded when its source is newer, so a rebuild is quick.
The four explainers are picked up from out/arena-final/explainers/ARENA_explainer_0N_<slug>.mp4 as they are rendered;
until one exists its tile plays the launch film, with a still from the launch film as its poster, and is marked as a placeholder.
"""
import os
import subprocess

import final_kit as K
import final_lib as F

OUTV = os.path.join(K.OUT, "video")


def _run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def duration(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def clock(sec):
    s = int(round(sec))
    return f"{s // 60}:{s % 60:02d}"


def encode(src, name, width):
    os.makedirs(OUTV, exist_ok=True)
    out = os.path.join(OUTV, name + ".mp4")
    if not (os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src)):
        _run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vf", f"scale={width}:-2", "-c:v", "libx264", "-preset", "slow", "-crf", "26",
              "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out])
    return "video/" + name + ".mp4", os.path.getsize(out)


def poster_frame(src, name, at_sec, width):
    os.makedirs(OUTV, exist_ok=True)
    out = os.path.join(OUTV, name + ".jpg")
    if not (os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(src)):
        _run(["ffmpeg", "-y", "-v", "error", "-ss", f"{at_sec:.2f}", "-i", src, "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3", out])
    return "video/" + name + ".jpg"


def poster_still(png, name, width=720):
    from PIL import Image
    os.makedirs(OUTV, exist_ok=True)
    out = os.path.join(OUTV, name + ".jpg")
    im = Image.open(png).convert("RGB")
    im.thumbnail((width, width * 2))
    im.save(out, "JPEG", quality=84, optimize=True, progressive=True)
    return "video/" + name + ".jpg"


def collect(explainers):
    """explainers: [(n, title, line, look, placeholder still)]. Returns (featured, tiles), each a dict per film."""
    hero = os.path.join(F.VIDEOS, "ARENA_explainer_livepin.mp4")
    cut = os.path.join(F.VIDEOS, "ARENA_explainer_livepin_15s.mp4")
    xfilm = os.path.join(F.VIDEOS, "ARENA_launch_livepin_x.mp4")
    hero_web, hero_size = encode(hero, "arena_launch_film", 720)
    featured = {"title": "Launch film", "length": clock(duration(hero)), "src": hero_web, "size": hero_size,
                "poster": poster_still(os.path.join(F.STILLS, "0072.png"), "arena_launch_film"),
                "line": "The app in four steps, from a question to the end card. With voice-over and original music.",
                "wide": False, "placeholder": False}
    tiles = []
    import final_pages2 as Q
    for n, title, line, look, still in explainers:
        f = Q.explainer_file(n)
        if f:
            web, size = encode(f, f"arena_explainer_{n:02d}", 720)
            tiles.append({"title": title, "length": clock(duration(f)), "src": web, "size": size, "line": line, "num": n,
                          "poster": poster_frame(f, f"arena_explainer_{n:02d}", 1.8, 720), "wide": False, "placeholder": False})
        else:
            tiles.append({"title": title, "length": "In production", "src": hero_web, "size": 0, "line": line, "num": n,
                          "poster": poster_still(os.path.join(F.STILLS, still), f"arena_explainer_{n:02d}_placeholder"),
                          "wide": False, "placeholder": True})
    web, size = encode(cut, "arena_launch_15s", 720)
    tiles.append({"title": "Launch film, 15 second cut", "length": clock(duration(cut)), "src": web, "size": size,
                  "poster": poster_frame(cut, "arena_launch_15s", 2.5, 720), "line": "The short version, for stories and ads",
                  "wide": False, "placeholder": False})
    web, size = encode(xfilm, "arena_launch_x", 1080)
    tiles.append({"title": "Launch film for X", "length": clock(duration(xfilm)), "src": web, "size": size,
                  "poster": poster_frame(xfilm, "arena_launch_x", 6.0, 1080), "line": "Twelve seconds, shaped for the timeline",
                  "wide": True, "placeholder": False})
    return featured, tiles
