#!/bin/bash
# Ablation 2 (1 GPU): guidance strength 1 and 10 (default 5) for TRELLIS + Hunyuan, seed 0, V and P views, 4 sets.
#SBATCH -J cs-abl-cfg-gen
#SBATCH --gres=gpu:1
#SBATCH -c 12
#SBATCH --mem=64G
#SBATCH -t 8:00:00
#SBATCH -o logs/abl_cfg_gen_%j.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
for m in hunyuan trellis; do
  for t in fiveleg_b bottle_2neck shortleg faucet_2spout; do
    for g in 1 10; do
      $CS_ENVS/cs-$m/bin/python scripts/m6_generate.py --model $m --tag ${t}_cfg$g --renders data/renders/$t/_flat \
        --ids configs/ablation/$t.txt --conds V P --seeds 0 --cfg $g >> logs/gen_abl_cfg_$m.log 2>&1
      echo "$m ${t}_cfg$g $(ls data/outputs/${m}_${t}_cfg$g/s0 | wc -l)"
    done
  done
done
