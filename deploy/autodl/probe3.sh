#!/usr/bin/env bash
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
LT=/root/autodl-tmp/LiveTalking

echo "## LiveTalking 输出模块"
ls "$LT/output"
echo "## rtmp 相关源码"
grep -rn "rtmp" "$LT"/*.py "$LT/output" 2>/dev/null | head -30

echo "## python_rtmpstream 结构"
find /root/autodl-tmp/python_rtmpstream -maxdepth 3 -name "CMakeLists.txt" -o -maxdepth 3 -name "*.cmake" -o -maxdepth 3 -name "setup.py" | head
echo "---setup.py---"
sed -n '80,130p' /root/autodl-tmp/python_rtmpstream/python/setup.py
echo "---CMakeLists head---"
sed -n '1,90p' /root/autodl-tmp/python_rtmpstream/python/CMakeLists.txt

echo "## pybind11"
pip show pybind11 2>/dev/null | head -3

echo "## 依赖复查"
python - <<'PY'
for m in ["numba", "skimage", "dlib", "face_recognition", "face_recognition_models", "cv2"]:
    try:
        mod = __import__(m)
        print("OK", m, getattr(mod, "__version__", ""))
    except Exception as e:
        print("NO", m, type(e).__name__, str(e)[:100])
PY

echo "## S3FD 权重可达性"
curl -sI --max-time 10 https://www.adrianbulat.com/downloads/python-fan/s3fd-619a316812.pth | head -3
