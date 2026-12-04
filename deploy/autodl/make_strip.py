"""把说话帧的嘴部区域拼成对比图，检查口型变化。"""
from PIL import Image

base = r"E:\TraePorject\make-friends\deploy\autodl"
names = ["000", "008", "012", "016"]
# 嘴部区域（720x1280 画面中）
box = (250, 540, 560, 760)
tiles = []
for n in names:
    im = Image.open(f"{base}\\talk_{n}.png").convert("RGB").crop(box)
    tiles.append(im.resize((310 * 2, 220 * 2), Image.LANCZOS))
w, h = tiles[0].size
sheet = Image.new("RGB", (w * len(tiles), h), "black")
for i, t in enumerate(tiles):
    sheet.paste(t, (i * w, 0))
sheet.save(f"{base}\\mouth_strip.png")
print("saved", sheet.size)

# 同时导出一张半尺寸全画面，便于看构图
full = Image.open(f"{base}\\talk_012.png").convert("RGB").resize((360, 640), Image.LANCZOS)
full.save(f"{base}\\talk_full_small.png")
print("ok")
