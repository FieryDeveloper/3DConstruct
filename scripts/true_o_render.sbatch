#!/bin/bash
# Re-shoot O for removals at truly hidden cameras (CPU Blender), one set per task.
#SBATCH -J cs-trueo-render
#SBATCH -p small
#SBATCH -c 4
#SBATCH --mem=16G
#SBATCH -t 3:00:00
#SBATCH -a 0-6
#SBATCH -o logs/trueo_render_%A_%a.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
SETS=(chair_3leg table_3leg onearm onearm_b shortleg shortleg_b table_shortleg)
$CS_ENVS/cs-trellis/bin/python scripts/render_true_o.py --tag ${SETS[$SLURM_ARRAY_TASK_ID]}
