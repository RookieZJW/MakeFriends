#!/usr/bin/env bash
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
LT=/root/autodl-tmp/LiveTalking

echo "## output 目录"
ls -1 "$LT/output" 2>/dev/null || echo "(no output dir)"
echo "## app.py transport 选项"
grep -n "transport\|rtmp\|push_url" "$LT/app.py" | head -40
echo "## rtmp 输出实现引用"
grep -rn "rtmp_streaming\|streamout\|ffmpeg" "$LT"/*.py "$LT"/output/*.py 2>/dev/null | head -30
echo "## python_rtmpstream 子模块"
cat /root/autodl-tmp/python_rtmpstream/.gitmodules 2>/dev/null
ls -d /root/autodl-tmp/python_rtmpstream/python/pybind11 2>/dev/null || echo "no pybind11 dir"
echo "## 系统 ffmpeg 开发库"
ls /usr/include/x86_64-linux-gnu/libavcodec 2>/dev/null | head -3
pkg-config --modversion libavcodec 2>/dev/null || echo "pkg-config libavcodec missing"
