#!/usr/bin/env python3
"""demo_video.py — chhoti kahani ka demo video: apna TTS (seetal_tts) + cartoon frames.

    python3 scripts/demo_video.py
    -> /scratch/output/demo-kahani.mp4
"""
from __future__ import annotations
import os, sys, math, wave, struct
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

LINES = [
    ("सुबह हुई, सूरज उगा।", "shubh"),
    ("चिड़िया बोली — जागो, जागो।", "khushi"),
    ("बच्चा उठा और स्कूल चला।", "shubh"),
    ("शाम को वह खुशी से सो गया।", "shant"),
]


def synth_line(text: str, path: str) -> float:
    """seetal_tts (trained) -> mel -> griffin_lim -> wav. return seconds."""
    import torch
    from seetal_tts.model import SeetalTTS
    from seetal_tts.phonemes import text_to_ids
    from seetal_tts.audio import griffin_lim, SR
    ck = os.path.join(ROOT, "checkpoints", "seetal_tts.pt")
    m = SeetalTTS()   # base config (seetal_tts.pt)
    try:
        sd = torch.load(ck, map_location="cpu")
        if isinstance(sd, dict) and "model" in sd: sd = sd["model"]
        m.load_state_dict(sd, strict=False)
    except Exception as e:
        print("ckpt load note:", str(e)[:80])
    m.eval()
    ids = torch.tensor([text_to_ids(text) or [3, 4, 5]])
    with torch.no_grad():
        mel, dur = m(ids)
    m0 = mel[0]
    m0 = m0.detach().cpu().numpy() if hasattr(m0, "detach") else m0
    w = griffin_lim(m0.T, iters=8)
    w = w / (abs(w).max() + 1e-9) * 0.7
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x)) * 32767)) for x in w))
    return len(w) / SR


def main() -> int:
    from PIL import Image, ImageDraw
    out_dir = "/scratch/work/demo_vid"; os.makedirs(out_dir, exist_ok=True)
    # 1) voice lines
    durs = []
    for i, (t, b) in enumerate(LINES):
        p = os.path.join(out_dir, f"line{i}.wav")
        try:
            d = synth_line(t, p)
        except Exception as e:
            print("synth fail:", str(e)[:100]); d = 0.0
        durs.append(max(d, 1.5))
        print(f"line {i}: {t} -> {d:.2f}s")
    # 2) frames
    W, H, FPS = 640, 360, 24
    frames = []
    total = sum(durs) + 0.5
    n = int(total * FPS)
    for k in range(n):
        t = k / FPS
        im = Image.new("RGB", (W, H), (135, 206, 235))
        dr = ImageDraw.Draw(im)
        # sun rising
        sy = 200 - 100 * min(1, t / max(1, total * 0.5))
        dr.ellipse((500, sy - 30, 560, sy + 30), fill=(255, 220, 80))
        # ground
        dr.rectangle((0, 280, W, H), fill=(90, 160, 70))
        # child walking (x moves with time)
        x = 60 + (W - 120) * (t / total)
        dr.ellipse((x, 210, x + 40, 250), fill=(250, 210, 170))      # head
        dr.rectangle((x + 8, 250, x + 32, 290), fill=(60, 90, 200))   # body
        dr.line((x + 8, 292, x + 2, 310), fill=(30, 30, 30), width=4)
        dr.line((x + 32, 292, x + 38, 310), fill=(30, 30, 30), width=4)
        # bird
        bx = 120 + 40 * math.sin(t * 2)
        dr.line((bx, 80, bx + 12, 70), fill=(20, 20, 20), width=3)
        dr.line((bx + 12, 70, bx + 24, 80), fill=(20, 20, 20), width=3)
        frames.append(im)
    # 3) video only (raw frames via ffmpeg image2pipe)
    import subprocess
    ff = None
    try:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        pass
    vid = os.path.join(out_dir, "video.mp4")
    if ff:
        p = subprocess.Popen([ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
                              "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for im in frames:
            p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait()
    # 4) audio concat
    audio = os.path.join(out_dir, "audio.wav")
    with wave.open(os.path.join(out_dir, "line0.wav"), "rb") as f:
        sr = f.getframerate()
    alls = []
    for i in range(len(LINES)):
        with wave.open(os.path.join(out_dir, f"line{i}.wav"), "rb") as f:
            alls.append(f.readframes(f.getnframes()))
            alls.append(b"\x00\x00" * int(sr * 0.5))
    with wave.open(audio, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr)
        f.writeframes(b"".join(alls))
    # 5) mux
    os.makedirs("/scratch/output", exist_ok=True)
    final = "/scratch/output/demo-kahani.mp4"
    if ff:
        subprocess.run([ff, "-y", "-i", vid, "-i", audio, "-c:v", "copy", "-c:a", "aac",
                        "-shortest", final], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("final:", final, os.path.getsize(final) if os.path.exists(final) else "missing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
