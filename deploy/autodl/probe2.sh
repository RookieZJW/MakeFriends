#!/usr/bin/env bash
# 诊断 2：模型加载方式 + 需要下载的资源
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
LT=/root/autodl-tmp/LiveTalking

echo "## README 模型下载段落"
grep -n -A12 -i "download\|模型" "$LT/README.md" | head -80

echo "## vae.py"
sed -n '1,40p' "$LT/avatars/musetalk/models/vae.py"

echo "## audio2feature.py head"
sed -n '1,45p' "$LT/avatars/musetalk/whisper/audio2feature.py"

echo "## requirements"
cat "$LT/requirements.txt"

echo "## pip: face_alignment / face_recognition / gdown"
python - <<'PY'
for m in ["face_alignment", "face_recognition", "gdown", "mmpose", "mediapipe"]:
    try:
        mod = __import__(m)
        print("OK", m, getattr(mod, "__file__", ""))
    except Exception as e:
        print("NO", m, type(e).__name__, e)
PY
