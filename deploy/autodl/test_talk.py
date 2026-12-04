"""远程自测：录一段直播并按 2fps 抽帧，检查口型与画面。"""
import subprocess
import time

import requests

BASE = "http://127.0.0.1:18010"
FLV = "http://127.0.0.1:18080/live/stream0.flv"

TEXT = "你好呀，我是你的AI伙伴。今天过得怎么样？我一直在等你来跟我聊天呢。"

rec = subprocess.Popen(
    ["ffmpeg", "-y", "-loglevel", "error", "-i", FLV, "-t", "9",
     "-vf", "fps=2", "-start_number", "0", "/root/autodl/talk_%03d.png"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
time.sleep(1.0)
r = requests.post(BASE + "/human", json={
    "sessionid": "0", "type": "echo", "text": TEXT, "interrupt": True,
    "tts": {"ref_file": "zh_female_qinqienv_uranus_bigtts"},
}, timeout=30)
print("human", r.status_code, r.text[:160], flush=True)
for i in range(7):
    time.sleep(1)
    s = requests.post(BASE + "/is_speaking", json={"sessionid": "0"}, timeout=10)
    print(i + 1, "s", s.text[:100], flush=True)
rec.wait()
print("done", flush=True)
