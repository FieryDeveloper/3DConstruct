#!/bin/bash
# CPU pre-flight for wave 4 (no GPU): (1) build every dose-response set under a *_chk tag and compare object ids and
# per-object edit parameters with the base set; (2) evaluate a synthetic two-view tag (M := copy of V, N := copy of O)
# with m6_eval + score_region to prove the M/N condition handling end to end.
#   scripts/sbatch_here.sh -p small scripts/preflight_wave4.sbatch
#SBATCH --job-name=cs_preflight
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=03:00:00
#SBATCH --output=logs/preflight_%j.out
set -o pipefail
source "$SLURM_SUBMIT_DIR/env/common.sh"
cd $CS_ROOT
git log -1 --oneline
PY=$CS_ENVS/cs-trellis/bin/python
echo "=== (1) dose builds ==="
FAILS=0
while IFS='|' read -r TAG BUILD; do
  [ -z "$TAG" ] && continue
  CHK=${TAG}_chk
  CMD=${BUILD/--tag $TAG/--tag $CHK}
  BASE=$(echo "$BUILD" | grep -o -- "--only configs/subsets/[a-z_0-9]*.txt" | awk '{print $2}')
  echo "--- $CHK (base $BASE)"
  if ! $PY $CMD 2>&1 | grep -v " PASS "; then echo "$CHK: BUILD COMMAND FAILED"; FAILS=$((FAILS+1)); continue; fi
  $PY scripts/preflight_compare.py "$CHK" "$BASE"
  rm -rf data/built/$CHK configs/subsets/$CHK.txt
done < configs/sets/dose.txt
echo "dose build failures: $FAILS"

echo "=== (2) synthetic two-view tag ==="
T=mvtest; S=chair_3leg
rm -rf data/outputs/trellis_$T; mkdir -p data/outputs/trellis_$T/s0
for oid in $(head -2 configs/subsets/$S.txt); do
  for c in V O C; do ln -sfn $(realpath data/outputs/trellis_$S/s0/${oid}_$c.glb) data/outputs/trellis_$T/s0/${oid}_$c.glb; done
  ln -sfn $(realpath data/outputs/trellis_$S/s0/${oid}_V.glb) data/outputs/trellis_$T/s0/${oid}_M.glb
  ln -sfn $(realpath data/outputs/trellis_$S/s0/${oid}_O.glb) data/outputs/trellis_$T/s0/${oid}_N.glb
done
echo "synthetic outputs: $(ls data/outputs/trellis_$T/s0 | wc -l)"
$PY scripts/m6_eval.py --tag $T --built data/built/$S --workers 10 2>&1 | grep -E "evaluating|^trellis|errors:|wrote|Traceback|Error"
$PY scripts/preflight_compare.py --mvtest m6
$PY scripts/score_region.py --tag $T --built data/built/$S --workers 10 2>&1 | tail -3
$PY scripts/preflight_compare.py --mvtest region2
rm -rf data/outputs/trellis_$T data/outputs/*_mvtest.json docs/m6_mvtest.png
echo PREFLIGHT_DONE
