#!/bin/bash
# Removal control, step 2 (after canon_o_render.sbatch): generate from the typical object seen from the O camera, 8 sets, 3 models (2 GPUs).
#SBATCH -J cs-canon-o-gen
#SBATCH --gres=gpu:2
#SBATCH -c 24
#SBATCH --mem=128G
#SBATCH -t 6:00:00
#SBATCH -o logs/canon_o_gen_%j.out
set -eo pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
SETS="chair_3leg table_3leg onearm onearm_b shortleg shortleg_b table_shortleg mug_nohandle"
IFS=, read -ra GPUS <<< "$CUDA_VISIBLE_DEVICES"
gen() {  # gen <model> <env> <gpu>: all sets in turn; m6_generate skips existing outputs
  for t in $SETS; do
    CUDA_VISIBLE_DEVICES=$3 $CS_ENVS/$2/bin/python scripts/m6_generate.py --model $1 --tag ${t}_co \
      --renders data/renders/${t}_co/_flat >> logs/gen_canon_o_$1.log 2>&1
  done
}
(gen triposr cs-triposr ${GPUS[0]} && gen trellis cs-trellis ${GPUS[0]}) &
P1=$!
gen hunyuan cs-hunyuan ${GPUS[1]} &
P2=$!
wait $P1 && wait $P2
for t in $SETS; do echo "$t: $(ls data/outputs/*_${t}_co/s*/*.glb 2>/dev/null | wc -l) meshes"; done
