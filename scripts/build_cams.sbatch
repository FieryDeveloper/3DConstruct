#!/bin/bash
# Build one set and run the camera search only (CPU), so the contact sheet / V-vs-O figure can be checked before
# generation:   scripts/sbatch_here.sh -p small scripts/build_cams.sbatch <tag> "<build command>"
# Afterwards:   scripts/sbatch_here.sh scripts/exp_run.sbatch <tag> "<same build command>" resume   (generation + scoring)
#SBATCH --job-name=cs_build
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=logs/build_%j.out
set -eo pipefail
TAG=$1
BUILD=$2
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
git log -1 --oneline
echo "TAG=$TAG BUILD=$BUILD"
PY=$CS_ENVS/cs-trellis/bin/python
START=$(date +%s)
echo "=== BUILD ($TAG) ==="
rm -rf data/built/$TAG data/renders/$TAG
$PY $BUILD
echo "BUILD_SECONDS=$(( $(date +%s) - START ))"
if [ ! -s configs/subsets/$TAG.txt ]; then echo "empty set"; exit 0; fi
echo "=== CAMERAS ($TAG) ==="
$PY scripts/m5_cameras.py --ids configs/subsets/$TAG.txt --built data/built/$TAG --renders data/renders/$TAG --fig docs/m5_V_vs_O_$TAG.png
echo "CAMERA_SECONDS=$(( $(date +%s) - START ))"
echo BUILD_CAMS_DONE
