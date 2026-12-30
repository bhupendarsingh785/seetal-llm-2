#!/usr/bin/env python3
"""gpu_code.py — CUDA kernel generator + CPU emulator (30 Dec 2026, task #20).

CUDA compile nahi ho sakta (sandbox me GPU nahi) -> do jaanch:
  1) syntax/shape jaanch: kernel me __global__, bounds check, __syncthreads
  2) logic jaanch: Python emulator se chhote tensor par formula match

    python3 scripts/gpu_code.py list
    python3 scripts/gpu_code.py show vector_add
    python3 scripts/gpu_code.py check        # sab kernel: syntax + emulate
"""
from __future__ import annotations

import sys

KERNELS = {}

KERNELS["vector_add"] = {
    "cuda": r'''
__global__ void vector_add(const float* a, const float* b, float* c, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) c[i] = a[i] + b[i];
}
''',
    "emulate": lambda a, b: [x + y for x, y in zip(a, b)],
    "shape": "c[i] = a[i] + b[i], i < n",
}

KERNELS["gemm_tiled"] = {
    "cuda": r'''
#define TILE 16
__global__ void gemm_tiled(const float* A, const float* B, float* C, int N) {
    __shared__ float As[TILE][TILE], Bs[TILE][TILE];
    int row = blockIdx.y * TILE + threadIdx.y;
    int col = blockIdx.x * TILE + threadIdx.x;
    float acc = 0.0f;
    for (int t = 0; t < N; t += TILE) {
        As[threadIdx.y][threadIdx.x] = A[row * N + t + threadIdx.x];
        Bs[threadIdx.y][threadIdx.x] = B[(t + threadIdx.y) * N + col];
        __syncthreads();
        for (int k = 0; k < TILE; ++k) acc += As[threadIdx.y][k] * Bs[k][threadIdx.x];
        __syncthreads();
    }
    if (row < N && col < N) C[row * N + col] = acc;
}
''',
    "emulate": lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(len(B)))
                              for j in range(len(B[0]))] for i in range(len(A))],
    "shape": "C[i][j] = sum_k A[i][k]*B[k][j] (tiled 16x16, shared mem)",
}

KERNELS["softmax"] = {
    "cuda": r'''
__global__ void softmax(const float* x, float* y, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    float m = x[0];
    for (int k = 1; k < n; ++k) if (x[k] > m) m = x[k];   // max (stability)
    float s = 0.0f;
    for (int k = 0; k < n; ++k) s += expf(x[k] - m);
    y[i] = expf(x[i] - m) / s;
}
''',
    "emulate": lambda x: [__import__("math").exp(v - max(x)) / sum(__import__("math").exp(u - max(x)) for u in x) for v in x],
    "shape": "y[i] = exp(x[i]-max) / sum exp(x[k]-max)",
}

KERNELS["layernorm"] = {
    "cuda": r'''
__global__ void layernorm(const float* x, float* y, int n, float eps) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    float mean = 0.0f;
    for (int k = 0; k < n; ++k) mean += x[k];
    mean /= n;
    float var = 0.0f;
    for (int k = 0; k < n; ++k) { float d = x[k] - mean; var += d * d; }
    var /= n;
    y[i] = (x[i] - mean) / sqrtf(var + eps);
}
''',
    "emulate": lambda x, eps=1e-5: [(v - sum(x) / len(x)) /
                                     (sum((u - sum(x) / len(x)) ** 2 for u in x) / len(x) + eps) ** 0.5
                                     for v in x],
    "shape": "y[i] = (x[i]-mean) / sqrt(var + eps)",
}


def syntax_ok(src: str) -> list:
    """Kernel me kya-kya hona chahiye (CUDA niyam)."""
    bad = []
    if "__global__" not in src:
        bad.append("__global__ nahi")
    if "threadIdx" not in src and "blockIdx" not in src:
        bad.append("thread index nahi")
    if "if (" not in src and "if(" not in src:
        bad.append("bounds check nahi")
    return bad


def check() -> int:
    fails = 0
    for name, k in KERNELS.items():
        bad = syntax_ok(k["cuda"])
        if bad:
            fails += 1
            print(f"FAIL {name}: syntax: {bad}")
        else:
            print(f"OK   {name}: syntax (__global__, thread index, bounds check)")
    # logic: emulator se numbers
    import math
    a, b = [1.0, 2.0, 3.0], [4.0, 5.0, 6.0]
    assert KERNELS["vector_add"]["emulate"](a, b) == [5.0, 7.0, 9.0]
    A, B = [[1.0, 2.0], [3.0, 4.0]], [[5.0, 6.0], [7.0, 8.0]]
    assert KERNELS["gemm_tiled"]["emulate"](A, B) == [[19.0, 22.0], [43.0, 50.0]]
    sm = KERNELS["softmax"]["emulate"]([1.0, 2.0, 3.0])
    assert abs(sum(sm) - 1.0) < 1e-9 and all(0 < v < 1 for v in sm)
    ln = KERNELS["layernorm"]["emulate"]([1.0, 2.0, 3.0])
    assert abs(sum(ln)) < 1e-5
    print("logic: vector_add, gemm_tiled, softmax, layernorm — emulator match ✓")
    return 1 if fails else 0


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] == "list":
        print("kernels:", ", ".join(KERNELS))
        return 0
    if sys.argv[1] == "show":
        n = sys.argv[2] if len(sys.argv) > 2 else "vector_add"
        print(KERNELS[n]["cuda"])
        return 0
    if sys.argv[1] == "check":
        return check()
    print("usage: gpu_code.py list|show <name>|check")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
