#!/bin/bash
#SBATCH --job-name=cs_m45
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=/common/guam/cs_logs/m45_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
export PATH=$CS_ENVS/cs-trellis/bin:$PATH
cd $CS_ROOT
START=$(date +%s)
echo "=== UNIT TESTS (pdr, grammar whitelist) ==="
python -m pytest -q -s tests/test_pdr.py
python -c "
from src.grammar.propose import accept
accept({'category':'Chair','target_part_role':'leg','operation':'duplicate_part','params':{}})
for bad in [{'category':'Chair','target_part_role':'leg','operation':'exec','params':{}},
            {'category':'Chair','target_part_role':'leg','operation':'duplicate_part','code':'rm -rf /'}]:
    try: accept(bad); raise SystemExit('whitelist FAILED to reject ' + str(bad))
    except ValueError as e: print('rejected:', e)
print('whitelist OK')"
echo "=== M4 BUILD ==="
python scripts/m4_build.py --n 20
echo "M4_SECONDS=$(( $(date +%s) - START ))"
echo "=== M5 CAMERAS ==="
python scripts/m5_cameras.py
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
