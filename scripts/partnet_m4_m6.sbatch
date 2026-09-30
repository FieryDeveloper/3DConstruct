#!/bin/bash
# M4 -> M6 on real PartNet chairs (same code as the pilot; only the object source changes).
#SBATCH --job-name=cs_partnet_m46
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:3
#SBATCH --cpus-per-task=24
#SBATCH --mem=128G
#SBATCH --time=08:00:00
#SBATCH --output=/common/guam/cs_logs/partnet_m46_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
cd $CS_ROOT
# code arrives as a git bundle from the local clone (the server has no GitHub credentials)
if [ -f /common/guam/cs_stage/local.bundle ]; then
  git fetch -q /common/guam/cs_stage/local.bundle main:refs/remotes/local/main
  git merge -q --ff-only refs/remotes/local/main
fi
git log --oneline | head -1
PY=$CS_ENVS/cs-trellis/bin/python
START=$(date +%s)

echo "=== M4 (PartNet) ==="
$PY scripts/m4_build.py --source partnet --n 20
echo "M4_SECONDS=$(( $(date +%s) - START ))"

echo "=== M5 (PartNet) ==="
rm -rf data/renders/partnet_chair_5leg
$PY scripts/m5_cameras.py --ids configs/subsets/partnet_chairs_m4.txt --built data/built/partnet_chair_5leg \
    --renders data/renders/partnet_chair_5leg --fig docs/m5_V_vs_O_partnet.png
echo "M5_SECONDS=$(( $(date +%s) - START ))"

echo "=== M6 generation (PartNet) ==="
R=data/renders/partnet_chair_5leg/_flat
IFS=, read -ra GPUS <<< "$CUDA_VISIBLE_DEVICES"
CUDA_VISIBLE_DEVICES=${GPUS[0]} $CS_ENVS/cs-triposr/bin/python scripts/m6_generate.py --model triposr --tag partnet --renders $R > logs/partnet_gen_triposr.log 2>&1 &
P1=$!
CUDA_VISIBLE_DEVICES=${GPUS[1]} $CS_ENVS/cs-trellis/bin/python scripts/m6_generate.py --model trellis --tag partnet --renders $R > logs/partnet_gen_trellis.log 2>&1 &
P2=$!
CUDA_VISIBLE_DEVICES=${GPUS[2]} $CS_ENVS/cs-hunyuan/bin/python scripts/m6_generate.py --model hunyuan --tag partnet --renders $R > logs/partnet_gen_hunyuan.log 2>&1 &
P3=$!
FAIL=0
for p in $P1 $P2 $P3; do wait $p || FAIL=1; done
for m in triposr trellis hunyuan; do echo "--- $m"; grep -v "it/s\]\|Warn\|warn" logs/partnet_gen_$m.log | tail -3; done
echo "GEN_SECONDS=$(( $(date +%s) - START )) FAIL=$FAIL"

echo "=== M6 eval (PartNet) ==="
$PY scripts/m6_eval.py --tag partnet 2>&1 | grep -v "^  [0-9]"
mkdir -p /common/guam/cs_logs/partnet_figs
cp docs/m4_contact_sheet_partnet.png docs/m5_V_vs_O_partnet.png docs/m6_pdr_partnet.png /common/guam/cs_logs/partnet_figs/
cp data/outputs/m6_summary_partnet.json /common/guam/cs_logs/partnet_figs/
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
