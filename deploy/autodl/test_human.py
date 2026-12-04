"""远程自测：驱动数字人说话 + 抓取直播帧。"""
import subprocess
import sys
import time

import requests

BASE = "http://127.0.0.1:18010"
FLV = "http://127.0.0.1:18080/live/stream0.flv"


def post(path, payload):
    r = requests.post(BASE + path, json=payload, timeout=10)
    print(path, r.status_code, r.text[:200], flush=True)
    return r


def grab(name):
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", FLV, "-frames:v", "1", f"/root/autodl/{name}.png"],
        capture_output=True, timeout=30,
    )
    print("grab", name, flush=True)


text = sys.argv[1] if len(sys.argv) > 1 else "你好，我是你的AI伙伴，很高兴见到你。"

grab("frame_idle")
post("/human", {
    "sessionid": "0",
    "type": "echo",
    "text": text,
    "interrupt": True,
    "tts": {"ref_file": "zh_female_qinqienv_uranus_bigtts"},
})
time.sleep(1.2)
post("/is_speaking", {"sessionid": "0"})
grab("frame_talk1")
time.sleep(1.0)
grab("frame_talk2")
post("/is_speaking", {"sessionid": "0"})
