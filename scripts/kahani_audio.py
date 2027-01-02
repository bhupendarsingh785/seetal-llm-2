#!/usr/bin/env python3
"""kahani_audio.py START END — kahani ki lines ka wav banata hai (chunk me, OOM se bachne ke liye)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "scripts"))
from voice_engine import load_voices, synth, write_wav, SR

def main():
    a, b = int(sys.argv[1]), int(sys.argv[2])
    rows = json.load(open(os.path.join(ROOT, "data", "kahani-bhoot-bangla.json"), encoding="utf-8"))
    os.makedirs("/scratch/work/kahani", exist_ok=True)
    vs = load_voices()
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="h")
    for i in range(a, min(b, len(rows))):
        voice, bhav, text = rows[i]
        try:
            au = synth(text, voice, bhav=bhav, intensity=1.0, pipe=pipe, voices=vs)
            write_wav(au, f"/scratch/work/kahani/{i:02d}.wav")
            print(f"{i+1:2d}. {voice:10s} {bhav:8s} {len(au)/SR:.2f}s", flush=True)
        except Exception as e:
            print("fail", i, voice, str(e)[:80], flush=True)

if __name__ == "__main__":
    main()
