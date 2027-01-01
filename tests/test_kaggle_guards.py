"""tests/test_kaggle_guards.py — Kaggle dataset race se bachav (1 Jan 2027)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _nb():
    return json.load(open(os.path.join(ROOT, "kaggle", "video-kernel", "video_train.ipynb"), encoding="utf-8"))


def _wf(name):
    return open(os.path.join(ROOT, ".github", "workflows", name), encoding="utf-8").read()


def test_video_kernel_autodetect_and_failfast():
    src = "".join("".join(c["source"]) for c in _nb()["cells"])
    assert "/kaggle/input/datasets/" in src          # dusra mount path bhi
    assert "raise FileNotFoundError" in src          # silent fallback nahi


def test_video_chain_waits_for_dataset_file():
    s = _wf("kaggle-check.yml")
    assert "video-sft.jsonl" in s and "skip" in s


def test_kaggle_train_polls_dataset_ready():
    s = _wf("kaggle-train.yml")
    assert "dataset ready" in s and "sleep 30" in s


def test_video_kernel_github_fallback():
    src = "".join("".join(c["source"]) for c in _nb()["cells"])
    assert "raw.githubusercontent.com" in src and "seetal-video-data" in src
    assert "bundle khali" in src


def test_video_train_puts_bundle_in_video_dataset():
    s = _wf("video-train.yml")
    assert "video-train-bundle.jsonl" in s


def test_video_kernel_response_key_and_labels():
    src = "".join("".join(c["source"]) for c in _nb()["cells"])
    assert "r.get('response')" in src            # 'answer' key galat tha
    assert "b['labels'] = b['input_ids']" in src  # labels ke bina loss None
    assert "loss None" in src


def test_video_kernel_transformers_fallbacks():
    src = "".join("".join(c["source"]) for c in _nb()["cells"])
    assert "AutoModelForImageTextToText" in src
    assert "dtype=torch.float16" in src


def test_video_kernel_text_mix_no_video():
    src = "".join("".join(c["source"]) for c in _nb()["cells"])
    assert "r.get('kind') == 'text'" in src       # text mix ko video frames nahi
    assert "vids[(start + j) % len(vids)]" in src  # video None -> cycle (vids[0] fix)


def test_video_kernel_eval_step():
    src = "".join("".join(c["source"]) for c in _nb()["cells"])
    assert "video-train-bundle-eval.jsonl" in src
    assert "VAL_LOSS" in src


def test_video_kernel_no_loss_after_del():
    src = "".join("".join(c["source"]) for c in _nb()["cells"])
    assert "del out, loss, b" in src
    assert "float(STEP_LOG[-1])" in src     # del ke baad loss use nahi


def test_all_workflows_git_identity_before_commit():
    """git commit se pehle identity set honi chahiye (exit 128 se bachao)."""
    import glob
    for f in glob.glob(os.path.join(ROOT, ".github", "workflows", "*.yml")):
        s = open(f, encoding="utf-8").read()
        if "git commit" not in s:
            continue
        i = s.index("git commit")
        assert "git config user.email" in s[:i], f
