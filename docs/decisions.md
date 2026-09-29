# Decisions

## 2026-09-28 — Cluster hardware

The a6000 partition nodes are actually **RTX 6000 Ada (sm_89, 48 GB, driver 590.48)**, not A6000 (sm_86). Extensions are built with TORCH_CUDA_ARCH_LIST="8.6;8.9". All project state lives on gpu1:/playpen/guam (node-local); jobs must use --nodelist=gpu1.

## 2026-09-28 — torchmcubes build

Upstream master sets C++20/CUDA C++20, which breaks with std::lerp; we build it as C++17 with conda gcc 11 (system gcc 14 is unsupported by CUDA 12.1). See env/install_triposr.sh.
