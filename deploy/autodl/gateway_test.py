"""验证 AutoDL 单端口网关：/、/live/、/lt/ 三条路径是否都通。"""
import requests

BASE = "http://127.0.0.1:6006"

r = requests.get(BASE + "/", timeout=6)
print("root", r.status_code, r.text[:80].replace("\n", " "))

r = requests.get(BASE + "/live/stream0.flv", stream=True, timeout=8)
chunk = next(r.iter_content(1024))
print("flv", r.status_code, r.headers.get("Content-Type"), "first_bytes", len(chunk))

r = requests.post(BASE + "/lt/is_speaking", json={"sessionid": "0"}, timeout=6)
print("lt", r.status_code, r.text[:120])

r = requests.options(BASE + "/lt/human", timeout=6)
print("cors-options", r.status_code, r.headers.get("Access-Control-Allow-Origin"))
