#!/bin/bash
#SBATCH --job-name=cs_inst_hy
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:0
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --output=/common/guam/cs_logs/install_hunyuan_%j.out

bash /playpen/guam/countershape/baselines/hunyuan/install.sh > /playpen/guam/countershape/logs/install_hunyuan.log 2>&1
RC=$?
tail -25 /playpen/guam/countershape/logs/install_hunyuan.log
echo RC=$RC
exit $RC
