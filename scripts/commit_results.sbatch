#!/bin/bash
#SBATCH --job-name=cs_commit
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:0
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:10:00
#SBATCH --output=/common/guam/cs_logs/commit_%j.out
set -e
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
cd $CS_ROOT
git add RESULTS.md results_figures scripts/commit_results.sbatch
git commit -q -m "Add plain-language RESULTS.md for the pilot (M0-M6) with figures

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git log --oneline | head -3
md5sum RESULTS.md
