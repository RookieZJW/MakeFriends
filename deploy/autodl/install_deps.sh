#!/usr/bin/env bash
# 安装 LiveTalking Python 依赖 + 人脸检测依赖（不动 torch）
set -uo pipefail
export PATH=/root/miniconda3/bin:$PATH
mkdir -p /root/autodl/log
L=/root/autodl/log/pip.log
: > "$L"
cd /root/autodl-tmp/LiveTalking

echo "[1] requirements.txt" >> "$L"
pip install -r requirements.txt >> "$L" 2>&1
echo "rc=$?" >> "$L"

echo "[2] huggingface_hub / dlib / face_recognition" >> "$L"
pip install -q huggingface_hub dlib-bin face_recognition_models click >> "$L" 2>&1
echo "rc=$?" >> "$L"
pip install -q face_recognition --no-deps >> "$L" 2>&1
echo "rc=$?" >> "$L"

echo "[3] face_alignment(供 LiveTalking 内部引用) + 依赖" >> "$L"
pip install -q "face-alignment==1.3.5" --no-deps >> "$L" 2>&1
pip install -q numba scikit-image pandas python_speech_features >> "$L" 2>&1
echo "rc=$?" >> "$L"

echo "[4] 校验" >> "$L"
python - <<'PY' >> "$L" 2>&1
import importlib
for m in ["torch", "cv2", "numpy", "scipy", "transformers", "diffusers", "flask",
          "librosa", "soundfile", "einops", "edge_tts", "huggingface_hub",
          "dlib", "face_recognition", "numba", "skimage"]:
    try:
        mod = importlib.import_module(m)
        print("OK ", m, getattr(mod, "__version__", ""))
    except Exception as e:
        print("NO ", m, type(e).__name__, str(e)[:80])
import torch
print("torch", torch.__version__, "cuda", torch.cuda.is_available())
PY
echo "ALL_DONE" >> "$L"
