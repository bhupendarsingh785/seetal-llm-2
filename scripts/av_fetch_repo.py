#!/usr/bin/env python3
"""av_fetch_repo.py — repo-library-manifest se audio files download karo (training ke liye).

    python3 scripts/av_fetch_repo.py --limit 50 --out data/audio-video/repo-audio
Har file: gh api contents -> base64 decode.
"""
import argparse, base64, json, os, subprocess

MAN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "audio-video", "repo-library-manifest.jsonl")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--out", default="data/audio-video/repo-audio")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = [json.loads(l) for l in open(MAN, encoding="utf-8") if l.strip()]
    done = 0
    for r in rows[:a.limit]:
        repo = r["source"].split(":")[0].replace("repo ", "")
        path = r["source"].split(":", 1)[1]
        dst = os.path.join(a.out, r["name"])
        if os.path.exists(dst):
            continue
        out = subprocess.run(["gh", "api", f"repos/bhupendarsingh785/{repo}/contents/{path}", "--jq", ".content"],
                             capture_output=True, text=True, timeout=60).stdout
        try:
            open(dst, "wb").write(base64.b64decode(out.strip()))
            done += 1
        except Exception as e:
            print("skip", r["name"], str(e)[:40])
    print("downloaded", done, "->", a.out)


if __name__ == "__main__":
    main()
