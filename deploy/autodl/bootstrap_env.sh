#!/usr/bin/env bash
# 新实例第一步：系统依赖 + 克隆源码
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
source /etc/network_turbo 2>/dev/null || true
mkdir -p /root/autodl/log /root/autodl/run
export DEBIAN_FRONTEND=noninteractive

echo "== apt 安装 ffmpeg / nginx =="
apt-get update -y > /tmp/apt.log 2>&1
apt-get install -y ffmpeg nginx >> /tmp/apt.log 2>&1
echo "ffmpeg: $(which ffmpeg)"
ffmpeg -version 2>/dev/null | head -1
echo "nginx: $(which nginx)"
nginx -v 2>&1

echo "== 克隆 LiveTalking =="
if [ ! -d /root/autodl-tmp/LiveTalking ]; then
  git clone --depth 1 https://github.com/lipku/LiveTalking.git /root/autodl-tmp/LiveTalking 2>&1 | tail -3
else
  echo "已存在"
fi

echo "== requirements.txt =="
cat /root/autodl-tmp/LiveTalking/requirements.txt
echo "== python/torch =="
python -V
python -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available())"
