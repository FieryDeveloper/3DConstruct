#!/bin/bash
#SBATCH --job-name=cs_partnet_x
#SBATCH --partition=a6000
#SBATCH --nodelist=gpu1
#SBATCH --gres=gpu:0
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --time=08:00:00
#SBATCH --output=/common/guam/cs_logs/partnet_extract_%j.out
set -eo pipefail
D=/playpen/guam/countershape/data/raw/partnet
cd $D
START=$(date +%s)
ls -la archive
[ -f data_v0.zip ] || zip -s 0 archive/data_v0_chunk.zip --out data_v0.zip
ls -la data_v0.zip
echo "MERGE_SECONDS=$(( $(date +%s) - START ))"
unzip -Z1 data_v0.zip > _entries.txt
echo "entries: $(wc -l < _entries.txt)"; head -5 _entries.txt
grep "/meta.json$" _entries.txt > _meta_entries.txt
echo "objects: $(wc -l < _meta_entries.txt)"
unzip -q -o data_v0.zip $(cat _meta_entries.txt) -d .
python3 - <<'PY'
import json, glob, collections, os
cats = collections.Counter(); chairs = []
for p in glob.glob("**/meta.json", recursive=True):
    m = json.load(open(p)); cats[m.get("model_cat")] += 1
    if m.get("model_cat") == "Chair": chairs.append(os.path.dirname(p))
print("categories:", dict(cats.most_common(30)))
open("_chair_dirs.txt", "w").write("\n".join(sorted(chairs)) + "\n")
print("chairs:", len(chairs))
PY
sed 's#$#/*#' _chair_dirs.txt > _chair_globs.txt
unzip -q -o data_v0.zip $(cat _chair_globs.txt) -d .
du -sh $(head -1 _chair_dirs.txt | cut -d/ -f1)
echo "sample:"; ls $(head -1 _chair_dirs.txt); ls $(head -1 _chair_dirs.txt)/objs | head -5
echo "WALL_SECONDS=$(( $(date +%s) - START ))"
df -h /playpen | tail -1
