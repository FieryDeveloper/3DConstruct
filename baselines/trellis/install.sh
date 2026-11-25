#!/bin/bash
# cs-trellis: mirrors TRELLIS setup.sh (--basic --xformers --flash-attn --diffoctreerast --spconv
# --mipgaussian --kaolin --nvdiffrast) for torch 2.4.0 + cu121, without its GPU-detection gate.
set -ex
source "$(cd "$(dirname "$0")/../.." && pwd)/env/common.sh"
ENV=$CS_ENVS/cs-trellis
EXT=$CS_ROOT/third_party/trellis_ext
mkdir -p $EXT
cd $CS_ROOT && git submodule update --init --recursive baselines/trellis/TRELLIS
cd $CS_ROOT/baselines/trellis
[ -x $ENV/bin/python ] || conda create -y -p $ENV python=3.10 pip
[ -x $ENV/bin/nvcc ] || conda install -y -p $ENV -c nvidia/label/cuda-12.1.1 cuda-toolkit
[ -x $ENV/bin/x86_64-conda-linux-gnu-g++ ] || conda install -y -p $ENV -c conda-forge gcc_linux-64=11 gxx_linux-64=11
[ -e $ENV/lib64 ] || ln -s $ENV/lib $ENV/lib64
export PATH=$ENV/bin:$PATH CUDA_HOME=$ENV
export CC=$ENV/bin/x86_64-conda-linux-gnu-gcc CXX=$ENV/bin/x86_64-conda-linux-gnu-g++ CUDAHOSTCXX=$ENV/bin/x86_64-conda-linux-gnu-g++
export FORCE_CUDA=1 MAX_JOBS=16
PY=$ENV/bin/python
PIP="$PY -m pip install"

$PIP torch==2.4.0 torchvision==0.19.0 --index-url https://download.pytorch.org/whl/cu121
$PIP setuptools wheel ninja 'cmake<4' packaging
# --basic
$PIP pillow imageio imageio-ffmpeg tqdm easydict opencv-python-headless scipy rembg onnxruntime trimesh open3d xatlas pyvista pymeshfix igraph transformers
$PIP git+https://github.com/EasternJournalist/utils3d.git@9a4eb15e4021b67b12c460c7057d642626897ec8
# --xformers
$PIP xformers==0.0.27.post2 --index-url https://download.pytorch.org/whl/cu121
# --flash-attn (prebuilt wheel; source build takes hours)
$PIP https://github.com/Dao-AILab/flash-attention/releases/download/v2.6.3/flash_attn-2.6.3+cu123torch2.4cxx11abiFALSE-cp310-cp310-linux_x86_64.whl \
  || echo "FLASH_ATTN_FAILED (fall back to ATTN_BACKEND=xformers)"
# --spconv
$PIP spconv-cu120
# --kaolin
$PIP kaolin -f https://nvidia-kaolin.s3.us-east-2.amazonaws.com/torch-2.4.0_cu121.html
# --nvdiffrast
[ -d $EXT/nvdiffrast ] || git clone https://github.com/NVlabs/nvdiffrast.git $EXT/nvdiffrast
$PIP --no-build-isolation $EXT/nvdiffrast
# --diffoctreerast
[ -d $EXT/diffoctreerast ] || git clone --recurse-submodules https://github.com/JeffreyXiang/diffoctreerast.git $EXT/diffoctreerast
$PIP --no-build-isolation $EXT/diffoctreerast
# --mipgaussian
[ -d $EXT/mip-splatting ] || git clone --recurse-submodules https://github.com/autonomousvision/mip-splatting.git $EXT/mip-splatting
$PIP --no-build-isolation $EXT/mip-splatting/submodules/diff-gaussian-rasterization/
# project tools
$PIP pytest pyyaml manifold3d rtree pyrender

cd TRELLIS && $PY -c "
import torch, spconv, kaolin, nvdiffrast.torch, xformers, diffoctreerast, diff_gaussian_rasterization
from trellis.pipelines import TrellisImageTo3DPipeline
print('torch', torch.__version__, 'cuda', torch.version.cuda)
try:
    import flash_attn; print('flash_attn', flash_attn.__version__)
except Exception as e: print('flash_attn MISSING', e)
"
conda env export -p $ENV --no-builds > $CS_ROOT/baselines/trellis/environment.yml
echo INSTALL_TRELLIS_DONE
