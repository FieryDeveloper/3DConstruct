#!/bin/bash
#SBATCH --job-name=cs_partnet_dl
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:0
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=12:00:00
#SBATCH --output=/common/guam/cs_logs/partnet_dl_%j.out
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
export PATH=$CS_ENVS/cs-trellis/bin:$PATH
TOK=$(cat /playpen/guam/hf_cache/token)
code=$(curl -s -o /dev/null -w "%{http_code}" -r 0-99 -L -H "Authorization: Bearer $TOK" https://huggingface.co/datasets/ShapeNet/PartNet-archive/resolve/main/data_v0_chunk.zip)
echo "access check: HTTP $code"; [ "$code" = 206 ] || [ "$code" = 200 ] || { echo "NO ACCESS"; exit 1; }
echo "tools: $(which zip unzip 7z 7za 2>/dev/null | tr '\n' ' ')"
D=/playpen/guam/countershape/data/raw/partnet
mkdir -p $D && cd $D
df -h /playpen | tail -1
START=$(date +%s)
python - <<PY
from huggingface_hub import snapshot_download
snapshot_download("ShapeNet/PartNet-archive", repo_type="dataset", local_dir="$D/archive",
                  allow_patterns=["data_v0_chunk.*", "README.md"], max_workers=8)
PY
ls -la archive; du -sh archive
echo "DL_SECONDS=$(( $(date +%s) - START ))"
