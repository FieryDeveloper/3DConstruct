#!/bin/bash
# Reorganize /playpen/guam/countershape into the GitHub layout (baselines/<model>/ + submodules), then bundle it.
set -eo pipefail
source /playpen/guam/countershape/env/common.sh
cd $CS_ROOT
STAGE=/common/guam/cs_stage/restructure
git status --short | head

# --- 1. per-model baseline folders ---------------------------------------------------------------
for pair in triposr:TripoSR:https://github.com/VAST-AI-Research/TripoSR.git \
            trellis:TRELLIS:https://github.com/microsoft/TRELLIS.git \
            hunyuan:Hunyuan3D-2:https://github.com/Tencent/Hunyuan3D-2.git; do
  IFS=: read -r m repo url1 url2 <<< "$pair"; url="$url1:$url2"
  mkdir -p baselines/$m
  [ -f src/models/run_$m.py ] && git mv src/models/run_$m.py baselines/$m/run_$m.py
  [ -f env/install_$m.sh ] && git mv env/install_$m.sh baselines/$m/install.sh 2>/dev/null || { [ -f env/install_$m.sh ] && mv env/install_$m.sh baselines/$m/install.sh; }
  [ -f env/$m.yml ] && git mv env/$m.yml baselines/$m/environment.yml 2>/dev/null || { [ -f env/$m.yml ] && mv env/$m.yml baselines/$m/environment.yml; }
  cp $STAGE/baselines/$m/README.md baselines/$m/README.md
  touch baselines/$m/__init__.py
  # upstream code: move the clone we actually ran, register it as a submodule at that commit
  if [ -d third_party/$repo ] && [ ! -L third_party/$repo ]; then
    mv third_party/$repo baselines/$m/$repo
    ln -s ../baselines/$m/$repo third_party/$repo   # keeps the Hunyuan editable install / old paths working
  fi
  git submodule add -f "$url" baselines/$m/$repo
done
touch baselines/__init__.py
git rm -rq --cached src/models 2>/dev/null || true
rm -rf src/models

# --- 2. rewrite paths ----------------------------------------------------------------------------
python3 - <<'PY'
import pathlib, re
root = pathlib.Path(".")
def sub(path, pairs):
    p = root / path
    s = p.read_text()
    for a, b in pairs:
        s = s.replace(a, b)
    p.write_text(s)
# runners: upstream repo now sits next to the runner
sub("baselines/triposr/run_triposr.py", [('os.path.join(os.path.dirname(__file__), "..", "..", "third_party", "TripoSR")', 'os.path.join(os.path.dirname(os.path.abspath(__file__)), "TripoSR")')])
sub("baselines/trellis/run_trellis.py", [('os.path.join(os.path.dirname(__file__), "..", "..", "third_party", "TRELLIS")', 'os.path.join(os.path.dirname(os.path.abspath(__file__)), "TRELLIS")')])
sub("baselines/hunyuan/run_hunyuan.py", [('os.path.join(os.path.dirname(__file__), "..", "..", "third_party", "Hunyuan3D-2")', 'os.path.join(os.path.dirname(os.path.abspath(__file__)), "Hunyuan3D-2")')])
# install scripts: work inside the baseline folder, init the pinned submodule instead of cloning HEAD
sub("baselines/triposr/install.sh", [
    ("cd $CS_ROOT/third_party\n[ -d TripoSR ] || git clone https://github.com/VAST-AI-Research/TripoSR.git",
     "cd $CS_ROOT && git submodule update --init baselines/triposr/TripoSR\nmkdir -p $CS_ROOT/third_party && cd $CS_ROOT/third_party"),
    ("grep -v torchmcubes TripoSR/requirements.txt", "grep -v torchmcubes $CS_ROOT/baselines/triposr/TripoSR/requirements.txt"),
    ("cd TripoSR && $PY -c", "cd $CS_ROOT/baselines/triposr/TripoSR && $PY -c"),
    ("$CS_ROOT/env/triposr.yml", "$CS_ROOT/baselines/triposr/environment.yml")])
sub("baselines/trellis/install.sh", [
    ("cd $CS_ROOT/third_party\n[ -d TRELLIS ] || git clone --recurse-submodules https://github.com/microsoft/TRELLIS.git",
     "cd $CS_ROOT && git submodule update --init --recursive baselines/trellis/TRELLIS\ncd $CS_ROOT/baselines/trellis"),
    ("$CS_ROOT/env/trellis.yml", "$CS_ROOT/baselines/trellis/environment.yml")])
