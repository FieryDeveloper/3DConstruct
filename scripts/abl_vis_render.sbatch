#!/bin/bash
# Ablation 1, step 1 (CPU): visibility sweep renders (8 levels), one set per task.
#SBATCH -J cs-abl-vis-render
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 3:00:00
#SBATCH -a 0-3
#SBATCH -o logs/abl_vis_render_%A_%a.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
SETS=(fiveleg_b bottle_2neck shortleg chair_3leg)
T=${SETS[$SLURM_ARRAY_TASK_ID]}
$CS_ENVS/cs-trellis/bin/python scripts/render_visibility.py --tag $T --ids configs/ablation/$T.txt
