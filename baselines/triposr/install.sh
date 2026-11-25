#!/bin/bash
set -ex
source "$(cd "$(dirname "$0")/../.." && pwd)/env/common.sh"
cd $CS_ROOT && git submodule update --init baselines/triposr/TripoSR
mkdir -p $CS_ROOT/third_party && cd $CS_ROOT/third_party
ENV=$CS_ENVS/cs-triposr
[ -x $ENV/bin/python ] || conda create -y -p $ENV python=3.10 pip
[ -x $ENV/bin/nvcc ] || conda install -y -p $ENV -c nvidia/label/cuda-12.1.1 cuda-toolkit
# CUDA 12.1 nvcc needs gcc <= 12; the system has gcc 14
[ -x $ENV/bin/x86_64-conda-linux-gnu-g++ ] || conda install -y -p $ENV -c conda-forge gcc_linux-64=11 gxx_linux-64=11
export CC=$ENV/bin/x86_64-conda-linux-gnu-gcc CXX=$ENV/bin/x86_64-conda-linux-gnu-g++
export CUDAHOSTCXX=$CXX
# torch 2.4 CMake looks for libnvToolsExt under $CUDA_HOME/lib64; conda puts libs in lib/
ls $ENV/lib/libnvToolsExt.so* >/dev/null 2>&1 || conda install -y -p $ENV -c nvidia/label/cuda-12.1.1 cuda-nvtx
[ -e $ENV/lib64 ] || ln -s $ENV/lib $ENV/lib64
# Use the env's interpreter explicitly (conda activate is unreliable in batch shells)
export PATH=$ENV/bin:$PATH CUDA_HOME=$ENV
PY=$ENV/bin/python
$PY -m pip install torch==2.4.0 torchvision==0.19.0 --index-url https://download.pytorch.org/whl/cu121
$PY -m pip install setuptools wheel scikit-build scikit-build-core pybind11 'cmake<4' ninja
# torchmcubes master builds as C++20, where its lerp() clashes with std::lerp; build as C++17
[ -d torchmcubes ] || git clone https://github.com/tatsy/torchmcubes.git
sed -i 's/set(CMAKE_\(CXX\|CUDA\)_STANDARD 20)/set(CMAKE__STANDARD 17)/' torchmcubes/CMakeLists.txt
FORCE_CUDA=1 $PY -m pip install --no-build-isolation ./torchmcubes
grep -v torchmcubes $CS_ROOT/baselines/triposr/TripoSR/requirements.txt > $TMPDIR/triposr_req.txt
$PY -m pip install -r $TMPDIR/triposr_req.txt
$PY -m pip install pyrender scipy pytest onnxruntime
cd $CS_ROOT/baselines/triposr/TripoSR && $PY -c "import torch, torchmcubes, trimesh, pyrender, tsr.system; print('torch', torch.__version__, 'cuda', torch.version.cuda)"
conda env export -p $ENV --no-builds > $CS_ROOT/baselines/triposr/environment.yml
echo INSTALL_TRIPOSR_DONE
