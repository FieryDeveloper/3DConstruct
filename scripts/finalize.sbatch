#!/bin/bash
#SBATCH --job-name=cs_commit
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:0
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:10:00
#SBATCH --output=/common/guam/cs_logs/commit_%j.out
set -e
source /playpen/guam/countershape/env/common.sh
rsync -a /common/guam/cs_stage/overlay/ $CS_ROOT/
cd $CS_ROOT
cat >> docs/compute_log.md <<'LOG'
| 2026-09-29 | env | 23620 | CPU only (16 cores) | 5 min 29 s | 0 | cs-trellis build |
| 2026-09-29 | M1 | 23621 | 1x RTX 6000 Ada | 12 min 54 s | 0.22 | TripoSR gso_val50 + metrics + align test |
| 2026-09-29 | M2 | 23623 | 1x RTX 6000 Ada | 36 min 52 s | 0.61 | TRELLIS gso_val50 (glb + raw) |
| 2026-09-29 | M3 | 23631 | 1x RTX 6000 Ada | 28 min 39 s | 0.48 | Blender harness 512 px + TRELLIS |
| 2026-09-29 | M3b | 23638 | 1x RTX 6000 Ada | 28 min 30 s | 0.48 | Blender harness 1024 px + TRELLIS |
| 2026-09-29 | M4 | 23634 | 1x RTX 6000 Ada | 3 min 9 s | 0.05 | 20 pilot chairs built + contact sheet |
| 2026-09-29 | M5 | 23639 | 1x RTX 6000 Ada | 2 min 3 s | 0.03 | camera search + V/P/O/C renders |
| 2026-09-29 | M6 | 23641 | 3x RTX 6000 Ada | 1 h 10 min 45 s | 3.54 | TripoSR + TRELLIS generation + eval |
| 2026-09-29 | M6b | 23648 | 1x RTX 6000 Ada | 1 h 24 min 29 s | 1.41 | Hunyuan3D-2mini generation + eval (all 3 models) |
LOG
git add -A
git commit -q -m "M1-M6: metrics, TRELLIS/Hunyuan envs, Blender harness, pilot 5-leg chairs, camera search, first PDR result

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git log --oneline | head -3
git show --stat HEAD | tail -5
