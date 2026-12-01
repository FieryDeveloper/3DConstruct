#!/bin/bash
#SBATCH -J cs-region
#SBATCH -p batch
#SBATCH -c 48
#SBATCH --mem=128G
#SBATCH -t 6:00:00
#SBATCH -a 0-29
#SBATCH -o logs/region_%A_%a.out
# Metric A re-scoring of all existing outputs, one set per array task.
set -euo pipefail
cd /work/users/g/u/guam/countershape
SETS=(pilot:data/built/pilot_chair_5leg partnet:data/built/partnet_chair_5leg cultural shortleg onearm repair
      fiveleg_b shortleg_b onearm_b repair_b chair_3leg chair_backtilt chair_cylleg chair_fatleg chair_tallback
      mug_2handle mug_nohandle table_3leg table_5leg table_shortleg
      lamp_2shade lamp_flipshade faucet_2spout faucet_spoutup eyeglasses_3lens eyeglasses_1lens
      bottle_neckoff bottle_2neck scissors_3blade scissors_longblade)
S=${SETS[$SLURM_ARRAY_TASK_ID]}
TAG=${S%%:*}
ARGS=(--tag "$TAG" --workers 48)
[[ "$S" == *:* ]] && ARGS+=(--built "${S#*:}")
ARGS+=(${EXTRA:-})  # e.g. sbatch --export=ALL,EXTRA=--sil for Metric B
/work/users/y/u/yuvraj/envs/meshtools/bin/python scripts/score_region.py "${ARGS[@]}"
