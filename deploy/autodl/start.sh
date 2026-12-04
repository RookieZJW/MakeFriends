#!/usr/bin/env bash
# 启动数字人链路：SRS(19350/18080) + LiveTalking(18010) + Nginx 网关(6006/6008)
set -uo pipefail

BASE=/root/autodl
LT=/root/autodl-tmp/LiveTalking
SRS=/root/autodl-tmp/srs/trunk/objs/srs
PY=/root/miniconda3/bin/python
mkdir -p "$BASE/log" "$BASE/run"

# 环境变量：DOUBAO_API_KEY / TTS_VOICE
[ -f "$BASE/env.sh" ] && source "$BASE/env.sh"

pkill -f "objs/srs" 2>/dev/null
pkill -f "app.py --model musetalk" 2>/dev/null
sleep 1

# SRS 的 pid / html 目录是相对工作目录的，必须在 trunk 下启动
cd /root/autodl-tmp/srs/trunk
rm -f ./objs/srs.pid
nohup "$SRS" -c "$BASE/srs.conf" > "$BASE/log/srs.log" 2>&1 &
sleep 2

cd "$LT"
export DOUBAO_API_KEY="${DOUBAO_API_KEY:?请在 $BASE/env.sh 写入 DOUBAO_API_KEY}"
nohup "$PY" app.py \
  --model musetalk \
  --avatar_id partner \
  --transport rtmp \
  --push_url rtmp://127.0.0.1:19350/live/stream0 \
  --tts doubao \
  --REF_FILE "${TTS_VOICE:-zh_female_qinqienv_uranus_bigtts}" \
  --listenport 18010 \
  --fps 25 \
  --batch_size 8 \
  > "$BASE/log/livetalking.log" 2>&1 &
echo $! > "$BASE/run/livetalking.pid"

sleep 3
if pgrep -f "nginx-gw.conf" > /dev/null 2>&1; then
  nginx -c "$BASE/nginx-gw.conf" -s reload
else
  nginx -c "$BASE/nginx-gw.conf"
fi

echo "LiveTalking API : http://127.0.0.1:18010"
echo "HTTP-FLV       : http://127.0.0.1:18080/live/stream0.flv"
echo "公网入口       : AutoDL 控制台「自定义服务」-> 6006"
