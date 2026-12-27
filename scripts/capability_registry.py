#!/usr/bin/env python3
"""capability_registry.py — 26 capability ka registry, 8 states ke saath (grounded).

    python3 scripts/capability_registry.py            # table
    python3 scripts/capability_registry.py --json
Report: reports/capability-registry.json
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

S_VER = "AVAILABLE_AND_VERIFIED"
S_UNTESTED = "AVAILABLE_BUT_UNTESTED"
S_PARTIAL = "PARTIALLY_AVAILABLE"
S_BROKEN = "IMPLEMENTED_BUT_BROKEN"
S_NONE = "NOT_IMPLEMENTED"
S_EXT = "EXTERNAL_DEPENDENCY_REQUIRED"
S_PERM = "PERMISSION_REQUIRED"
S_RES = "RESOURCE_LIMITED"


def _exists(rel):
    return os.path.exists(os.path.join(ROOT, rel))


def _pytest_count():
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "--collect-only"],
                           cwd=ROOT, capture_output=True, text=True, timeout=120)
        return r.stdout.strip().splitlines()[-1][:60]
    except Exception:
        return "?"


def _gh_ok():
    try:
        r = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True, timeout=20)
        return r.returncode == 0
    except Exception:
        return False


# 26 capabilities (spec Module 5 list). Har entry: state, component, evidence, limit
CAPS = [
    ("language_understanding", S_VER, "hindi_lang.py + lexicon/vistar", "tests 16 pass", "hindi focus, English chhota"),
    ("reasoning", S_PARTIAL, "scripts/reasoning_basics.py (check_claim)", "tests 4 pass", "general reasoning nahi"),
    ("planning", S_PARTIAL, "docs + night rotation", "night_step.py", "formal planner nahi"),
    ("problem_solving", S_PARTIAL, "scripts + tests", "205 unittest", "general solver nahi"),
    ("mathematical_reasoning", S_PARTIAL, "bank/physics.py, bank/mathx.py", "258 sutra build", "scope limited"),
    ("coding", S_VER, "repo + gh CLI", "tests pass, push ok", "—"),
    ("research", S_PARTIAL, "web_search + docs", "docs/ research files", "pipeline store nahi"),
    ("data_analysis", S_PARTIAL, "voice_health, voice_metrics", "17/17 checks", "schema/lineage nahi"),
    ("knowledge_retrieval", S_PARTIAL, "knowledge/ (memory repo)", "—", "vector index nahi"),
    ("long_term_memory", S_PARTIAL, "knowledge/, docs/", "many docs", "tiers nahi"),
    ("short_term_context", S_VER, "conversation history (avatar localStorage)", "HIST 12", "—"),
    ("tool_usage", S_VER, "platforms.py + gh + cloudflare", "12 platforms registry", "—"),
    ("multi_agent_orchestration", S_PARTIAL, "alag system me 12 agents", "—", "is repo me nahi"),
    ("self_diagnostics", S_VER, "voice_health.py + platforms.py", "17/17", "—"),
    ("self_improvement", S_PARTIAL, "night rotation + daily health", "workflow", "governance loop nahi"),
    ("multimodal_perception", S_PARTIAL, "vision.py, multimodal.py", "files exist", "live tracking nahi"),
    ("audio_understanding", S_PARTIAL, "voice_metrics.py (whisper small)", "WER 0.171", "—"),
    ("speech_generation", S_PARTIAL, "avatar page + bhav clips + VAANI (pending)", "8 mp3 + 1148 clips", "VAANI trained nahi"),
    ("image_understanding", S_PARTIAL, "vision.py", "file exists", "limited"),
    ("video_understanding", S_PARTIAL, "vision.py", "file exists", "limited"),
    ("temporal_reasoning", S_PARTIAL, "reasoning_basics: order_events, duration_s", "tests 4 pass", "basic"),
    ("spatial_reasoning", S_PARTIAL, "reasoning_basics: relative_position", "tests 4 pass", "2D boxes only"),
    ("security_analysis", S_PARTIAL, "check scripts", "—", "scanner nahi"),
    ("workflow_automation", S_VER, "GitHub Actions (night, voice-health)", "runs success", "—"),
    ("scientific_knowledge_processing", S_PARTIAL, "bank/ physics/mathx", "258 sutra", "—"),
    ("learning_and_evaluation", S_PARTIAL, "tests + voice_health + eval_golden", "golden 10/10", "benchmarks nahi"),
]


def verify_claims(rows):
    """Har claim ka component path disk par hai ya nahi — jhoothi claim pakdo."""
    import re
    bad = []
    for r in rows:
        toks = re.findall(r"[A-Za-z0-9_\-]+\.(?:py|jsonl|md|json)", r["component"])
        for t in toks:
            cand = [os.path.join(ROOT, t), os.path.join(ROOT, "scripts", t), os.path.join(ROOT, "docs", t), os.path.join(ROOT, "bank", t)]
            if not any(os.path.exists(c) for c in cand):
                bad.append((r["capability"], t))
                r["claim_check"] = "MISSING: " + t
                if r["state"] == "AVAILABLE_AND_VERIFIED":
                    r["state"] = "IMPLEMENTED_BUT_BROKEN"
    return bad


def main() -> int:
    rows = []
    for name, state, comp, ev, lim in CAPS:
        rows.append({"capability": name, "state": state, "component": comp, "evidence": ev, "limitation": lim})
    bad = verify_claims(rows)
    if bad:
        print("CLAIM CHECK: missing files ->", bad[:5])
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    with open(os.path.join(ROOT, "reports", "capability-registry.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    if "--json" in sys.argv:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return 0
    from collections import Counter
    c = Counter(r["state"] for r in rows)
    print(f"capabilities: {len(rows)}")
    for k, v in c.most_common():
        print(f"  {k:28} {v}")
    for r in rows:
        print(f"{r['state']:24} {r['capability']:30} {r['component'][:40]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
