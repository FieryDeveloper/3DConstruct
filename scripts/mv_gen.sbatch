#!/bin/bash
# Multi-view conditioning (TRELLIS run_multi_image), one existing set per array task:
#   scripts/sbatch_here.sh -a 0-N scripts/mv_gen.sbatch configs/sets/mv_sets.txt     (lines: <set>[ <built dir>])
# Writes data/outputs/trellis_<set>_mv/s<seed>/<oid>_{M,N}.glb  (M = V+P renders, N = V+O renders), links the
# single-view V/O/C outputs of trellis_<set> beside them, then scores the whole <set>_mv tag (m6_eval + region v2).
#SBATCH --job-name=cs_mv
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=96G
#SBATCH --time=06:00:00
#SBATCH --output=logs/mv_%A_%a.out
#SBATCH --requeue
set -o pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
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
git log -1 --oneline
gpu_check
read -r SET BUILT < <(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" $1)
BUILT=${BUILT:-data/built/$SET}
TAG=${SET}_mv
R=data/renders/$SET/_flat
echo "SET=$SET TAG=$TAG BUILT=$BUILT"
START=$(date +%s)
for n in 1 2 3; do
  $CS_ENVS/cs-trellis/bin/python scripts/m6_generate.py --model trellis --tag $TAG --renders $R --mv M=V+P N=V+O \
      >> logs/gen_${TAG}_trellis.log 2>&1 && break
  echo "attempt $n failed; retrying in 120 s"; sleep 120
done
N=$(grep -o "trellis s[0-9] [A-Za-z0-9_]*_[MN] (" logs/gen_${TAG}_trellis.log | wc -l); echo "generated $N (log lines; progress bars share lines, so this undercounts)"; tail -2 logs/gen_${TAG}_trellis.log
if [ "$N" -eq 0 ] && ! grep -q "GENERATION_DONE" logs/gen_${TAG}_trellis.log; then echo "no outputs generated; not evaluating"; exit 1; fi
echo "GEN_SECONDS=$(( $(date +%s) - START ))"
# single-view references for the same objects and seeds (paired comparison within one tag)
for s in data/outputs/trellis_$SET/s*; do
  d=data/outputs/trellis_$TAG/$(basename $s); mkdir -p $d
  for f in $s/*_[VOC].glb; do ln -sfn $(realpath $f) $d/$(basename $f); done
done
echo "=== EVAL ($TAG) ==="
$CS_ENVS/cs-trellis/bin/python scripts/m6_eval.py --tag $TAG --built $BUILT --workers 16 2>&1 | tail -30
$CS_ENVS/cs-trellis/bin/python scripts/score_region.py --tag $TAG --built $BUILT --workers 16 2>&1 | tail -5
echo "MV_DONE $SET $(( $(date +%s) - START ))s"
