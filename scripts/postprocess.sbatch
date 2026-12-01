#!/bin/bash
# CPU post-processing for one scored set: calibrated region score v2 (if not yet done) + contact sheet with both metrics.
#   scripts/sbatch_here.sh -p small --dependency=afterany:<gpu job> scripts/postprocess.sbatch <tag> [built dir]
#   scripts/sbatch_here.sh -p small -a 0-24 --dependency=aftercorr:<array> scripts/postprocess.sbatch @configs/sets/mv_sets.txt
#     (list form: line i+1 of the file is the set; tag = <set>_mv, built = data/built/<set>)
#SBATCH --job-name=cs_post
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=logs/post_%j.out
set -o pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
git log -1 --oneline
PY=$CS_ENVS/cs-trellis/bin/python
if [[ "$1" == @* ]]; then
  SET=$(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "${1#@}" | awk '{print $1}')
  TAG=${SET}_mv; BUILT=data/built/$SET; MODELS="trellis"
else
  TAG=$1; BUILT=${2:-data/built/$TAG}; MODELS="triposr trellis hunyuan"
fi
echo "TAG=$TAG BUILT=$BUILT"
if [ ! -s configs/subsets/${TAG%_mv}.txt ]; then echo "no subset for $TAG"; exit 1; fi
if ls data/outputs/*_$TAG/s0/*.glb >/dev/null 2>&1; then :; else echo "no outputs for $TAG; nothing to do"; exit 1; fi
if [ ! -s data/outputs/region2_summary_$TAG.json ]; then
  echo "=== region score v2 ($TAG) ==="
  $PY scripts/score_region.py --tag $TAG --built $BUILT --workers 16 2>&1 | tail -4
fi
if [ ! -s data/outputs/m6_summary_$TAG.json ]; then
  echo "=== m6_eval ($TAG) ==="
  $PY scripts/m6_eval.py --tag $TAG --built $BUILT --workers 16 2>&1 | grep -v "^  [0-9]" | tail -12
fi
echo "=== contact sheet ($TAG) ==="
$PY scripts/contact_sheet.py --tag $TAG --built $BUILT --models $MODELS 2>&1 | tail -5
F=${CS_STAGE:-$CS_ROOT/stage}/${TAG}_figs
mkdir -p $F && cp data/outputs/region2_summary_$TAG.json data/outputs/m6_summary_$TAG.json docs/m6_$TAG.png $F/ 2>/dev/null
echo "POST_DONE $TAG"
