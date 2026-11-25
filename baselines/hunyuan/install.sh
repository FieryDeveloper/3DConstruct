#!/bin/bash
# cs-hunyuan: Hunyuan3D-2 shape generation only (hy3dgen.shapegen); texture extensions are not needed for geometry.
set -ex
source "$(cd "$(dirname "$0")/../.." && pwd)/env/common.sh"
ENV=$CS_ENVS/cs-hunyuan
cd $CS_ROOT && git submodule update --init baselines/hunyuan/Hunyuan3D-2
cd $CS_ROOT/baselines/hunyuan
[ -x $ENV/bin/python ] || conda create -y -p $ENV python=3.10 pip
export PATH=$ENV/bin:$PATH
PY=$ENV/bin/python
$PY -m pip install torch==2.4.0 torchvision==0.19.0 --index-url https://download.pytorch.org/whl/cu121
cd Hunyuan3D-2
$PY -m pip install -r requirements.txt
$PY -m pip install -e .
$PY -m pip install pytest scipy rtree
# requirements.txt leaves these unpinned; hy3dgen needs >=4.48; newer releases refuse torch 2.4 and silently disables DINOv2
$PY -m pip install "transformers==4.49.0" "diffusers==0.31.0"
$PY -c "import torch, transformers; from transformers import Dinov2Model; from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline; print('torch', torch.__version__, 'transformers', transformers.__version__, 'hy3dgen OK')"
conda env export -p $ENV --no-builds > $CS_ROOT/baselines/hunyuan/environment.yml
echo INSTALL_HUNYUAN_DONE
