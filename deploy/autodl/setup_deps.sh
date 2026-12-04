#!/usr/bin/env bash
# 安装 RTMP 推流扩展 + 人脸检测依赖
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
LT=/root/autodl-tmp/LiveTalking

echo "## 代码中对 rtmp 模块的引用"
grep -rn "rtmp_streaming\|python_rtmpstream\|import rtmp" "$LT" --include=*.py --include=*.md | head -20

echo "## 是否已有 python_rtmpstream"
ls -d /root/autodl-tmp/python_rtmpstream /root/python_rtmpstream 2>/dev/null

echo "## 安装 RTMP 扩展"
if ! python -c "import rtmp_streaming" >/dev/null 2>&1; then
  if [ ! -d /root/autodl-tmp/python_rtmpstream ]; then
    source /etc/network_turbo
    git clone --depth 1 https://github.com/lipku/python_rtmpstream.git /root/autodl-tmp/python_rtmpstream
  fi
  cd /root/autodl-tmp/python_rtmpstream/python && pip install -q . && echo "rtmp pip done"
fi
python -c "import rtmp_streaming; print('rtmp ok:', rtmp_streaming.__file__)" 2>&1 | tail -2

echo "## 安装 face_alignment / face_recognition"
pip install -q face_alignment --no-deps 2>&1 | tail -5
pip install -q numba pandas scikit-image 2>&1 | tail -5
pip install -q dlib-bin 2>&1 | tail -5
pip install -q face_recognition --no-deps 2>&1 | tail -5

python - <<'PY'
for m in ["face_alignment", "face_recognition", "dlib", "numba", "skimage"]:
    try:
        mod = __import__(m)
        print("OK", m, getattr(mod, "__version__", ""))
    except Exception as e:
        print("NO", m, type(e).__name__, str(e)[:100])
PY

echo "## 测试 S3FD 权重下载"
python - <<'PY'
import torch, face_alignment
fa = face_alignment.FaceAlignment(face_alignment.LandmarksType._2D, flip_input=False, device="cuda")
print("FaceAlignment ready:", fa.face_detector)
PY
