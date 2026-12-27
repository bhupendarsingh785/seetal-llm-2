import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_require_gpu_uses_parser_var():
    """regression: args.require_gpu (NameError) nahi hona chahiye — a.require_gpu ho."""
    src = open(os.path.join(ROOT, "kaggle", "seetal_train_gpu.py"), encoding="utf-8").read()
    assert "args.require_gpu" not in src
    assert "a.require_gpu" in src


def test_agent_ok_requires_gpu():
    src = open(os.path.join(ROOT, "kaggle", "agent.py"), encoding="utf-8").read()
    assert 'ok = (status == "COMPLETE") and bool(gpu_ok) and not blocked' in src


def test_no_hidden_git_pull_failure():
    src = open(os.path.join(ROOT, ".github", "workflows", "kaggle-agent.yml"), encoding="utf-8").read()
    assert "git pull --rebase -q origin main || true" not in src
