#!/bin/bash
#SBATCH --job-name=cs_m1
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=02:00:00
#SBATCH --output=/common/guam/cs_logs/m1_%j.out
set -e
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
export PATH=$CS_ENVS/cs-triposr/bin:$PATH
cd $CS_ROOT
START=$(date +%s)
python src/render/simple_render.py --ids configs/subsets/gso_val50.txt --out data/renders/gso_val50_simple
python baselines/triposr/run_triposr.py data/renders/gso_val50_simple/*.png --out data/outputs/triposr_val50 2>&1 | grep -v Warning
echo "=== UNIT TEST ==="
python -m pytest -q -s tests/test_align.py
echo "=== EVAL ==="
python scripts/m1_eval.py --model triposr
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
