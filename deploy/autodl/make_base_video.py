"""用抠像人物图生成「绿幕人物底片视频」（供 MuseTalk 构建 avatar）。

构图原则：按人物 alpha 包围盒整体缩放，让头顶留白 + 人物底边恰好落在画面底边外，
画面内不存在任何横向切边；底部水印区域直接裁掉，不做像素拉伸。
"""
import argparse
import subprocess

import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--img", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--w", type=int, default=720)
    ap.add_argument("--h", type=int, default=1280)
    ap.add_argument("--secs", type=float, default=16)
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--headroom", type=float, default=0.04, help="头顶留白占画面高度比例")
    ap.add_argument("--overscan", type=int, default=26, help="人物底边超出画面的像素（防微动露边）")
    ap.add_argument("--bottom", type=float, default=0.93, help="保留到图片高度的百分比（其下为水印区）")
    ap.add_argument("--preview", default="", help="导出首帧 PNG 路径")
    args = ap.parse_args()

    import face_recognition

    src = cv2.imread(args.img, cv2.IMREAD_UNCHANGED)
    if src is None:
        raise SystemExit(f"读取失败: {args.img}")
    if src.shape[2] == 3:
        src = cv2.cvtColor(src, cv2.COLOR_BGR2BGRA)
    H, W = src.shape[:2]
    bottom = int(H * args.bottom)

    alpha = src[:bottom, :, 3]
    rows = np.where((alpha > 25).any(axis=1))[0]
    cols = np.where((alpha > 25).any(axis=0))[0]
    if not len(rows) or not len(cols):
        raise SystemExit("alpha 为空")
    y_top = int(rows[0])
    x_l, x_r = int(cols[0]), int(cols[-1])
    print(f"src {W}x{H} bottom={bottom} alpha y_top={y_top} x=[{x_l},{x_r}]", flush=True)

    rgb = cv2.cvtColor(src[:bottom, :, :3], cv2.COLOR_BGR2RGB)
    locs = face_recognition.face_locations(rgb, number_of_times_to_upsample=1)
    if locs:
        top, right, bottom_f, left = locs[0]
        cx = (left + right) / 2.0
        print(f"face rect=({left},{top},{right},{bottom_f}) center_x={cx:.0f}", flush=True)
    else:
        cx = (x_l + x_r) / 2.0
        print("未检测到人脸，按 alpha 居中", flush=True)

    headroom = args.h * args.headroom
    s = (args.h + args.overscan - headroom) / float(bottom - y_top)
    crop_w = args.w / s
    crop_h = (args.h + args.overscan) / s
    x0 = cx - crop_w / 2.0
    y0 = y_top - headroom / s
    print(f"scale={s:.3f} crop=({x0:.0f},{y0:.0f},{x0 + crop_w:.0f},{y0 + crop_h:.0f})", flush=True)

    cw, ch = int(round(crop_w)), int(round(crop_h))
    canvas = np.zeros((ch, cw, 4), dtype=np.uint8)
    sx0, sy0 = int(round(x0)), int(round(y0))
    src_x0, src_y0 = max(sx0, 0), max(sy0, 0)
    src_x1, src_y1 = min(sx0 + cw, W), min(sy0 + ch, bottom)
    dst_x0, dst_y0 = src_x0 - sx0, src_y0 - sy0
    if src_x1 > src_x0 and src_y1 > src_y0:
        canvas[dst_y0:dst_y0 + (src_y1 - src_y0), dst_x0:dst_x0 + (src_x1 - src_x0)] = \
            src[src_y0:src_y1, src_x0:src_x1]

    person = cv2.resize(canvas, (args.w, args.h + args.overscan), interpolation=cv2.INTER_AREA)

    green = np.zeros_like(person[:, :, :3])
    green[:] = (0, 255, 0)
    a = person[:, :, 3:4].astype(np.float32) / 255.0
    base = person[:, :, :3].astype(np.float32) * a + green.astype(np.float32) * (1 - a)

    # 人物底边外侧补绿，保证旋转/平移后底边不出绿缝
    base = np.clip(base, 0, 255).astype(np.uint8)

    total = int(args.secs * args.fps)
    writer = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
         "-s", f"{args.w}x{args.h}", "-r", str(args.fps), "-i", "-",
         "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", args.out],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    cx0, cy0 = args.w / 2, args.h * 0.62
    prev = None
    for i in range(total):
        t = i / args.fps
        phase = 2 * np.pi * t / 8.0
        scale = 1.0 + 0.012 * (0.5 - 0.5 * np.cos(phase))
        dx = 6.0 * np.sin(phase * 0.5)
        dy = 2.5 * np.sin(phase + 0.8)
        rot = 0.45 * np.sin(phase * 0.42)
        m = cv2.getRotationMatrix2D((cx0, cy0), rot, scale)
        m[0, 2] += dx
        m[1, 2] += dy
        big = cv2.warpAffine(base, m, (args.w, args.h + args.overscan), flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 255, 0))
        frame = big[:args.h]
        if i == 0:
            prev = frame
        writer.stdin.write(frame.tobytes())
    writer.stdin.close()
    writer.wait()
    if args.preview and prev is not None:
        cv2.imwrite(args.preview, prev)
    print("done ->", args.out, flush=True)


if __name__ == "__main__":
    main()
