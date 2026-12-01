#!/bin/bash
# Full visibility sweep, step 2 (1 GPU): TripoSR on all 11 sets; Hunyuan + TRELLIS on the 7 extra sets (seed 0).
#SBATCH -J cs-abl-vis2-gen
#SBATCH --gres=gpu:1
#SBATCH -c 12
#SBATCH --mem=64G
#SBATCH -t 12:00:00
#SBATCH -o logs/abl_vis2_gen_%j.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
NEW="table_5leg faucet_2spout chair_fatleg mug_2handle table_3leg onearm table_shortleg"
for d in data/renders/*_vis[0-9][0-9][0-9]; do
  t=$(basename $d)
  $CS_ENVS/cs-triposr/bin/python scripts/m6_generate.py --model triposr --tag $t --renders $d/_flat >> logs/gen_abl_vis2_triposr.log 2>&1
done
for m in hunyuan trellis; do
  for s in $NEW; do
    for d in data/renders/${s}_vis[0-9][0-9][0-9]; do
      t=$(basename $d)
      $CS_ENVS/cs-$m/bin/python scripts/m6_generate.py --model $m --tag $t --renders $d/_flat --seeds 0 >> logs/gen_abl_vis2_$m.log 2>&1
      echo "$m $t $(ls data/outputs/${m}_$t/s0 | wc -l)"
    done
  done
done
