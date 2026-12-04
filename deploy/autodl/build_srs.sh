#!/usr/bin/env bash
# 在 AutoDL 实例内编译 SRS（RTMP 收流 + HTTP-FLV）
set -e
source /etc/network_turbo 2>/dev/null || true
cd /root/autodl-tmp
rm -rf srs
git clone --depth 1 -b 6.0release https://github.com/ossrs/srs.git
cd srs/trunk
./configure --srt=off --gb28181=off --h265=off
make -j64
ls -l objs/srs