sub("baselines/hunyuan/install.sh", [
    ("cd $CS_ROOT/third_party\n[ -d Hunyuan3D-2 ] || git clone https://github.com/Tencent/Hunyuan3D-2.git",
     "cd $CS_ROOT && git submodule update --init baselines/hunyuan/Hunyuan3D-2\ncd $CS_ROOT/baselines/hunyuan"),
    ("$CS_ROOT/env/hunyuan.yml", "$CS_ROOT/baselines/hunyuan/environment.yml")])
# drivers and job files
for f in root.glob("scripts/*"):
    s = f.read_text()
    t = s
    for m in ("triposr", "trellis", "hunyuan"):
        t = t.replace(f"src/models/run_{m}.py", f"baselines/{m}/run_{m}.py")
        t = t.replace(f"from src.models.run_{m} import", f"from baselines.{m}.run_{m} import")
        t = t.replace(f"env/install_{m}.sh", f"baselines/{m}/install.sh")
    if t != s:
        f.write_text(t); print("updated", f)
PY
grep -rn "src/models\|src\.models\|third_party/TripoSR\|third_party/TRELLIS\|third_party/Hunyuan" --include=*.py --include=*.sh --include=*.sbatch . \
  | grep -v "^./baselines/.*/\(TripoSR\|TRELLIS\|Hunyuan3D-2\)/" | grep -v "^./third_party" || echo "no stale paths"

# --- 3. proposal / readme / results ----------------------------------------------------------------
[ -f PROPOSAL.md ] || git mv README.md PROPOSAL.md
cp $STAGE/README.md README.md
sed -i 's#`README.md` for the research context#`PROPOSAL.md` for the research context#; s#├── README.md                   \# research context (provided separately)#├── PROPOSAL.md                 \# research context#' SETUP.md
mkdir -p results/metrics
cp data/outputs/metrics_*_val50.json data/outputs/m6_summary.json data/outputs/m6_rows.json results/metrics/
cp data/renders/pilot_chair_5leg/_camera_table.json results/metrics/pilot_camera_table.json
cp data/built/pilot_chair_5leg/_gate_log.json results/metrics/pilot_gate_log.json
cp /common/guam/cs_stage/install.sbatch /common/guam/cs_stage/install_hunyuan.sbatch /common/guam/cs_stage/partnet_dl.sbatch /common/guam/cs_stage/partnet_extract.sbatch scripts/ 2>/dev/null || true
cp $STAGE/restructure.sh scripts/restructure_for_github.sh
sed -i 's#bash /playpen/guam/countershape/env/install_triposr.sh#bash /playpen/guam/countershape/baselines/triposr/install.sh#; s#cp /common/guam/cs_stage/install_triposr.sh /playpen/guam/countershape/env/##' scripts/install.sbatch 2>/dev/null || true
sed -i 's#bash /playpen/guam/countershape/env/install_hunyuan.sh#bash /playpen/guam/countershape/baselines/hunyuan/install.sh#; s#cp /common/guam/cs_stage/install_hunyuan.sh /playpen/guam/countershape/env/##' scripts/install_hunyuan.sbatch 2>/dev/null || true
printf '\n# local-only artifacts\n*.egg-info/\n.ruff_cache/\n' >> .gitignore

# --- 4. checks -------------------------------------------------------------------------------------
for f in $(git ls-files '*.py' | grep -v "^baselines/.*/\(TripoSR\|TRELLIS\|Hunyuan3D-2\)/") baselines/*/run_*.py; do
  python3 -c "import ast,sys; ast.parse(open('$f').read())" || { echo "SYNTAX ERROR $f"; exit 1; }
done
for f in baselines/*/install.sh; do bash -n $f || { echo "BASH ERROR $f"; exit 1; }; done
$CS_ENVS/cs-trellis/bin/python -c "import baselines.trellis.run_trellis as m; print('import OK', m.__name__)"
$CS_ENVS/cs-triposr/bin/python -c "import baselines.triposr.run_triposr as m; print('import OK', m.__name__)"
$CS_ENVS/cs-hunyuan/bin/python -c "import baselines.hunyuan.run_hunyuan as m; print('import OK', m.__name__)"
if git grep -nE "Research[@_][0-9]+|hf_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}" -- . ':!baselines/*/TripoSR' ':!baselines/*/TRELLIS' ':!baselines/*/Hunyuan3D-2'; then
  echo "SECRET FOUND - aborting"; exit 1
fi
git add -A
git -c core.fileMode=false status --short | head -60
git commit -q -m "Restructure for GitHub: baselines/{triposr,trellis,hunyuan} with pinned upstream submodules, results/metrics, PROPOSAL.md + repo README

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git log --oneline | head -5
git submodule status
du -sh .git
git bundle create /common/guam/cs_stage/countershape.bundle --all
ls -la /common/guam/cs_stage/countershape.bundle
echo RESTRUCTURE_DONE
