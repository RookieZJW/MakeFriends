"""补齐 MuseTalk 推理所需模型（在 AutoDL 实例上运行）。

- musetalkV15            <- TMElyralab/MuseTalk
- face-parse-bisent      <- camenduru/MuseTalk（含 79999_iter.pth / resnet18）
- dwpose                 <- camenduru/MuseTalk（genavatar 可选，一并备好）
- sd-vae                 <- stabilityai/sd-vae-ft-mse
- whisper                <- openai/whisper-tiny
"""
import os
import pathlib
import sys

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

from huggingface_hub import snapshot_download

LT = pathlib.Path("/root/autodl-tmp/LiveTalking")
MODELS = LT / "models"
MODELS.mkdir(parents=True, exist_ok=True)


def fetch(repo, dst, allow=None):
    print(f"==> {repo} -> {dst}", flush=True)
    snapshot_download(repo, local_dir=str(dst), allow_patterns=allow, max_workers=8)


fetch("TMElyralab/MuseTalk", MODELS, allow=["musetalkV15/*"])
fetch("camenduru/MuseTalk", MODELS, allow=["face-parse-bisent/*", "dwpose/*"])
fetch("stabilityai/sd-vae-ft-mse", MODELS / "sd-vae")
fetch("openai/whisper-tiny", MODELS / "whisper")

print("\n== 校验 ==", flush=True)
checks = [
    MODELS / "musetalkV15" / "unet.pth",
    MODELS / "musetalkV15" / "musetalk.json",
    MODELS / "sd-vae" / "config.json",
    MODELS / "whisper" / "config.json",
    MODELS / "whisper" / "preprocessor_config.json",
    MODELS / "face-parse-bisent" / "79999_iter.pth",
    MODELS / "face-parse-bisent" / "resnet18-5c106cde.pth",
]
missing = [str(p) for p in checks if not p.exists()]
for p in checks:
    print(("OK  " if p.exists() else "MISS"), p)
print("missing:", missing)
sys.exit(1 if missing else 0)
