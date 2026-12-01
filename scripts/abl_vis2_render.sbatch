#!/bin/bash
# Full visibility sweep, extra sets, step 1 (CPU renders), one set per task.
#SBATCH -J cs-abl-vis2-render
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 3:00:00
#SBATCH -a 0-6
#SBATCH -o logs/abl_vis2_render_%A_%a.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
SETS=(table_5leg faucet_2spout chair_fatleg mug_2handle table_3leg onearm table_shortleg)
T=${SETS[$SLURM_ARRAY_TASK_ID]}
$CS_ENVS/cs-trellis/bin/python scripts/render_visibility.py --tag $T --ids configs/ablation/$T.txt
