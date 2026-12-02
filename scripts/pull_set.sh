#!/bin/bash
# Pull one scored set from the sycamore mirror into results/<tag>/ (summaries, rows, figures, contact sheet, camera table).
#   scripts/pull_set.sh <tag> [<tag> ...]        e.g. scripts/pull_set.sh shortleg_b_mv chair_fatleg_m13
# Run from the local repo root. Large per-mesh outputs stay on the cluster. The transfer lists only files that exist
# and retries, and stages through mktemp -d (TMPDIR was empty in some runs, which broke the transfer). Do not add 2>/dev/null to the ssh step: under Git Bash that makes it return non-zero and every retry fails.
set -o pipefail
REMOTE=syc; ROOT=/work/users/g/u/guam/countershape
WORK=$(mktemp -d)   # not $TMPDIR: it is not always exported to this script
for TAG in "$@"; do
  mkdir -p results/$TAG results/rows results/region2
  WANT="data/outputs/m6_summary_$TAG.json data/outputs/m6_rows_$TAG.json data/outputs/region2_summary_$TAG.json \
        data/outputs/region2_rows_$TAG.json docs/m6_$TAG.png docs/contact_$TAG.png docs/m5_V_vs_O_$TAG.png \
        data/renders/$TAG/_camera_table.json"
  OK=0
  for attempt in 1 2 3; do
    ssh -o BatchMode=yes $REMOTE "cd $ROOT && ls $WANT | tar chzf - -T -" 2> >(grep -v -e "^|" -e "cannot access" >&2) > "$WORK/pull_$TAG.tgz" \
      && [ -s "$WORK/pull_$TAG.tgz" ] && tar xzf "$WORK/pull_$TAG.tgz" -C "$WORK" && OK=1 && break
    echo "$TAG: transfer attempt $attempt failed; retrying in 5 s"; sleep 5
  done
  rm -f "$WORK/pull_$TAG.tgz"
  if [ $OK -eq 0 ]; then echo "$TAG: transfer failed"; continue; fi
  S=$WORK/data/outputs; D=$WORK/docs
  [ -f $S/m6_summary_$TAG.json ] && cp -f $S/m6_summary_$TAG.json results/$TAG/ || echo "$TAG: no m6 summary yet"
  [ -f $S/m6_rows_$TAG.json ] && cp -f $S/m6_rows_$TAG.json results/rows/
  [ -f $S/region2_summary_$TAG.json ] && cp -f $S/region2_summary_$TAG.json results/region2/ || echo "$TAG: no region2 summary yet"
  [ -f $S/region2_rows_$TAG.json ] && cp -f $S/region2_rows_$TAG.json results/rows/
  for f in $D/m6_$TAG.png $D/contact_$TAG.png $D/m5_V_vs_O_$TAG.png $WORK/data/renders/$TAG/_camera_table.json; do
    [ -f "$f" ] && cp -f "$f" results/$TAG/
  done
  rm -rf $WORK/data $WORK/docs
  echo "$TAG: $(ls results/$TAG | tr '\n' ' ')"
done
