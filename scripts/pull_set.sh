#!/bin/bash
# Pull one scored set from the sycamore mirror into results/<tag>/ (summaries, rows, figures, contact sheet, camera table).
#   scripts/pull_set.sh <tag> [<tag> ...]        e.g. scripts/pull_set.sh shortleg_b_mv chair_fatleg_m13
# Run from the local repo root. Large per-mesh outputs stay on the cluster.
set -eo pipefail
REMOTE=syc; ROOT=/work/users/g/u/guam/countershape
for TAG in "$@"; do
  BASE=${TAG%_mv}
  mkdir -p results/$TAG results/rows results/region2
  ssh -o BatchMode=yes $REMOTE "cd $ROOT && tar chzf - \
      data/outputs/m6_summary_$TAG.json data/outputs/m6_rows_$TAG.json \
      data/outputs/region2_summary_$TAG.json data/outputs/region2_rows_$TAG.json \
      docs/m6_$TAG.png docs/contact_$TAG.png docs/m5_V_vs_O_$TAG.png data/renders/$TAG/_camera_table.json 2>/dev/null" \
    | tar xzf - -C "$TMPDIR" 2>/dev/null || true
  S=$TMPDIR/data/outputs; D=$TMPDIR/docs
  cp -f $S/m6_summary_$TAG.json results/$TAG/ 2>/dev/null || echo "$TAG: no m6 summary yet"
  cp -f $S/m6_rows_$TAG.json results/rows/ 2>/dev/null || true
  cp -f $S/region2_summary_$TAG.json results/region2/ 2>/dev/null || echo "$TAG: no region2 summary yet"
  cp -f $S/region2_rows_$TAG.json results/rows/ 2>/dev/null || true
  cp -f $D/m6_$TAG.png $D/contact_$TAG.png $D/m5_V_vs_O_$TAG.png results/$TAG/ 2>/dev/null || true
  cp -f $TMPDIR/data/renders/$TAG/_camera_table.json results/$TAG/ 2>/dev/null || true
  rm -rf $TMPDIR/data $TMPDIR/docs
  echo "$TAG: $(ls results/$TAG | tr '\n' ' ')"
done
