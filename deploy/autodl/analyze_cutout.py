"""分析抠像人物图，给人像构图取景提供依据（临时脚本）。"""
import numpy as np
from PIL import Image

p = r"E:\TraePorject\make-friends\deploy\autodl\avatar_cutout.png"
im = Image.open(p).convert("RGBA")
a = np.array(im)
H, W = a.shape[:2]
print("shape", W, H)

alpha = a[:, :, 3]
mask = alpha > 25
ys, xs = np.where(mask)
print("alpha bbox", xs.min(), ys.min(), xs.max(), ys.max())
print("person size", xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)

for y in range(0, H, 200):
    row = mask[y]
    idx = np.where(row)[0]
    if len(idx):
        print(f"y={y:4d} alpha x=[{idx.min():4d},{idx.max():4d}] w={idx.max()-idx.min():4d} coverage={len(idx)/W:.2f}")
    else:
        print(f"y={y:4d} empty")

# 底部水印：人物区域内接近白色的像素（水印是半透明白字）
bottom = a[int(H * 0.90):, :, :3].astype(np.int16)
bright = (bottom.min(axis=2) > 185)
ys2, xs2 = np.where(bright)
if len(ys2):
    print("bright(in person area, bottom 10%) bbox",
          xs2.min(), ys2.min() + int(H * 0.90), xs2.max(), ys2.max() + int(H * 0.90),
          "count", len(ys2))

# 头顶位置（alpha 顶部附近每行的宽度）
for y in range(ys.min(), ys.min() + 60, 10):
    idx = np.where(mask[y])[0]
    print(f"head y={y} width={idx.max()-idx.min() if len(idx) else 0}")

# 底部每行宽度
for y in range(H - 120, H, 20):
    idx = np.where(mask[y])[0]
    print(f"bottom y={y} x=[{idx.min() if len(idx) else -1},{idx.max() if len(idx) else -1}] w={idx.max()-idx.min() if len(idx) else 0}")
