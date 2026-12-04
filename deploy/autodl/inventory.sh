#!/bin/bash
echo "== system =="
lsb_release -a 2>/dev/null | head -n 4
which ffmpeg nginx git cmake gcc make apt 2>/dev/null
echo "== disk =="
df -h / /root/autodl-tmp | tail -n 2
echo "== conda python =="
/root/miniconda3/bin/python -V
/root/miniconda3/bin/pip list 2>/dev/null | head -n 40
echo "== torch =="
cat > /tmp/tc.py <<'PY'
import torch
print("torch", torch.__version__, "cuda", torch.cuda.is_available(), torch.version.cuda)
print("device", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "-")
PY
/root/miniconda3/bin/python /tmp/tc.py
echo "== pip config =="
/root/miniconda3/bin/pip config list 2>/dev/null
