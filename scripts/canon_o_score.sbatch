#!/bin/bash
# Removal control, step 3 (after canon_o_gen.sbatch): score outputs; their "C" = typical object seen from the O camera.
#SBATCH -J cs-canon-o-score
#SBATCH -c 16
#SBATCH --mem=48G
#SBATCH -t 3:00:00
#SBATCH -a 0-7
#SBATCH -o logs/canon_o_score_%A_%a.out
set -euo pipefail
cd /work/users/g/u/guam/countershape
SETS=(chair_3leg table_3leg onearm onearm_b shortleg shortleg_b table_shortleg mug_nohandle)
T=${SETS[$SLURM_ARRAY_TASK_ID]}
/work/users/y/u/yuvraj/envs/meshtools/bin/python scripts/score_region.py --tag ${T}_co --built data/built/$T --sil --workers 16
