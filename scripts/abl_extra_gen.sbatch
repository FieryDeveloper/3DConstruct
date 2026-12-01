#!/bin/bash
# Ablations (1 GPU): guidance 2.5 / 7.5 (fills the 1-5-10 curve), and input resolution 128 / 64 px for all 3 models.
#SBATCH -J cs-abl-extra-gen
#SBATCH --gres=gpu:1
#SBATCH -c 12
#SBATCH --mem=64G
#SBATCH -t 10:00:00
#SBATCH -o logs/abl_extra_gen_%j.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
for m in triposr hunyuan trellis; do
  for d in data/renders/*_res128 data/renders/*_res64; do
    t=$(basename $d)
    $CS_ENVS/cs-$m/bin/python scripts/m6_generate.py --model $m --tag $t --renders $d/_flat --seeds 0 >> logs/gen_abl_res_$m.log 2>&1
    echo "$m $t $(ls data/outputs/${m}_$t/s0 | wc -l)"
  done
done
for m in hunyuan trellis; do
  for t in fiveleg_b bottle_2neck shortleg faucet_2spout; do
    for g in 2.5 7.5; do
      tg=${t}_cfg${g/./p}
      $CS_ENVS/cs-$m/bin/python scripts/m6_generate.py --model $m --tag $tg --renders data/renders/$t/_flat \
        --ids configs/ablation/$t.txt --conds V P --seeds 0 --cfg $g >> logs/gen_abl_cfg_$m.log 2>&1
      echo "$m $tg $(ls data/outputs/${m}_$tg/s0 | wc -l)"
    done
  done
done
