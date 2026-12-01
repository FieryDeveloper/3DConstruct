#!/bin/bash
# Ablation 1, step 2 (1 GPU): TRELLIS + Hunyuan, seed 0, on every visibility level of 4 sets.
#SBATCH -J cs-abl-vis-gen
#SBATCH --gres=gpu:1
#SBATCH -c 12
#SBATCH --mem=64G
#SBATCH -t 10:00:00
#SBATCH -o logs/abl_vis_gen_%j.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
for m in hunyuan trellis; do
  for d in data/renders/{fiveleg_b,bottle_2neck,shortleg,chair_3leg}_vis[0-9][0-9][0-9]; do
    t=$(basename $d)
    $CS_ENVS/cs-$m/bin/python scripts/m6_generate.py --model $m --tag $t --renders $d/_flat --seeds 0 >> logs/gen_abl_vis_$m.log 2>&1
    echo "$m $t $(ls data/outputs/${m}_$t/s0 | wc -l)"
  done
done
