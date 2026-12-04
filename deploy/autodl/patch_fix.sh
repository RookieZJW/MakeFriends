#!/usr/bin/env bash
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH

echo "## 补丁 1：CMakeLists 不再覆盖 PYTHON_EXECUTABLE"
python - <<'PY'
import pathlib
p = pathlib.Path('/root/autodl-tmp/python_rtmpstream/python/CMakeLists.txt')
s = p.read_text()
s = s.replace('set(PYTHON_EXECUTABLE /opt/anaconda3/envs/python37/bin/python)',
              '# patched: use -DPYTHON_EXECUTABLE passed by setup.py')
s = s.replace('include_directories("/opt/anaconda3/envs/python37/include")', '# patched: python include dirs via pybind11')
p.write_text(s)
print("patched CMakeLists")
PY

echo "## 安装 rtmp_streaming"
cd /root/autodl-tmp/python_rtmpstream/python
rm -rf build build_test
pip install -q . 2>&1 | tail -20
python -c "from rtmp_streaming import StreamerConfig, Streamer; print('rtmp ok')" 2>&1 | tail -4

echo "## 补丁 2：face_alignment LandmarksType 兼容"
grep -rn "LandmarksType._2D" /root/autodl-tmp/LiveTalking --include=*.py | head
python - <<'PY'
import pathlib
p = pathlib.Path('/root/autodl-tmp/LiveTalking/avatars/musetalk/utils/preprocessing.py')
s = p.read_text()
old = "fa = FaceAlignment(LandmarksType._2D, flip_input=False,device=device)"
new = "_LM = getattr(LandmarksType, '_2D', None) or LandmarksType.TWO_D\nfa = FaceAlignment(_LM, flip_input=False, device=device)"
if old in s:
    s = s.replace(old, new)
    p.write_text(s)
    print("preprocessing patched")
else:
    print("pattern not found, skip")
PY

echo "## 导入检查"
cd /root/autodl-tmp/LiveTalking
python -c "import sys; sys.path.insert(0,'.'); from avatars.musetalk.utils.preprocessing import get_landmark_and_bbox; print('preprocessing import ok')" 2>&1 | tail -10
