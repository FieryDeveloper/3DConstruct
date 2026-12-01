#!/bin/bash
# Generic experiment pipeline for one built set:  sbatch exp_run.sbatch <tag> "<build command>" [resume]
#   build -> camera search (V/P/O + canonical control C) -> 3 models x 3 seeds on 2 GPUs -> evaluation.
#   "resume": keep the existing build/renders/outputs and only generate what is missing, then re-evaluate.
#SBATCH --job-name=cs_exp
#SBATCH --gres=gpu:2
#SBATCH --cpus-per-task=24
#SBATCH --mem=128G
#SBATCH --time=10:00:00
#SBATCH --output=logs/exp_%j.out
#SBATCH --requeue
set -eo pipefail
TAG=$1
BUILD=$2
RESUME=${3:-}
source "$SLURM_SUBMIT_DIR/env/common.sh"  # submit from the repo root (scripts/sbatch_here.sh)
# shared nodes sometimes hand out a GPU that a stray process still occupies (1 Dec: 77 GB used at start -> OOM at
# model load): requeue the job on another node instead of failing
gpu_check() {
  local used; used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | sort -n | tail -1 || true)
  echo "GPU memory in use at start: ${used:-unknown} MiB on $(hostname -s)"
  if [ -n "$used" ] && [ "$used" -gt 20000 ] 2>/dev/null; then
    echo "GPU already occupied; requeueing elsewhere"
    scontrol update JobId=$SLURM_JOB_ID ExcNodeList=$(hostname -s) 2>/dev/null || true
    scontrol requeue $SLURM_JOB_ID || exit 1
    sleep 30; exit 0
  fi
}
cd $CS_ROOT
gpu_check
if [ -f /common/guam/cs_stage/local.bundle ]; then
  git fetch -q /common/guam/cs_stage/local.bundle main:refs/remotes/local/main
  git merge -q --ff-only refs/remotes/local/main
fi
git log -1 --oneline
echo "TAG=$TAG BUILD=$BUILD"
PY=$CS_ENVS/cs-trellis/bin/python
START=$(date +%s)

nthreads() { ps -u $USER -L --no-headers | wc -l; }
if [ -z "$RESUME" ]; then
  echo "=== BUILD ($TAG) ==="
  rm -rf data/built/$TAG data/renders/$TAG
  # no eval: it would brace-expand JSON --params like {"factor":[1,1,0.65]} into separate words
  $PY $BUILD
  echo "BUILD_SECONDS=$(( $(date +%s) - START ))"

  echo "=== CAMERAS ($TAG) ==="
  $PY scripts/m5_cameras.py --ids configs/subsets/$TAG.txt --built data/built/$TAG --renders data/renders/$TAG --fig docs/m5_V_vs_O_$TAG.png
  echo "CAMERA_SECONDS=$(( $(date +%s) - START ))"
  rm -rf data/outputs/*_$TAG logs/gen_${TAG}_*.log
else
  echo "=== RESUME ($TAG): keeping data/built, data/renders and existing outputs ==="
fi
if [ ! -s configs/subsets/$TAG.txt ]; then echo "empty set; nothing to generate"; exit 0; fi

echo "=== GENERATION ($TAG) ==="
R=data/renders/$TAG/_flat
mkdir -p logs
echo "threads in use before generation: $(nthreads) (ulimit -u $(ulimit -u); nproc=$(nproc))"
# per-user process+thread cap on gpu1 is 256: log the peak so exhaustion can be diagnosed
( PEAK=0; while true; do n=$(nthreads); [ "$n" -gt "$PEAK" ] && PEAK=$n && echo "thread peak $PEAK at $(date +%T)"; sleep 30; done ) &
MON=$!
IFS=, read -ra GPUS <<< "$CUDA_VISIBLE_DEVICES"
gen() {  # gen <model> <env> <gpu>: m6_generate skips outputs that already exist, so a retry just continues
  local m=$1 env=$2 gpu=$3 n
  for n in 1 2 3; do
    if CUDA_VISIBLE_DEVICES=$gpu $CS_ENVS/$env/bin/python scripts/m6_generate.py --model $m --tag $TAG --renders $R >> logs/gen_${TAG}_$m.log 2>&1; then return 0; fi
    echo "$m: attempt $n failed (threads now $(nthreads)); retrying in 120 s"; sleep 120
  done
  return 1
}
# TripoSR takes ~1 s/object, so it shares a GPU with TRELLIS (sequential); Hunyuan gets the other one
(gen triposr cs-triposr ${GPUS[0]} && gen trellis cs-trellis ${GPUS[0]}) &
P1=$!
gen hunyuan cs-hunyuan ${GPUS[1]} &
P3=$!
FAIL=0
for p in $P1 $P3; do wait $p || FAIL=1; done
kill $MON 2>/dev/null || true
for m in triposr trellis hunyuan; do echo "--- $m"; grep -v "it/s\]\|Warn\|warn" logs/gen_${TAG}_$m.log | tail -3; done
echo "GEN_SECONDS=$(( $(date +%s) - START )) FAIL=$FAIL"

echo "=== EVAL ($TAG) ==="
$PY scripts/m6_eval.py --tag $TAG --built data/built/$TAG 2>&1 | grep -v "^  [0-9]"
F=${CS_STAGE:-$CS_ROOT/stage}/${TAG}_figs
mkdir -p $F || exit 0   # staging copy is a convenience; never fail the job over it
cp docs/m5_V_vs_O_$TAG.png docs/m6_$TAG.png data/outputs/m6_summary_$TAG.json data/renders/$TAG/_camera_table.json $F/ 2>/dev/null || true
cp docs/m6_${TAG}_dose.png $F/ 2>/dev/null || true
# a few V / O / C renders and seed-0 outputs for viewing
mkdir -p $F/samples
for oid in $(head -4 configs/subsets/$TAG.txt); do
  for c in V O C; do cp data/renders/$TAG/_flat/${oid}_$c.png $F/samples/ 2>/dev/null || true; done
  for m in trellis hunyuan; do cp data/outputs/${m}_$TAG/s0/${oid}_V.glb $F/samples/${m}_${oid}_V.glb 2>/dev/null || true; cp data/outputs/${m}_$TAG/s0/${oid}_O.glb $F/samples/${m}_${oid}_O.glb 2>/dev/null || true; done
done
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
