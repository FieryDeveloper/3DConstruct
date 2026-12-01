#!/bin/bash
# Guidance follow-up (1 GPU), V only: seeds 1-2 for guidance 1 / 10 on the first 4 sets; guidance 1 / 10, seeds 0-2, on 4 more sets.
#SBATCH -J cs-abl-cfg3-gen
#SBATCH --gres=gpu:1
#SBATCH -c 12
#SBATCH --mem=64G
#SBATCH -t 6:00:00
#SBATCH -o logs/abl_cfg3_gen_%j.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
for m in hunyuan trellis; do
  for g in 1 10; do
    for t in shortleg fiveleg_b bottle_2neck faucet_2spout; do
      $CS_ENVS/cs-$m/bin/python scripts/m6_generate.py --model $m --tag ${t}_cfg$g --renders data/renders/$t/_flat \
        --ids configs/ablation/$t.txt --conds V --seeds 1 2 --cfg $g >> logs/gen_abl_cfg3_$m.log 2>&1
      echo "$m ${t}_cfg$g $(ls data/outputs/${m}_${t}_cfg$g/s1 | wc -l)"
    done
    for t in table_shortleg chair_fatleg table_5leg chair_3leg; do
      $CS_ENVS/cs-$m/bin/python scripts/m6_generate.py --model $m --tag ${t}_cfg$g --renders data/renders/$t/_flat \
        --ids configs/ablation/$t.txt --conds V --seeds 0 1 2 --cfg $g >> logs/gen_abl_cfg3_$m.log 2>&1
      echo "$m ${t}_cfg$g $(ls data/outputs/${m}_${t}_cfg$g/s0 | wc -l)"
    done
  done
done
