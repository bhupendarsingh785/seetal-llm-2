"""tests/test_big_model_push.py — 65M model ka 100MB git limit handling."""
import ast
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_should_git_push_threshold():
    src = open(os.path.join(ROOT, "kaggle", "seetal_train_gpu.py"), encoding="utf-8").read()
    tree = ast.parse(src)
    ns = {}
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name == "should_git_push":
            code = compile(ast.Module(body=[n], type_ignores=[]), "<x>", "exec")
            exec(code, ns)
    ns["GIT_LIMIT"] = 90 * 1024 * 1024
    f = ns["should_git_push"]
    assert f(50 * 1024 * 1024) is True          # 50MB -> git ok
    assert f(260 * 1024 * 1024) is False        # 65M model (260MB) -> release


def test_release_helper_exists():
    src = open(os.path.join(ROOT, "kaggle", "seetal_train_gpu.py"), encoding="utf-8").read()
    assert "push_model_release" in src and "Seetal-store" in src
