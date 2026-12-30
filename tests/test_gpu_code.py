"""tests/test_gpu_code.py — gpu_code.py (CUDA kernel generator + emulator)."""
import importlib.util
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "gpu_code.py")


def _load():
    spec = importlib.util.spec_from_file_location("gpu_code", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_kernels_exist():
    m = _load()
    assert set(m.KERNELS) >= {"vector_add", "gemm_tiled", "softmax", "layernorm"}


def test_syntax_rules():
    m = _load()
    for name, k in m.KERNELS.items():
        assert m.syntax_ok(k["cuda"]) == [], name


def test_emulator_math():
    m = _load()
    assert m.KERNELS["vector_add"]["emulate"]([1.0, 2.0], [3.0, 4.0]) == [4.0, 6.0]
    A, B = [[1.0, 2.0], [3.0, 4.0]], [[5.0, 6.0], [7.0, 8.0]]
    assert m.KERNELS["gemm_tiled"]["emulate"](A, B) == [[19.0, 22.0], [43.0, 50.0]]
    sm = m.KERNELS["softmax"]["emulate"]([1.0, 2.0, 3.0])
    assert abs(sum(sm) - 1.0) < 1e-9
    ln = m.KERNELS["layernorm"]["emulate"]([1.0, 2.0, 3.0])
    assert abs(sum(ln)) < 1e-5


def test_cli_check_exit0():
    r = subprocess.run([sys.executable, SCRIPT, "check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "emulator match" in r.stdout
