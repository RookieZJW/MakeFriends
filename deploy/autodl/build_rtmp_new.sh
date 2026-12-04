#!/usr/bin/env bash
# 编译 python_rtmpstream（注释掉硬编码的 anaconda 路径）
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
L=/root/autodl/log/rtmp_build.log
: > "$L"
R=/root/autodl-tmp/python_rtmpstream/python
cd "$R"
cp -n CMakeLists.txt CMakeLists.txt.orig

sed -i -E 's|^set\(PYTHON_EXECUTABLE /opt/anaconda3.*|# &|' CMakeLists.txt
sed -i -E 's|^include_directories\("/opt/anaconda3.*|# &|' CMakeLists.txt
sed -i -E 's|^find_library\((AVCODEC|AVFORMAT|AVUTIL|SWSCALE)_LIBRARY .*\/opt\/anaconda3.*|# &|' CMakeLists.txt

echo "== 修改后 CMakeLists 片段 ==" >> "$L"
sed -n '25,55p' CMakeLists.txt >> "$L"

pip install . >> "$L" 2>&1
echo "pip rc=$?" >> "$L"

python - <<'PY' >> "$L" 2>&1
try:
    import rtmp_streaming as r
    print("rtmp OK", r.__file__)
    print([n for n in dir(r) if not n.startswith("_")])
except Exception as e:
    print("rtmp FAIL", type(e).__name__, e)
PY
echo "RTMP_DONE" >> "$L"
