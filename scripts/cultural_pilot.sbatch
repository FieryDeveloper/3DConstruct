#!/bin/bash
# Cultural-bias pilot: 9 culturally specific objects -> TRELLIS image-to-3D (3 seeds) -> comparison sheets.
#SBATCH --job-name=cs_cultural
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --output=/common/guam/cs_logs/cultural_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
cd $CS_ROOT
if [ -f /common/guam/cs_stage/local.bundle ]; then
  git fetch -q /common/guam/cs_stage/local.bundle main:refs/remotes/local/main
  git merge -q --ff-only refs/remotes/local/main
fi
git log --oneline | head -1
START=$(date +%s)
$CS_ENVS/cs-trellis/bin/python scripts/cultural_pilot.py --seeds 0 1 2 2>&1 | grep -v "it/s\]\|Warn\|warn"
mkdir -p /common/guam/cs_logs/cultural_figs
cp -r docs/cultural_pilot docs/cultural_pilot_sheet.png data/outputs/cultural_pilot/summary.json /common/guam/cs_logs/cultural_figs/
cp data/outputs/cultural_pilot/*_s0.glb /common/guam/cs_logs/cultural_figs/
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
