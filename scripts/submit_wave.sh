#!/bin/bash
# Submit exp_run (generation + scoring) for every set in a list file (lines: <tag>|<build command>):
#   scripts/submit_wave.sh configs/sets/wave3_ready.txt resume      # resume = keep the built set and renders
# Each job needs 2 GPUs; the account allows 3 at a time, so Slurm runs them one after another.
LIST=$1; MODE=${2:-resume}
while IFS='|' read -r TAG BUILD; do
  [ -z "$TAG" ] && continue
  if [ ! -s configs/subsets/$TAG.txt ]; then echo "$TAG: no built set, skipped"; continue; fi
  echo "$TAG=$(scripts/sbatch_here.sh --parsable scripts/exp_run.sbatch "$TAG" "$BUILD" $MODE)"
done < "$LIST"
