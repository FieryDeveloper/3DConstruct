#!/bin/bash
# CPU: does the camera's visible fraction (cf faces near the part) match seeing where a removed part is missing?
#SBATCH -J cs-remvis
#SBATCH -p small
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 6:00:00
#SBATCH -a 0-7
#SBATCH -o logs/remvis_%A_%a.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
SETS=(chair_3leg table_3leg onearm onearm_b shortleg shortleg_b table_shortleg mug_nohandle)
$CS_ENVS/cs-trellis/bin/python scripts/check_removal_visibility.py --tag ${SETS[$SLURM_ARRAY_TASK_ID]} ${EXTRA:-}
