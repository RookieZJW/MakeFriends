import os

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

from huggingface_hub import HfApi

api = HfApi()

queries = ["face-parsing", "face-parse-bisent", "bisenet face", "MuseTalk", "musetalk"]
seen = set()
for q in queries:
    try:
        models = api.list_models(search=q, limit=20)
    except Exception as e:
        print("ERR", q, e)
        continue
    for m in models:
        mid = m.modelId
        if mid in seen:
            continue
        seen.add(mid)
        print("MODEL", mid)

print("---- probe candidate repos for weight files ----")
candidates = [
    "TMElyralab/MuseTalk",
    "ManyOtherFunctions/face-parse-bisent",
    "bluefoxcreation/FaceParsing",
    "Kijai/MuseTalk_comfy",
    "camenduru/MuseTalk",
    "stabilityai/sd-vae-ft-mse",
    "openai/whisper-tiny",
]
for repo in candidates:
    try:
        fs = api.list_repo_files(repo)
        hits = [f for f in fs if f.endswith(".pth") or "bisenet" in f.lower() or "79999" in f]
        print(repo, "files:", len(fs), "| hits:", hits[:10])
    except Exception as e:
        print(repo, "ERR", type(e).__name__, str(e)[:120])
