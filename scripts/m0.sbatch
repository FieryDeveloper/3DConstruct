#!/bin/bash
#SBATCH --job-name=cs_m0
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH --output=/common/guam/cs_logs/m0_%j.out
set -e
source /playpen/guam/countershape/env/common.sh
export PATH=$CS_ENVS/cs-triposr/bin:$PATH
which python
cd $CS_ROOT
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
START=$(date +%s)
python src/render/simple_render.py --ids configs/subsets/gso_m0_10.txt
python baselines/triposr/run_triposr.py data/renders/m0_gso/*.png
python scripts/m0_accept.py
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
