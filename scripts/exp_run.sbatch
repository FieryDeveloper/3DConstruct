#!/bin/bash
# Generic experiment pipeline for one built set:  sbatch exp_run.sbatch <tag> "<build command>"
#   build -> camera search (V/P/O + canonical control C) -> 3 models x 3 seeds on 3 GPUs -> evaluation.
#SBATCH --job-name=cs_exp
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=24
#SBATCH --mem=128G
#SBATCH --time=08:00:00
#SBATCH --output=/common/guam/cs_logs/exp_%j.out
set -eo pipefail
TAG=$1
BUILD=$2
source /playpen/guam/countershape/env/common.sh
cd $CS_ROOT
if [ -f /common/guam/cs_stage/local.bundle ]; then
  git fetch -q /common/guam/cs_stage/local.bundle main:refs/remotes/local/main
  git merge -q --ff-only refs/remotes/local/main
fi
git log -1 --oneline
echo "TAG=$TAG BUILD=$BUILD"
PY=$CS_ENVS/cs-trellis/bin/python
START=$(date +%s)

echo "=== BUILD ($TAG) ==="
rm -rf data/built/$TAG data/renders/$TAG
eval "$PY $BUILD"
echo "BUILD_SECONDS=$(( $(date +%s) - START ))"

echo "=== CAMERAS ($TAG) ==="
$PY scripts/m5_cameras.py --ids configs/subsets/$TAG.txt --built data/built/$TAG --renders data/renders/$TAG --fig docs/m5_V_vs_O_$TAG.png
echo "CAMERA_SECONDS=$(( $(date +%s) - START ))"

echo "=== GENERATION ($TAG) ==="
R=data/renders/$TAG/_flat
rm -rf data/outputs/*_$TAG
IFS=, read -ra GPUS <<< "$CUDA_VISIBLE_DEVICES"
# TripoSR takes ~1 s/object, so it shares a GPU with TRELLIS (sequential); Hunyuan gets the other one
(CUDA_VISIBLE_DEVICES=${GPUS[0]} $CS_ENVS/cs-triposr/bin/python scripts/m6_generate.py --model triposr --tag $TAG --renders $R > logs/gen_${TAG}_triposr.log 2>&1 &&
 CUDA_VISIBLE_DEVICES=${GPUS[0]} $CS_ENVS/cs-trellis/bin/python scripts/m6_generate.py --model trellis --tag $TAG --renders $R > logs/gen_${TAG}_trellis.log 2>&1) &
P1=$!
CUDA_VISIBLE_DEVICES=${GPUS[1]} $CS_ENVS/cs-hunyuan/bin/python scripts/m6_generate.py --model hunyuan --tag $TAG --renders $R > logs/gen_${TAG}_hunyuan.log 2>&1 &
P3=$!
FAIL=0
for p in $P1 $P3; do wait $p || FAIL=1; done
for m in triposr trellis hunyuan; do echo "--- $m"; grep -v "it/s\]\|Warn\|warn" logs/gen_${TAG}_$m.log | tail -3; done
echo "GEN_SECONDS=$(( $(date +%s) - START )) FAIL=$FAIL"

echo "=== EVAL ($TAG) ==="
$PY scripts/m6_eval.py --tag $TAG --built data/built/$TAG 2>&1 | grep -v "^  [0-9]"
F=/common/guam/cs_logs/${TAG}_figs
mkdir -p $F
cp docs/m5_V_vs_O_$TAG.png docs/m6_$TAG.png data/outputs/m6_summary_$TAG.json data/renders/$TAG/_camera_table.json $F/ 2>/dev/null || true
cp docs/m6_${TAG}_dose.png $F/ 2>/dev/null || true
# a few V / O / C renders and seed-0 outputs for viewing
mkdir -p $F/samples
for oid in $(head -4 configs/subsets/$TAG.txt); do
  for c in V O C; do cp data/renders/$TAG/_flat/${oid}_$c.png $F/samples/ 2>/dev/null || true; done
  for m in trellis hunyuan; do cp data/outputs/${m}_$TAG/s0/${oid}_V.glb $F/samples/${m}_${oid}_V.glb 2>/dev/null || true; cp data/outputs/${m}_$TAG/s0/${oid}_O.glb $F/samples/${m}_${oid}_O.glb 2>/dev/null || true; done
done
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
