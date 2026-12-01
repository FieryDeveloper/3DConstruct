#!/bin/bash
# Ablations, scoring (CPU): one tag per task. Usage: sbatch -a 0-N abl_score.sbatch <list file of "tag built_dir">
#SBATCH -J cs-abl-score
#SBATCH -c 16
#SBATCH --mem=48G
#SBATCH -t 2:00:00
#SBATCH -o logs/abl_score_%A_%a.out
set -euo pipefail
cd /work/users/g/u/guam/countershape
read -r T B < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" $1)
/work/users/y/u/yuvraj/envs/meshtools/bin/python scripts/score_region.py --tag $T --built $B --sil --workers 16
