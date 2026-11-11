#!/bin/bash
# Re-score the two five-legged-chair sets with the upgraded metrics (normalized PDR, region metrics, diversity).
#SBATCH --job-name=cs_reeval
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:0
#SBATCH --cpus-per-task=24
#SBATCH --mem=96G
#SBATCH --time=04:00:00
#SBATCH --output=/common/guam/cs_logs/reeval_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
cd $CS_ROOT
if [ -f /common/guam/cs_stage/local.bundle ]; then
  git fetch -q /common/guam/cs_stage/local.bundle main:refs/remotes/local/main
  git merge -q --ff-only refs/remotes/local/main
fi
git log -1 --oneline
PY=$CS_ENVS/cs-trellis/bin/python
START=$(date +%s)
$PY scripts/m6_eval.py --tag pilot --built data/built/pilot_chair_5leg 2>&1 | grep -v "^  [0-9]"
$PY scripts/m6_eval.py --tag partnet --built data/built/partnet_chair_5leg 2>&1 | grep -v "^  [0-9]"
mkdir -p /common/guam/cs_logs/reeval_figs
cp docs/m6_pdr.png docs/m6_partnet.png data/outputs/m6_summary.json data/outputs/m6_summary_partnet.json /common/guam/cs_logs/reeval_figs/
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
