#!/usr/bin/env bash
# 用 curl 直接下载 MuseTalk 模型（按文件类型判断最小体积，已存在则跳过）
set -uo pipefail
M=/root/autodl-tmp/LiveTalking/models
LOG=/root/autodl/log/models.log
: >> "$LOG"
echo "== 新一轮下载 $(date +%H:%M:%S) ==" >> "$LOG"

min_size() {
  case "$1" in
    *.json) echo 200 ;;
    *) echo 1048576 ;;
  esac
}

fetch() {
  local repo="$1" path="$2" out="$3"
  local min
  min=$(min_size "$out")
  mkdir -p "$(dirname "$out")"
  if [ -f "$out" ] && [ "$(stat -c %s "$out")" -ge "$min" ]; then
    echo "SKIP $out $(stat -c %s "$out")" >> "$LOG"
    return 0
  fi
  local url="https://hf-mirror.com/${repo}/resolve/main/${path}"
  echo "==> $repo/$path" >> "$LOG"
  for i in 1 2 3 4 5 6; do
    rm -f "$out.part"
    if curl -sL --fail --retry 2 --retry-delay 2 --connect-timeout 20 \
         --speed-time 30 --speed-limit 1024 -o "$out.part" "$url" >> "$LOG" 2>&1; then
      local sz
      sz=$(stat -c %s "$out.part" 2>/dev/null || echo 0)
      if [ "$sz" -ge "$min" ]; then
        mv "$out.part" "$out"
        echo "OK $out $sz" >> "$LOG"
        return 0
      fi
    fi
    echo "retry $i: $path" >> "$LOG"
    sleep 3
  done
  echo "FAIL $out" >> "$LOG"
  return 1
}

rc=0
fetch TMElyralab/MuseTalk musetalkV15/musetalk.json "$M/musetalkV15/musetalk.json" || rc=1
fetch TMElyralab/MuseTalk musetalkV15/unet.pth      "$M/musetalkV15/unet.pth"      || rc=1

fetch stabilityai/sd-vae-ft-mse config.json                        "$M/sd-vae/config.json" || rc=1
fetch stabilityai/sd-vae-ft-mse diffusion_pytorch_model.safetensors "$M/sd-vae/diffusion_pytorch_model.safetensors" || rc=1

fetch openai/whisper-tiny config.json              "$M/whisper/config.json" || rc=1
fetch openai/whisper-tiny preprocessor_config.json "$M/whisper/preprocessor_config.json" || rc=1
fetch openai/whisper-tiny model.safetensors        "$M/whisper/model.safetensors" || rc=1
fetch openai/whisper-tiny tokenizer.json           "$M/whisper/tokenizer.json" || rc=1

fetch camenduru/MuseTalk face-parse-bisent/79999_iter.pth        "$M/face-parse-bisent/79999_iter.pth" || rc=1
fetch camenduru/MuseTalk face-parse-bisent/resnet18-5c106cde.pth "$M/face-parse-bisent/resnet18-5c106cde.pth" || rc=1

ln -sfn sd-vae "$M/sd-vae-ft-mse" 2>/dev/null || true

echo "== 清单 ==" >> "$LOG"
du -sh "$M"/* >> "$LOG" 2>&1
echo "MODELS_RC=$rc" >> "$LOG"
echo "MODELS_DONE" >> "$LOG"
