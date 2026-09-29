#!/bin/bash
#SBATCH --job-name=cs_inst_tsr
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:0
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=04:00:00
#SBATCH --output=/common/guam/cs_logs/install_tsr_%j.out
set -o pipefail

bash /playpen/guam/countershape/baselines/triposr/install.sh 2>&1 | tail -40
