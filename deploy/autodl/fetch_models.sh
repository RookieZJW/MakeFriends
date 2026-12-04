#!/usr/bin/env bash
# 下载 MuseTalk 所需模型（hf-mirror）
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
source /etc/network_turbo 2>/dev/null || true
export HF_ENDPOINT=https://hf-mirror.com
mkdir -p /root/autodl/log
python /root/autodl/download_models.py > /root/autodl/log/models.log 2>&1
echo "MODELS_RC=$?" >> /root/autodl/log/models.log
echo "MODELS_DONE" >> /root/autodl/log/models.log
