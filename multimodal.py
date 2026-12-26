#!/usr/bin/env python3
"""multimodal.py — SEETAL Multimodal Engine (Phase F): audio / video / image.

  image_stats(path)        -> {"width","height","mode","mean_rgb"}   (PIL)
  audio_to_text(path)      -> {"text","language","segments"}         (faster-whisper)
  video_probe(path)        -> {"duration_s","width","height","fps"}  (imageio_ffmpeg)
  video_frames(path, n)    -> [png paths]                            (imageio_ffmpeg)

Deps optional hain — na ho to clear error (RuntimeError).

CLI:
  python3 multimodal.py info <file>
  python3 multimodal.py transcribe <audio|video>
"""
from __future__ import annotations

import os
import re
import subprocess


def _ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as e:
        raise RuntimeError("ffmpeg nahi mila (pip install imageio-ffmpeg)") from e


def image_stats(path: str) -> dict:
    try:
        from PIL import Image
    except Exception as e:
        raise RuntimeError("Pillow nahi mila") from e
    im = Image.open(path).convert("RGB")
    w, h = im.size
    small = im.resize((1, 1))
    r, g, b = small.getpixel((0, 0))
    return {"width": w, "height": h, "mode": im.mode, "mean_rgb": [r, g, b]}


def video_probe(path: str) -> dict:
    """ffmpeg -i stderr se duration/resolution/fps nikalo."""
    ff = _ffmpeg()
    r = subprocess.run([ff, "-i", path], capture_output=True, text=True)
    out = r.stderr
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    vid = re.search(r"Video: .*?(\d{2,5})x(\d{2,5})", out)
    fps = re.search(r"([\d.]+) fps", out)
    if not dur or not vid:
        raise RuntimeError("video info nahi mila: " + out[:200])
    h, m, s = int(dur.group(1)), int(dur.group(2)), float(dur.group(3))
    return {"duration_s": round(h * 3600 + m * 60 + s, 2),
            "width": int(vid.group(1)), "height": int(vid.group(2)),
            "fps": float(fps.group(1)) if fps else None}


def video_frames(path: str, n: int = 4, out_dir: str | None = None) -> list:
    ff = _ffmpeg()
    info = video_probe(path)
    out_dir = out_dir or os.path.dirname(os.path.abspath(path))
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for i in range(n):
        t = info["duration_s"] * (i + 0.5) / n
        p = os.path.join(out_dir, f"frame_{i}.png")
        subprocess.run([ff, "-y", "-loglevel", "error", "-ss", f"{t:.2f}",
                        "-i", path, "-frames:v", "1", p], check=True)
        paths.append(p)
    return paths


def audio_to_text(path: str, model: str = "base") -> dict:
    """faster-whisper se transcribe (audio ya video file)."""
    try:
        import wave
        import numpy as np
        from faster_whisper import WhisperModel
    except Exception as e:
        raise RuntimeError("faster-whisper / numpy nahi mila") from e
    wav = path
    if not path.lower().endswith(".wav"):
        ff = _ffmpeg()
        wav = os.path.splitext(path)[0] + ".16k.wav"
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", path, "-vn",
                        "-ac", "1", "-ar", "16000", wav], check=True)
    w = wave.open(wav, "rb")
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(a, beam_size=3)
    segs = list(segs)
    return {"text": " ".join(s.text.strip() for s in segs),
            "language": info.language,
            "segments": [{"start": round(s.start, 1), "text": s.text.strip()} for s in segs]}


def main(argv=None) -> int:
    import json
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 2:
        print(__doc__)
        return 0
    cmd, path = argv[0], argv[1]
    if cmd == "info":
        ext = os.path.splitext(path)[1].lower()
        if ext in (".png", ".jpg", ".jpeg", ".webp"):
            print(json.dumps(image_stats(path), indent=1))
        else:
            print(json.dumps(video_probe(path), indent=1))
        return 0
    if cmd == "transcribe":
        print(json.dumps(audio_to_text(path), ensure_ascii=False)[:2000])
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
