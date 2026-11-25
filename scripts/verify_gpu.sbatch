#!/bin/bash
# First GPU job on a new cluster: node facts, imports in the three envs, then regenerate one published set at seed 0
# so its outputs can be compared with the existing ones.   scripts/sbatch_here.sh scripts/verify_gpu.sbatch [tag]
#SBATCH --job-name=cs_verify
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --output=logs/verify_%j.out
set -o pipefail
TAG=${1:-mug_nohandle}
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
echo "=== node"; hostname; nproc; echo "ulimit -u $(ulimit -u) (hard $(ulimit -Hu))"; free -g | head -2; df -h /work /tmp | tail -2
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
timeout 10 curl -sI https://huggingface.co | head -1 || echo "no internet from compute node"
echo "=== imports"
for e in cs-triposr cs-trellis cs-hunyuan; do
  echo "--- $e"; $CS_ENVS/$e/bin/python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.get_device_name(0), torch.cuda.get_device_capability(0))"
done
cd baselines/triposr/TripoSR && $CS_ENVS/cs-triposr/bin/python -c "import torchmcubes, tsr.system; print('triposr OK')"; cd $CS_ROOT
cd baselines/trellis/TRELLIS && $CS_ENVS/cs-trellis/bin/python -c "
import spconv, kaolin, xformers, diffoctreerast, diff_gaussian_rasterization, flash_attn
from trellis.pipelines import TrellisImageTo3DPipeline; print('trellis OK, flash_attn', flash_attn.__version__)"; cd $CS_ROOT
$CS_ENVS/cs-hunyuan/bin/python -c "from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline; print('hunyuan OK')"
while [ ! -s $TORCH_HOME/hub/checkpoints/dinov2_vitl14_reg4_pretrain.pth ]; do echo "waiting for DINOv2 weights in $TORCH_HOME"; sleep 60; done
echo "=== generation ($TAG, seed 0, 1 GPU) -> data/outputs/<model>_verify_$TAG"
R=data/renders/$TAG/_flat
mkdir -p logs
for m in triposr trellis hunyuan; do
  e=cs-$m; S=$(date +%s)
  $CS_ENVS/$e/bin/python scripts/m6_generate.py --model $m --tag verify_$TAG --renders $R --seeds 0 > logs/gen_verify_${TAG}_$m.log 2>&1
  echo "$m rc=$? in $(( $(date +%s) - S )) s: $(ls data/outputs/${m}_verify_$TAG 2>/dev/null | wc -l) entries"; tail -2 logs/gen_verify_${TAG}_$m.log
done
echo "=== compare with the published seed-0 outputs (Chamfer, unit-normalized)"
$CS_ENVS/cs-trellis/bin/python - "$TAG" <<'EOF'
import glob, os, sys
import numpy as np, trimesh
tag = sys.argv[1]
for m in ("triposr", "trellis", "hunyuan"):
    d = []
    for new in sorted(glob.glob(f"data/outputs/{m}_verify_{tag}/s0/**/*.obj", recursive=True) + glob.glob(f"data/outputs/{m}_verify_{tag}/s0/**/*.glb", recursive=True) + glob.glob(f"data/outputs/{m}_verify_{tag}/s0/**/*.ply", recursive=True))[:200]:
        old = new.replace(f"{m}_verify_{tag}", f"{m}_{tag}")
        if not os.path.exists(old):
            continue
        a = trimesh.load(new, force="mesh"); b = trimesh.load(old, force="mesh")
        for x in (a, b):
            x.apply_translation(-x.bounds.mean(0)); x.apply_scale(1.0 / np.ptp(x.bounds, axis=0).max())
        pa, pb = a.sample(20000), b.sample(20000)
        from scipy.spatial import cKDTree
        cd = 0.5 * (cKDTree(pb).query(pa)[0].mean() + cKDTree(pa).query(pb)[0].mean())
        d.append(cd)
    print(f"{m}: {len(d)} pairs, Chamfer new-vs-published mean {np.mean(d):.4f} max {np.max(d):.4f}" if d else f"{m}: no comparable pairs")
EOF
echo VERIFY_DONE
