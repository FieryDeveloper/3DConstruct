#!/bin/bash
#SBATCH --job-name=cs_m3
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=/common/guam/cs_logs/m3_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
export PATH=$CS_ENVS/cs-trellis/bin:$PATH
mkdir -p /playpen/guam/tools
[ -x /playpen/guam/tools/blender-3.0.1-linux-x64/blender ] || tar -xf /common/guam/tmp/blender-3.0.1-linux-x64.tar.xz -C /playpen/guam/tools
echo "=== blender missing libs ==="; ldd /playpen/guam/tools/blender-3.0.1-linux-x64/blender | grep "not found" || echo none
cd $CS_ROOT
START=$(date +%s)
echo "=== UNIT TEST (visibility) ==="
python -m pytest -q -s tests/test_visibility.py
echo "=== RENDER gso_val50 via Blender harness ==="
python src/render/render.py --ids configs/subsets/gso_val50.txt --out data/renders/gso_val50_blender | tail -52
echo "RENDER_SECONDS=$(( $(date +%s) - START ))"
python baselines/trellis/run_trellis.py data/renders/gso_val50_blender/_flat/*.png --out data/outputs/trellis_val50_blender 2>&1 | grep -vi "warn\|it/s\]" | tail -3
echo "=== EVAL (TRELLIS on Blender renders) ==="
python scripts/m1_eval.py --model trellis_blender --pred-dir data/outputs/trellis_val50_blender | sed -n '/^{/,$p'
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
