#!/bin/bash
#SBATCH --job-name=cs_m3b
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --output=/common/guam/cs_logs/m3b_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
export PATH=$CS_ENVS/cs-trellis/bin:$PATH
cd $CS_ROOT
START=$(date +%s)
python src/render/render.py --ids configs/subsets/gso_val50.txt --out data/renders/gso_val50_blender1024 --res 1024 | tail -3
python baselines/trellis/run_trellis.py data/renders/gso_val50_blender1024/_flat/*.png --out data/outputs/trellis_val50_blender1024 2>&1 | grep -vi "warn\|it/s\]" | tail -2
python scripts/m1_eval.py --model trellis_blender1024 --pred-dir data/outputs/trellis_val50_blender1024 > /dev/null
echo "=== PAIRED COMPARISONS vs M2 (simple renders) ==="
python scripts/compare_metrics.py data/outputs/metrics_trellis_val50.json data/outputs/metrics_trellis_blender_val50.json
python scripts/compare_metrics.py data/outputs/metrics_trellis_val50.json data/outputs/metrics_trellis_blender1024_val50.json
mkdir -p /common/guam/cs_logs/m3_samples
for o in 30_CONSTRUCTION_SET Crosley_Alarm_Clock_Vintage_Metal DIM_CDG; do
  cp data/renders/gso_val50_simple/$o.png /common/guam/cs_logs/m3_samples/${o}_simple.png
  cp data/renders/gso_val50_blender/$o/000.png /common/guam/cs_logs/m3_samples/${o}_blender512.png
done
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
