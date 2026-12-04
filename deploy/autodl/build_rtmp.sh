#!/usr/bin/env bash
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
cd /root/autodl-tmp/python_rtmpstream/python
rm -rf build_test
cmake . -B build_test -DPYTHON_EXECUTABLE=/root/miniconda3/bin/python -DCMAKE_BUILD_TYPE=Release 2>&1 | tail -40
echo "=== 编译 ==="
cmake --build build_test 2>&1 | tail -40
