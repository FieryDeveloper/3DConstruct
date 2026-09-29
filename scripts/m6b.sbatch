#!/bin/bash
#SBATCH --job-name=cs_m6b
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=24
#SBATCH --mem=96G
#SBATCH --time=04:00:00
#SBATCH --output=/common/guam/cs_logs/m6b_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
cd $CS_ROOT
START=$(date +%s)
bash baselines/hunyuan/install.sh > logs/install_hunyuan2.log 2>&1 || { tail -20 logs/install_hunyuan2.log; exit 1; }
grep "hy3dgen OK" logs/install_hunyuan2.log
$CS_ENVS/cs-hunyuan/bin/python scripts/m6_generate.py --model hunyuan > logs/m6_gen_hunyuan.log 2>&1 || { grep -v "it/s" logs/m6_gen_hunyuan.log | tail -30; exit 1; }
grep -v "it/s\]" logs/m6_gen_hunyuan.log | tail -3
echo "GEN_SECONDS=$(( $(date +%s) - START ))"
$CS_ENVS/cs-trellis/bin/python scripts/m6_eval.py 2>&1 | grep -v "^  [0-9]"
mkdir -p /common/guam/cs_logs/m6_figs && cp docs/m6_pdr.png /common/guam/cs_logs/m6_figs/
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
