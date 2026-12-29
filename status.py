#!/usr/bin/env python3
"""status.py — SEETAL ka POORA STATUS ek jagah (physical form ke liye).

Sections: TRAINING · DATA · AGENTS · SMARTNESS · TESTS · SYSTEM

    python3 status.py            # screen par
    python3 status.py --write    # docs/STATUS.md bhi likho
"""
from __future__ import annotations

import collections
import datetime
import importlib.util
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def _load(rel):
    name = os.path.basename(rel)[:-3]
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m      # dataclass + __future__ annotations ke liye zaroori (warna NoneType.__dict__)
    spec.loader.exec_module(m)
    return m


def _j(rel, default=None):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return default
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return default


def _dir_size(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.isdir(p):
        return 0, 0
    n = sz = 0
    for f in os.listdir(p):
        fp = os.path.join(p, f)
        if os.path.isfile(fp):
            n += 1
            sz += os.path.getsize(fp)
    return n, sz


def training_section():
    log = _j("reports/night-log.json", []) or []
    state = _j("reports/night-state.json", {"index": 0}) or {"index": 0}
    try:
        ns = _load("scripts/night_step.py")
        names = [d[0] for d in ns.DATASETS]
    except Exception:
        names = []
    idx = int(state.get("index", 0))
    nxt = names[idx % len(names)] if names else "?"
    counts = collections.Counter(e.get("dataset") for e in log)
    last = log[-1] if log else {}
    return {
        "rounds": len(log),
        "last": {k: last.get(k) for k in ("when", "dataset", "val_ce", "exit")},
        "state_index": idx,
        "next_dataset": nxt,
        "datasets": len(names),
        "per_dataset": dict(counts),
    }


def data_section():
    out = {}
    for d in ("data", "data-collected"):
        n, sz = _dir_size(d)
        out[d] = {"files": n, "mb": round(sz / 1e6, 2)}
    return out


def agents_section():
    kl = _j("reports/kaggle-agent-log.json", []) or []
    k = kl[-1] if kl else {}
    return {"kaggle_last": k}


def smartness_section():
    try:
        sm = _load("smartness.py")
        return sm.metrics()
    except Exception as e:
        return {"error": str(e)}


def tests_section(run=False):
    if not run:
        return {"note": "chalane ke liye: python3 status.py --tests"}
    r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"],
                       cwd=ROOT, capture_output=True, text=True, timeout=600)
    tail = (r.stderr or r.stdout or "").strip().splitlines()[-3:]
    return {"exit": r.returncode, "tail": tail}


PLATFORM_MODULES = ["model_gateway", "agent_runtime", "knowledge", "multimodal",
                    "plugin_registry", "vision", "prompts", "smartness", "agent"]


def platform_section():
    """Har platform module: file hai? import hota hai? kitne public functions."""
    out = {}
    for name in PLATFORM_MODULES:
        p = os.path.join(ROOT, name + ".py")
        if not os.path.exists(p):
            out[name] = {"ok": False, "why": "file nahi"}
            continue
        try:
            m = _load(name + ".py")
            api = [k for k, v in vars(m).items() if callable(v) and not k.startswith("_")]
            out[name] = {"ok": True, "api": len(api)}
        except Exception as e:
            out[name] = {"ok": False, "why": str(e)[:80]}
    return out


def system_section():
    out = {"python": sys.version.split()[0], "when": datetime.datetime.now(datetime.timezone.utc)
           .strftime("%Y-%m-%dT%H:%M:%SZ")}
    try:
        import torch
        out["torch"] = torch.__version__
        out["cuda"] = bool(torch.cuda.is_available())
    except Exception:
        pass
    out["docs"] = len([f for f in os.listdir(os.path.join(ROOT, "docs"))
                       if f.endswith(".md")]) if os.path.isdir(os.path.join(ROOT, "docs")) else 0
    return out


def text_report(s: dict) -> str:
    t = s["training"]
    L = [f"SEETAL STATUS — {s['system']['when']}", ""]
    L.append(f"TRAINING  rounds={t['rounds']}  datasets={t['datasets']}  "
             f"state={t['state_index']} -> next={t['next_dataset']}")
    L.append(f"          last: {t['last'].get('when')} {t['last'].get('dataset')} "
             f"val_ce={t['last'].get('val_ce')} exit={t['last'].get('exit')}")
    L.append("          per-dataset: " + ", ".join(f"{k}={v}" for k, v in t["per_dataset"].items()))
    L.append(f"DATA      data={s['data']['data']}  collected={s['data']['data-collected']}")
    L.append(f"AGENTS    kaggle: {s['agents']['kaggle_last'].get('action')} "
             f"ok={s['agents']['kaggle_last'].get('ok')} "
             f"at={s['agents']['kaggle_last'].get('when')}")
    sm = s["smartness"]
    L.append(f"SMARTNESS total={sm.get('total')} success={sm.get('success_rate')} "
             f"conf={sm.get('avg_confidence')} fails={sm.get('failures')}")
    L.append("PLATFORM  " + " ".join(
        f"{k}={'ok' if v.get('ok') else 'FAIL'}" for k, v in s["platform"].items()))
    L.append(f"TESTS     {s['tests']}")
    m = s.get("models", {})
    t = m.get("text", {})
    if t:
        L.append(f"MODELS    text={t.get('size')} {t.get('params'):,} params val_ce={t.get('val_ce')} "
                 f"ppl={t.get('val_ppl')} steps={t.get('steps')} when={t.get('when')}")
    L.append(f"          local_provider={m.get('local_provider')} kernels={m.get('kernels')} "
             f"vaani_issues={m.get('vaani_audit_issues')}")
    L.append(f"SYSTEM    python={s['system'].get('python')} torch={s['system'].get('torch')} "
             f"cuda={s['system'].get('cuda')} docs={s['system'].get('docs')}")
    return "\n".join(L)




def models_section():
    """Trained model(s) — kya juda hai system se."""
    rep = _j("reports/kaggle-mid-kaggle_report.json", {}) or {}
    st = _j("reports/kaggle-status.json", {}) or {}
    va = _j("reports/vaani-audit.json", {}) or {}
    out = {}
    if rep:
        out["text"] = {"ckpt": "reports/kaggle-mid-model.pt", "size": rep.get("size"),
                       "params": rep.get("params"), "val_ce": rep.get("val_ce"),
                       "val_ppl": rep.get("val_ppl"), "steps": rep.get("steps"),
                       "when": rep.get("when")}
    try:
        import model_gateway
        lp = model_gateway.LocalProvider()
        out["local_provider"] = {"ckpt": os.path.basename(lp.ckpt), "available": lp.available()}
    except Exception as e:  # pragma: no cover
        out["local_provider"] = {"error": str(e)[:80]}
    out["kernels"] = {"text": st.get("seetal-gpu-v2"), "vaani": st.get("seetal-vaani-train")}
    out["vaani_audit_issues"] = va.get("issue_count")
    return out


def build(run_tests=False):
    return {
        "models": models_section(),
        "training": training_section(),
        "data": data_section(),
        "agents": agents_section(),
        "smartness": smartness_section(),
        "platform": platform_section(),
        "tests": tests_section(run_tests),
        "system": system_section(),
    }


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    s = build(run_tests="--tests" in argv)
    rep = text_report(s)
    print(rep)
    if "--write" in argv:
        p = os.path.join(ROOT, "docs", "STATUS.md")
        open(p, "w", encoding="utf-8").write("# SEETAL STATUS\n\n```\n" + rep + "\n```\n")
        print("wrote docs/STATUS.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
