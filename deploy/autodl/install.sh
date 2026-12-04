#!/usr/bin/env bash
# AutoDL 实例上一键部署数字人链路（SRS + LiveTalking/MuseTalk + Nginx 单端口网关）
# 用法：bash install.sh /root/avatar_base.mp4   （可选：传入绿幕人物底片视频）
set -euo pipefail

ROOT=/root
LT="$ROOT/LiveTalking"
SRS_SRC="$ROOT/srs"
VIDEO="${1:-}"

log() { echo -e "\n\033[1;36m[$(date +%H:%M:%S)] $*\033[0m"; }

mkdir -p "$ROOT/log" "$ROOT/run"

log "1/7 系统依赖"
apt-get update -y
DEBIAN_FRONTEND=noninteractive apt-get install -y \
  git curl wget unzip nginx ffmpeg build-essential cmake pkg-config libssl-dev

log "2/7 LiveTalking 源码"
if [ ! -d "$LT" ]; then
  git clone --depth 1 https://github.com/lipku/LiveTalking.git "$LT"
fi

log "3/7 Python 依赖（AutoDL 镜像已自带 CUDA 版 torch，不重装 torch）"
cd "$LT"
pip install -r requirements.txt
pip install -q "huggingface_hub" "transformers>=4.39"

log "4/7 python_rtmpstream（RTMP 推流扩展）"
if ! python -c "import rtmp_streaming" >/dev/null 2>&1; then
  [ -d "$ROOT/python_rtmpstream" ] || git clone --depth 1 https://github.com/lipku/python_rtmpstream.git "$ROOT/python_rtmpstream"
  cd "$ROOT/python_rtmpstream/python" && pip install .
fi

log "5/7 MuseTalk 模型（有社区镜像时通常会自带，缺失才下载）"
cd "$LT"
if [ ! -f models/musetalkV15/unet.pth ]; then
  export HF_ENDPOINT=https://hf-mirror.com
  python - <<'PY'
import os, shutil, pathlib
from huggingface_hub import snapshot_download
dst = "/root/LiveTalking/models_hf"
snapshot_download(
    "TMElyralab/MuseTalk",
    local_dir=dst,
    allow_patterns=["musetalkV15/*", "sd-vae/*", "whisper/*", "dwpose/*", "face-parse-bisent/*"],
)
base = pathlib.Path("/root/LiveTalking/models")
base.mkdir(parents=True, exist_ok=True)
for name in ["musetalkV15", "sd-vae", "whisper", "dwpose", "face-parse-bisent"]:
    src = pathlib.Path(dst) / name
    if src.exists() and not (base / name).exists():
        shutil.copytree(src, base / name)
print("models ->", sorted(p.name for p in base.iterdir()))
PY
fi

log "6/7 编译 SRS（RTMP 收流 + HTTP-FLV）"
if [ ! -x "$SRS_SRC/trunk/objs/srs" ]; then
  [ -d "$SRS_SRC" ] || git clone --depth 1 -b 5.0 https://github.com/ossrs/srs.git "$SRS_SRC"
  cd "$SRS_SRC/trunk"
  ./configure --srt=off --gb28181=off --h265=off
  make -j"$(nproc)"
fi

log "7/7 安装网关配置（6008 端口对外）"
cp "$ROOT/autodl/srs.conf" "$ROOT/srs.conf"
cp "$ROOT/autodl/nginx-6008.conf" /etc/nginx/nginx.conf
nginx -t

if [ -n "$VIDEO" ] && [ -f "$VIDEO" ]; then
  log "构建数字人形象 partner（MuseTalk，约 2-4 分钟）"
  cd "$LT"
  python -m avatars.musetalk.genavatar --file "$VIDEO" --avatar_id partner \
    --save_path data/avatars --version v15 --bbox_shift 0
fi

log "完成。执行：bash /root/autodl/start.sh"
