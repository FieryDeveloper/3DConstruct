#!/bin/bash
# Build the three model environments (CPU job):  scripts/sbatch_here.sh -p batch scripts/install_all.sbatch [triposr hunyuan trellis]
#SBATCH --job-name=cs_install
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --output=logs/install_%j.out
cd "$SLURM_SUBMIT_DIR"
source env/common.sh
export MAX_JOBS=16
for m in ${@:-triposr hunyuan trellis}; do
  echo "=== $m  $(date)"
  bash baselines/$m/install.sh > logs/install_$m.log 2>&1
  echo "$m rc=$?"; tail -4 logs/install_$m.log
done
echo INSTALL_ALL_DONE
