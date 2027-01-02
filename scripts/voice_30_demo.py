#!/usr/bin/env python3
"""30 voices + 30 bhav demo -> /scratch/output/30-awaaz-bhav.mp3"""
import os, sys, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "scripts"))
from voice_engine import load_voices, synth, write_wav, SR

LINES = [
    "राम ने कहा — चलो, आज काम बड़ा है।",
    "सीता मुस्कुराई और बोली, मैं तैयार हूँ।",
    "बच्चा रोया, माँ की गोद चाहिए।",
    "दादी ने कहानी सुनाई — बहुत साल पहले की।",
    "सिपाही ने आदेश दिया — आगे बढ़ो।",
    "डॉक्टर ने धीरे से कहा — घबराओ मत।",
    "शिक्षक ने कक्षा में पूछा — कौन जानता है?",
    "दुकानदार ने कहा — माल ताज़ा है।",
]

def main():
    vs = load_voices()
    ids = list(vs)[:30]
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="h")
    parts = []
    for i, vid in enumerate(ids):
        v = vs[vid]
        bhav = v.get("bhav", "neutral")
        text = LINES[i % len(LINES)]
        try:
            a = synth(text, vid, bhav=bhav, intensity=1.0, pipe=pipe, voices=vs)
        except Exception as e:
            print("fail", vid, str(e)[:80]); continue
        parts.append(a)
        parts.append(np.zeros(int(SR * 0.35), dtype=np.float32))
        print(f"{i+1:2d}. {vid:12s} {v.get('gender','?')} bhav={bhav:8s} {len(a)/SR:.2f}s", flush=True)
    full = np.concatenate(parts)
    wav = "/scratch/work/30-awaaz-bhav.wav"
    write_wav(full, wav)
    print("wav", round(len(full)/SR, 1), "s")
    import imageio_ffmpeg, subprocess
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    os.makedirs("/scratch/output", exist_ok=True)
    subprocess.run([ff, "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "128k",
                    "/scratch/output/30-awaaz-bhav.mp3"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("mp3", os.path.getsize("/scratch/output/30-awaaz-bhav.mp3"))

if __name__ == "__main__":
    main()
