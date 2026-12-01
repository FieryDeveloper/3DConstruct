#!/bin/bash
# Removal control, step 1 (CPU): render the typical object from the saved O camera, one set per task.
#SBATCH -J cs-canon-o-render
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 2:00:00
#SBATCH -a 0-7
#SBATCH -o logs/canon_o_render_%A_%a.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
SETS=(chair_3leg table_3leg onearm onearm_b shortleg shortleg_b table_shortleg mug_nohandle)
$CS_ENVS/cs-trellis/bin/python scripts/render_canon_o.py --tag ${SETS[$SLURM_ARRAY_TASK_ID]}
