# Source this in every job. All project state lives on gpu1's local /playpen (run jobs with -w gpu1).
export CS_NODE=gpu1
export CS_ROOT=/playpen/guam/countershape
export CS_ENVS=/playpen/guam/envs
export HF_HOME=/playpen/guam/hf_cache
export HF_HUB_CACHE=/playpen/guam/hf_cache/hub
export PIP_CACHE_DIR=/playpen/guam/pip_cache
export CONDA_PKGS_DIRS=/playpen/guam/conda_pkgs
export TMPDIR=/playpen/guam/tmp
export TORCH_CUDA_ARCH_LIST="8.6;8.9"  # nodes are RTX 6000 Ada (sm_89)
export ATTN_BACKEND=flash-attn
export SPCONV_ALGO=native
# gpu1 has 256 logical CPUs but a SOFT limit of 256 processes+threads per user (RLIMIT_NPROC; hard limit ~3M).
# Libraries that spawn one thread per core (xatlas, TBB/manifold3d, OpenMP defaults) hit it instantly, so raise
# the soft limit and keep thread pools small anyway.
ulimit -u 8192 2>/dev/null || ulimit -u 4096 2>/dev/null || true
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-6} OPENBLAS_NUM_THREADS=${OPENBLAS_NUM_THREADS:-1} MKL_NUM_THREADS=${MKL_NUM_THREADS:-1}
export CS_BLENDER_THREADS=${CS_BLENDER_THREADS:-8}
# Optional belt-and-braces: LD_PRELOAD=/playpen/guam/tools/shim/libnprocs_shim.so makes the machine report
# CS_FAKE_NPROCS (8) CPUs to thread-per-core libraries (source: tools/nprocs_shim.c).
source /common/guam/anaconda3/etc/profile.d/conda.sh
mkdir -p $PIP_CACHE_DIR $CONDA_PKGS_DIRS $TMPDIR $CS_ENVS
