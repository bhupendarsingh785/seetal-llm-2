#!/usr/bin/env python3
"""build_code_zip.py — kaggle/code-dataset/code.zip repo ke latest code se banao.

    python3 scripts/build_code_zip.py
Zip me: seetal_llm_v3/*, seetal_llm_2/*, seetal_llm_shared.py, kaggle/seetal_train_gpu.py
"""
from __future__ import annotations

import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "kaggle", "code-dataset", "code.zip")

INCLUDE_DIRS = ["seetal_llm_v3", "seetal_llm_2"]
INCLUDE_FILES = ["seetal_llm_shared.py", "kaggle/seetal_train_gpu.py"]


def main() -> int:
    n = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for d in INCLUDE_DIRS:
            base = os.path.join(ROOT, d)
            for f in sorted(os.listdir(base)):
                if f.endswith(".py"):
                    p = os.path.join(base, f)
                    z.write(p, os.path.join(d, f)); n += 1
        for f in INCLUDE_FILES:
            z.write(os.path.join(ROOT, f), f); n += 1
    print(f"code.zip: {n} files, {os.path.getsize(OUT)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
