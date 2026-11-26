# Source this in every job. Paths are chosen by host: the CS cluster (gpu1, node-local /playpen) or UNC RC sycamore (/work).
case "$(hostname -s)" in
  sycamore*|g150*|nep150*)
    export CS_CLUSTER=sycamore
    export CS_ROOT=/work/users/g/u/guam/countershape
    export CS_ENVS=/work/users/g/u/guam/envs
    export HF_HOME=/work/users/g/u/guam/hf_cache
    export HF_HUB_CACHE=/work/users/g/u/guam/hf_cache/hub
    export U2NET_HOME=/work/users/g/u/guam/hf_cache/u2net/.u2net
    export TORCH_HOME=/work/users/g/u/guam/hf_cache/torch   # torch.hub cache (TRELLIS loads DINOv2 from it)
    export PIP_CACHE_DIR=/work/users/g/u/guam/pip_cache
    export CONDA_PKGS_DIRS=/work/users/g/u/guam/conda_pkgs
    export TMPDIR=/work/users/g/u/guam/tmp
    export CS_BLENDER=/work/users/g/u/guam/tools/blender-3.0.1-linux-x64/blender
    export CS_PARTNET=/work/users/g/u/guam/partnet/data_v0
    export CS_STAGE=/work/users/g/u/guam/countershape/stage   # exp_run copies figures + summaries here per set
    export TORCH_CUDA_ARCH_LIST="9.0"  # H100 (sm_90)
    source /etc/profile.d/modules.sh 2>/dev/null
    module load anaconda/2025.12-2 >/dev/null 2>&1
    CONDA_SH="$(conda info --base 2>/dev/null)/etc/profile.d/conda.sh"
    ;;
  *)
    export CS_CLUSTER=cs
    export CS_NODE=gpu1
    export CS_ROOT=/playpen/guam/countershape
    export CS_ENVS=/playpen/guam/envs
    export HF_HOME=/playpen/guam/hf_cache
    export HF_HUB_CACHE=/playpen/guam/hf_cache/hub
    export PIP_CACHE_DIR=/playpen/guam/pip_cache
    export CONDA_PKGS_DIRS=/playpen/guam/conda_pkgs
    export TMPDIR=/playpen/guam/tmp
    export CS_STAGE=/common/guam/cs_logs
    export TORCH_CUDA_ARCH_LIST="8.6;8.9"  # nodes are RTX 6000 Ada (sm_89)
    CONDA_SH=/common/guam/anaconda3/etc/profile.d/conda.sh
    ;;
esac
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
source "$CONDA_SH"
mkdir -p $PIP_CACHE_DIR $CONDA_PKGS_DIRS $TMPDIR $CS_ENVS
