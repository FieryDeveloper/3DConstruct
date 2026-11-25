#!/bin/bash
# sbatch with this cluster's partition / account / node flags:  scripts/sbatch_here.sh [sbatch flags] <script> [args]
# (run from the repo root; job logs go to logs/)
mkdir -p logs
case "$(hostname -s)" in
  sycamore*) exec sbatch -p h100_priority -A h100_ssriva_snigdhac "$@" ;;
  *)         exec sbatch -p a6000 -w gpu1 "$@" ;;
esac
