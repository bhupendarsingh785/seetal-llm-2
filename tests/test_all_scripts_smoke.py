"""tests/test_all_scripts_smoke.py — sab scripts ka smoke test (gap: 44 bina test)."""
import ast
import glob
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = sorted(glob.glob(os.path.join(ROOT, "scripts", "*.py")))


def test_every_script_compiles():
    for p in SCRIPTS:
        src = open(p, encoding="utf-8").read()
        compile(src, p, "exec")            # syntax error = fail


def test_every_script_has_main_guard_or_defs():
    for p in SCRIPTS:
        src = open(p, encoding="utf-8").read()
        tree = ast.parse(src)
        has_guard = "__main__" in src
        has_defs = any(isinstance(n, (ast.FunctionDef, ast.ClassDef)) for n in tree.body)
        assert has_guard or has_defs, os.path.basename(p)


def test_no_playwright_at_module_level():
    """playwright (browser) module-level import na ho — CI me heavy/broken.
    torch wale train/eval scripts theek hain (unko torch chahiye hi)."""
    bad = []
    for p in SCRIPTS:
        src = open(p, encoding="utf-8").read()
        lines = [l for l in src.splitlines() if l.startswith(("import ", "from "))]
        if any("playwright" in l for l in lines):
            bad.append(os.path.basename(p))
    assert not bad, bad
