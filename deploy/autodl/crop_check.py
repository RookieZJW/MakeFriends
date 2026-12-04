"""截取右下角/左上角区域，用于确认水印精确位置（临时脚本）。"""
from PIL import Image

p = r"E:\TraePorject\make-friends\deploy\autodl\avatar_cutout.png"
im = Image.open(p).convert("RGB")

# 右下角
r = im.crop((950, 2250, 1440, 2560)).resize((980, 620), Image.LANCZOS)
r.save(r"E:\TraePorject\make-friends\deploy\autodl\wm_bottom.png")
# 左上角
l = im.crop((0, 0, 500, 400)).resize((750, 600), Image.LANCZOS)
l.save(r"E:\TraePorject\make-friends\deploy\autodl\wm_top.png")
print("saved")
