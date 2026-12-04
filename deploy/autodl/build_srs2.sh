#!/usr/bin/env bash
# 续编 SRS（源码已就绪，只做 configure + make）
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
L=/root/autodl/log/srs_build2.log
: > "$L"
cd /root/autodl-tmp/srs/trunk
./configure --srt=off --gb28181=off --h265=off >> "$L" 2>&1
echo "configure rc=$?" >> "$L"
make -j"$(nproc)" >> "$L" 2>&1
echo "make rc=$?" >> "$L"
ls -l objs/srs >> "$L" 2>&1
echo "SRS_DONE" >> "$L"
