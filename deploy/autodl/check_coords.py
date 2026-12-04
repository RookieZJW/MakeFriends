"""检查 avatar 的 coords/mask_coords 是否越过画面边界。"""
import pickle

base = r"E:\TraePorject\make-friends\deploy\autodl"
with open(base + r"\coords.pkl", "rb") as f:
    coords = pickle.load(f)
with open(base + r"\mask_coords.pkl", "rb") as f:
    mask_coords = pickle.load(f)

print("coords", len(coords), "sample", coords[:3])
print("mask_coords", len(mask_coords), "sample", mask_coords[:3])

W, H = 720, 1280
bad = 0
for i, ((x1, y1, x2, y2), box) in enumerate(zip(coords, mask_coords)):
    xs, ys, xe, ye = box
    if xs < 0 or ys < 0 or xe > W or ye > H:
        bad += 1
        if bad <= 8:
            print(f"#{i} face=({x1},{y1},{x2},{y2}) crop=({xs},{ys},{xe},{ye})")
print("out-of-bounds crop boxes:", bad)

smin = min(min(c[0], c[1]) for c in coords)
print("min face coord", smin)
print("coord ranges x1", min(c[0] for c in coords), max(c[0] for c in coords),
      "y1", min(c[1] for c in coords), max(c[1] for c in coords),
      "x2", max(c[2] for c in coords), "y2", max(c[3] for c in coords))
