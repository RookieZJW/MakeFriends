#!/usr/bin/env bash
# 诊断：检查 RTMP 扩展、模型路径引用、HF 仓库文件清单
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
LT=/root/autodl-tmp/LiveTalking

echo "## python"
which python; python -V

echo "## rtmp_streaming"
cd "$LT" && python -c "import rtmp_streaming; print('rtmp ok:', rtmp_streaming.__file__)" 2>&1 | tail -3

echo "## utils.py load_all_model"
sed -n '1,40p' "$LT/avatars/musetalk/utils/utils.py"

echo "## preprocessing.py head"
sed -n '1,60p' "$LT/avatars/musetalk/utils/preprocessing.py"

echo "## HF repo files"
HF_ENDPOINT=https://hf-mirror.com python - <<'PY'
from huggingface_hub import list_repo_files
fs = list_repo_files("TMElyralab/MuseTalk")
print("total", len(fs))
for f in fs:
    if not f.startswith(".git"):
        print(f)
PY
