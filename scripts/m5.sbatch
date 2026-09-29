#!/bin/bash
#SBATCH --job-name=cs_m5
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=/common/guam/cs_logs/m5_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
export PATH=$CS_ENVS/cs-trellis/bin:$PATH
cd $CS_ROOT
START=$(date +%s)
python -m pytest -q -s tests/test_visibility.py
rm -rf data/renders/pilot_chair_5leg
python scripts/m5_cameras.py
mkdir -p /common/guam/cs_logs/m6_figs && cp docs/m4_contact_sheet.png docs/m5_V_vs_O.png /common/guam/cs_logs/m6_figs/
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
