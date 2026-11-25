#!/bin/bash
# Build + camera search for several sets in one GPU job (the visibility rasterizer needs CUDA):
#   scripts/sbatch_here.sh scripts/build_cams_multi.sbatch <list file>     (lines: <tag>|<build command>)
# Afterwards per set:  scripts/sbatch_here.sh scripts/exp_run.sbatch <tag> "<build command>" resume
#SBATCH --job-name=cs_buildcams
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=logs/buildcams_%j.out
set -o pipefail
LIST=$1
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
git log -1 --oneline
PY=$CS_ENVS/cs-trellis/bin/python
while IFS='|' read -r TAG BUILD; do
  [ -z "$TAG" ] && continue
  START=$(date +%s)
  echo "=== BUILD ($TAG) === $BUILD"
  rm -rf data/built/$TAG data/renders/$TAG
  $PY $BUILD 2>&1 | grep -v "^partnet_[0-9]* PASS"
  if [ ! -s configs/subsets/$TAG.txt ]; then echo "$TAG: empty set"; continue; fi
  echo "=== CAMERAS ($TAG) ==="
  $PY scripts/m5_cameras.py --ids configs/subsets/$TAG.txt --built data/built/$TAG --renders data/renders/$TAG --fig docs/m5_V_vs_O_$TAG.png
  echo "$TAG SECONDS=$(( $(date +%s) - START ))"
done < "$LIST"
echo BUILD_CAMS_MULTI_DONE
