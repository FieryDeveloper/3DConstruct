#!/bin/bash
# Calibration probes (known-good / known-bad fake outputs), all 30 sets: make_probes.py then score_region.py --sil.
#SBATCH -J cs-probes
#SBATCH -c 16
#SBATCH --mem=48G
#SBATCH -t 4:00:00
#SBATCH -a 0-29
#SBATCH -o logs/probes_%A_%a.out
set -euo pipefail
cd /work/users/g/u/guam/countershape
SETS=(pilot:data/built/pilot_chair_5leg partnet:data/built/partnet_chair_5leg cultural shortleg onearm repair
      fiveleg_b shortleg_b onearm_b repair_b chair_3leg chair_backtilt chair_cylleg chair_fatleg chair_tallback
      mug_2handle mug_nohandle table_3leg table_5leg table_shortleg
      lamp_2shade lamp_flipshade faucet_2spout faucet_spoutup eyeglasses_3lens eyeglasses_1lens
      bottle_neckoff bottle_2neck scissors_3blade scissors_longblade)
S=${SETS[$SLURM_ARRAY_TASK_ID]}
TAG=${S%%:*}
B=data/built/$TAG
[[ "$S" == *:* ]] && B=${S#*:}
PY=/work/users/y/u/yuvraj/envs/meshtools/bin/python
$PY scripts/make_probes.py --tag "$TAG" --built "$B"
$PY scripts/score_region.py --tag "${TAG}_probe" --built "$B" --sil --workers 16
