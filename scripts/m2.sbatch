#!/bin/bash
#SBATCH --job-name=cs_m2
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=/common/guam/cs_logs/m2_%j.out
set -e
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
export PATH=$CS_ENVS/cs-trellis/bin:$PATH
cd $CS_ROOT
START=$(date +%s)
python baselines/trellis/run_trellis.py data/renders/gso_val50_simple/*.png --out data/outputs/trellis_val50 2>&1 | grep -vi "warn\|it/s\]"
echo "GEN_SECONDS=$(( $(date +%s) - START ))"
echo "=== EVAL (to_glb) ==="
python scripts/m1_eval.py --model trellis | sed -n '/^{/,$p'
echo "=== EVAL (raw mesh) ==="
python scripts/m1_eval.py --model trellis --pred-dir data/outputs/trellis_val50 --suffix _raw.ply | sed -n '/^{/,$p'
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
