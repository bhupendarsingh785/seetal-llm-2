# Rattle hello-world (SEETAL)

Rattle (anthropics/rattle, 17 Dec 2026, Apache-2.0) ka sabse chhota program —
**Rust dialect** (`#![dialect(Rust)]`) me, jisme contract/proof nahi chahiye
(guide: "The easiest way to get started is the Rust dialect").

## Build kaise hota (official guide ke hisaab se)
Requirements (rattle/README.md "Getting started"):
- x86-64 Linux + AVX2
- **16 GiB RAM** (bootstrap ke liye 32 GiB), ~10 GB disk
- gcc, Bazelisk (`bazel`), rustup, network
- compiler build from source: **4–6 ghante** (12 cores)

```sh
bazel build //rattle-hello:hello      # (repo root ko Rattle module me use karke)
bazel run   //rattle-hello:hello
```

Unproved fast path (guide): `rattle build --unproved` — proofs skip, guarantees nahi.

## SEETAL sandbox me kya hua (sach)
- Ye file likhi hai — **compile/run NAHI hua**: sandbox me 1 CPU, ~2 GB RAM,
  Rattle ka bootstrap 16–32 GiB RAM maangta hai + 4–6 ghante.
- Isliye syntax guide/examples se match karke likha (Rust dialect main + println!),
  par **verify nahi hua** — jab 16+ GiB wali machine mile tab `bazel run` chala kar
  output check karna hai.
