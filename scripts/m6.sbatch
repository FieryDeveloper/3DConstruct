#!/bin/bash
#SBATCH --job-name=cs_m6
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:3
#SBATCH --cpus-per-task=24
#SBATCH --mem=128G
#SBATCH --time=06:00:00
#SBATCH --output=/common/guam/cs_logs/m6_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
cd $CS_ROOT
START=$(date +%s)
IFS=, read -ra GPUS <<< "$CUDA_VISIBLE_DEVICES"
echo "GPUs: ${GPUS[*]}; inputs: $(ls data/renders/pilot_chair_5leg/_flat/*.png | wc -l) renders"
CUDA_VISIBLE_DEVICES=${GPUS[0]} $CS_ENVS/cs-triposr/bin/python scripts/m6_generate.py --model triposr > logs/m6_gen_triposr.log 2>&1 &
P1=$!
CUDA_VISIBLE_DEVICES=${GPUS[1]} $CS_ENVS/cs-trellis/bin/python scripts/m6_generate.py --model trellis > logs/m6_gen_trellis.log 2>&1 &
P2=$!
CUDA_VISIBLE_DEVICES=${GPUS[2]} $CS_ENVS/cs-hunyuan/bin/python scripts/m6_generate.py --model hunyuan > logs/m6_gen_hunyuan.log 2>&1 &
P3=$!
FAIL=0
for p in $P1 $P2 $P3; do wait $p || FAIL=1; done
for m in triposr trellis hunyuan; do echo "--- $m"; grep -v "it/s\]\|Warn\|warn" logs/m6_gen_$m.log | tail -3; done
echo "GEN_SECONDS=$(( $(date +%s) - START )) FAIL=$FAIL"
$CS_ENVS/cs-trellis/bin/python -m pip -q install matplotlib
$CS_ENVS/cs-trellis/bin/python scripts/m6_eval.py 2>&1 | grep -v "^  [0-9]"
mkdir -p /common/guam/cs_logs/m6_figs && cp docs/m4_contact_sheet.png docs/m5_V_vs_O.png docs/m6_pdr.png /common/guam/cs_logs/m6_figs/
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
