#!/bin/bash
# Re-shot O (edited object) and C (typical object) at truly hidden cameras: all 3 models, seeds 0-2 (1 GPU).
#SBATCH -J cs-trueo-gen
#SBATCH --gres=gpu:1
#SBATCH -c 12
#SBATCH --mem=64G
#SBATCH -t 8:00:00
#SBATCH -o logs/trueo_gen_%j.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
for m in triposr hunyuan trellis; do
  for s in chair_3leg table_3leg onearm onearm_b shortleg shortleg_b table_shortleg; do
    d=data/renders/${s}_o2/_flat
    [ -n "$(ls $d 2>/dev/null)" ] || { echo "skip $s"; continue; }
    $CS_ENVS/cs-$m/bin/python scripts/m6_generate.py --model $m --tag ${s}_o2 --renders $d >> logs/gen_trueo_$m.log 2>&1
    echo "$m ${s}_o2 $(ls data/outputs/${m}_${s}_o2/s0 | wc -l)"
  done
done
