#!/usr/bin/env bash
# 编译 SRS（带重试）
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
mkdir -p /root/autodl/log
L=/root/autodl/log/srs_build.log
: > "$L"
cd /root/autodl-tmp
source /etc/network_turbo 2>/dev/null || true

ok=0
for i in 1 2 3 4 5; do
  rm -rf srs
  echo "== clone try $i ==" >> "$L"
  if git clone --depth 1 -b 6.0release https://github.com/ossrs/srs.git >> "$L" 2>&1; then
    ok=1
    break
  fi
  sleep 5
done
if [ "$ok" != 1 ]; then
  echo "clone 失败，改试 gitee 镜像" >> "$L"
  for i in 1 2 3; do
    rm -rf srs
    if git clone --depth 1 -b 6.0release https://gitee.com/ossrs/srs.git >> "$L" 2>&1; then
      ok=1; break
    fi
    sleep 5
  done
fi
if [ "$ok" != 1 ]; then
  echo "SRS_CLONE_FAILED" >> "$L"
  exit 1
fi

cd srs/trunk
./configure --srt=off --gb28181=off --h265=off >> "$L" 2>&1
echo "configure rc=$?" >> "$L"
make -j"$(nproc)" >> "$L" 2>&1
echo "make rc=$?" >> "$L"
ls -l objs/srs >> "$L" 2>&1
echo "SRS_DONE" >> "$L"
