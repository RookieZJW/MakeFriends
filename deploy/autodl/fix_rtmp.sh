#!/usr/bin/env bash
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
R=/root/autodl-tmp/python_rtmpstream

echo "## pybind11 子模块初始化"
cd "$R"
source /etc/network_turbo
git submodule update --init --recursive 2>&1 | tail -5
ls -1 python/pybind11 | head -8

echo "## 编译安装 rtmp_streaming"
cd "$R/python"
pip install -q . 2>&1 | tail -25
python -c "import rtmp_streaming as r; print('rtmp ok:', r.__file__); print([n for n in dir(r) if not n.startswith('_')])" 2>&1 | tail -5

echo "## face_recognition_models"
pip install -q face_recognition_models 2>&1 | tail -3

echo "## face_alignment 1.3.5（兼容 LandmarksType._2D）"
pip install -q "face-alignment==1.3.5" --no-deps 2>&1 | tail -3

python - <<'PY'
import face_alignment
print("face_alignment", face_alignment.__version__)
print("LandmarksType attrs:", [a for a in dir(face_alignment.LandmarksType) if not a.startswith("__")])
import face_recognition, dlib
print("face_recognition ok", face_recognition.__version__, "dlib", dlib.__version__)
PY
