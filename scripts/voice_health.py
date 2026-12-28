#!/usr/bin/env python3
"""voice_health.py — SEETAL voice system ka roz ka health check (ek command).

    python3 scripts/voice_health.py
Exit 0 = sab pass, 1 = koi check fail.
Report: reports/voice-health.json
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = "अआइईउऊऋएऐओऔकखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह"
CONJ = ["क्ष", "त्र", "ज्ञ", "श्र", "द्व", "प्र", "न्त", "न्द", "म्ब", "ङ्ग", "ञ्च", "ट्ट", "ड्ड", "ल्ल", "ह्म"]
FEATS = ["__normTTS", "vadon", "wakeon", "mouth", "/chat", "bhavrow", "SpeechRecognition", "seetal_hist"]


def n_lines(p):
    try:
        return sum(1 for l in open(p, encoding="utf-8") if l.strip())
    except OSError:
        return 0


def main() -> int:
    res, fails = {}, []

    def chk(name, ok, detail=""):
        res[name] = {"ok": bool(ok), "detail": detail}
        if not ok:
            fails.append(name)

    # 1) data
    lex = n_lines(os.path.join(ROOT, "data", "hindi-emotion-lexicon.jsonl"))
    vist = n_lines(os.path.join(ROOT, "data", "hindi-bhav-vistar.jsonl"))
    sent = n_lines(os.path.join(ROOT, "data", "vaani-sentences.jsonl"))
    vist_s = n_lines(os.path.join(ROOT, "data", "vaani-vistar-sentences.jsonl"))
    cc = n_lines(os.path.join(ROOT, "data", "vaani-crosscheck-sentences.jsonl"))
    chk("data_lexicon_8", lex >= 8, f"{lex} bhav")
    chk("data_vistar_30", vist >= 30, f"{vist} up-bhav")
    chk("data_sentences", sent >= 320, f"{sent}")
    chk("data_vistar_sentences", vist_s >= 100, f"{vist_s}")
    chk("data_crosscheck", cc >= 90, f"{cc}")

    # 2) akshar coverage (main + crosscheck)
    txt = ""
    for f in ("vaani-sentences.jsonl", "vaani-vistar-sentences.jsonl", "vaani-crosscheck-sentences.jsonl"):
        p = os.path.join(ROOT, "data", f)
        if os.path.exists(p):
            txt += " ".join(json.loads(l)["text"] for l in open(p, encoding="utf-8") if l.strip())
    miss = [c for c in ALL if c not in txt]
    chk("akshar_coverage", not miss, "missing: " + ("".join(miss) or "koi nahi"))
    misscj = [c for c in CONJ if c not in txt]
    chk("conjunct_coverage", not misscj, "missing: " + (", ".join(misscj) or "koi nahi"))

    # 3) teacher clips
    man = n_lines(os.path.join(ROOT, "data", "vaani-teacher", "manifest.jsonl"))
    chk("teacher_clips_900", man >= 900, f"{man} clips")

    # 4) bhav clips + metrics
    bhav_dir = os.path.join(ROOT, "web", "bhav")
    mp3 = [f for f in os.listdir(bhav_dir) if f.endswith(".mp3")] if os.path.isdir(bhav_dir) else []
    chk("bhav_clips_8", len(mp3) == 8, f"{len(mp3)} mp3")
    try:
        m = json.load(open(os.path.join(ROOT, "reports", "voice-metrics.json"), encoding="utf-8"))
        wer = sum(v["wer"] for v in m.values()) / len(m)
        mos = sum(v["dnsmos_ovrl"] for v in m.values()) / len(m)
        chk("wer_le_0.25", wer <= 0.25, f"{wer:.3f}")
        chk("dnsmos_ge_2.8", mos >= 2.8, f"{mos:.2f}")
    except Exception as e:
        chk("metrics_file", False, str(e)[:60])

    # 5) avatar page features
    page = open(os.path.join(ROOT, "web", "avatar.html"), encoding="utf-8").read()
    missf = [f for f in FEATS if f not in page]
    chk("avatar_features", not missf, "missing: " + (", ".join(missf) or "koi nahi"))
    chk("avatar_vad_tuned", "SPEECH_MS = 200" in page and "SILENCE_MS = 700" in page, "200/700")

    # 6) tests (pytest voice files)
    r = subprocess.run([sys.executable, "-m", "pytest", "-q",
                        "tests/test_hindi_lang.py", "tests/test_bhav_vistar.py",
                        "tests/test_vaani.py", "tests/test_voice_text.py"],
                       cwd=ROOT, capture_output=True, text=True)
    out1 = (r.stdout or r.stderr or "").strip().splitlines()
    chk("pytest_voice", r.returncode == 0, (out1[-1] if out1 else "")[:80])

    # 7) stress test (2000 sentences)
    r2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "voice_stress_test.py"), "--n", "2000"],
                        cwd=ROOT, capture_output=True, text=True)
    out2 = (r2.stdout or r2.stderr or "").strip().splitlines()
    chk("stress_2000", r2.returncode == 0, (out2[0] if out2 else "")[:80])

    # 7b) self-model: knowledge graph + evidence ledger
    r3 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "knowledge_graph.py")],
                        cwd=ROOT, capture_output=True, text=True, timeout=120)
    chk("knowledge_graph", r3.returncode == 0, (r3.stdout or "").strip().splitlines()[0][:60] if r3.stdout else "")
    try:
        led = [json.loads(l) for l in open(os.path.join(ROOT, "reports", "evidence-ledger.jsonl"), encoding="utf-8") if l.strip()]
        chk("evidence_ledger", len(led) > 0, f"{len(led)} rows")
    except Exception as e:
        chk("evidence_ledger", False, str(e)[:60])

    # 7c) anti-jhooth: verified dates fresh + capability claim files exist
    try:
        import datetime as _dt
        pv = json.load(open(os.path.join(ROOT, "reports", "platform-verified.json"), encoding="utf-8"))
        stale = []
        for k, v in pv.items():
            age = (_dt.date.today() - _dt.date.fromisoformat(v["verified_at"])).days
            if age > 7:
                stale.append(f"{k}:{age}d")
        chk("platform_verified_fresh", not stale, ("stale: " + ", ".join(stale)) if stale else "sab 7 din ke andar")
    except Exception as e:
        chk("platform_verified_fresh", False, str(e)[:60])

    r4 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "capability_registry.py")],
                        cwd=ROOT, capture_output=True, text=True, timeout=120)
    chk("capability_claims", r4.returncode == 0 and "CLAIM CHECK: missing" not in (r4.stdout or ""),
        (r4.stdout or "").splitlines()[0][:60] if r4.stdout else "")

    r5 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "evidence_ledger.py"), "--verify"],
                        cwd=ROOT, capture_output=True, text=True, timeout=120)
    chk("ledger_verify", r5.returncode == 0, (r5.stdout or "").strip().splitlines()[-1][:60] if r5.stdout else "")

    # 8) notebook + docs
    nb = os.path.join(ROOT, "notebooks", "vaani-kokoro-colab.ipynb")
    chk("notebook_exists", os.path.exists(nb), "vaani-kokoro-colab.ipynb")
    try:
        ds = open(os.path.join(ROOT, "docs", "VOICE-SETTINGS.md"), encoding="utf-8").read()
        chk("docs_settings", ("200" in ds and "700" in ds), "settings values doc me hain")
    except Exception as e:
        chk("docs_settings", False, str(e)[:60])

    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "voice-health.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    ok = sum(1 for v in res.values() if v["ok"])
    print(f"voice health: {ok}/{len(res)} pass")
    for k, v in res.items():
        print(("PASS " if v["ok"] else "FAIL ") + k + (" — " + v["detail"] if v["detail"] else ""))
    return 0 if not fails else 1


if __name__ == "__main__":
    raise SystemExit(main())
# trigger 05:13
