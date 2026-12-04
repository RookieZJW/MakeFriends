"""构建 MuseTalk avatar（不依赖 face_alignment / S3FD 权重）。

等价于 avatars/musetalk/genavatar.py，但人脸关键点改用 dlib(face_recognition)，
避免 adrianbulat.com 的慢速权重下载。
"""
import argparse
import glob
import json
import os
import pickle
import shutil
import sys

sys.path.insert(0, os.getcwd())

import cv2
import numpy as np
import torch
from tqdm import tqdm

from avatars.musetalk.utils.blending import get_image_prepare_material
from avatars.musetalk.utils.utils import load_all_model
from avatars.musetalk.utils.face_parsing import FaceParsing


def create_dir(p):
    os.makedirs(p, exist_ok=True)


def video2imgs(vid_path, save_path, cut_frame=10000000):
    cap = cv2.VideoCapture(vid_path)
    count = 0
    while count <= cut_frame:
        ret, frame = cap.read()
        if not ret:
            break
        cv2.imwrite(f"{save_path}/{count:08d}.png", frame)
        count += 1
    return count


def build_coords(img_list, bbox_shift, placeholder=(0.0, 0.0, 0.0, 0.0)):
    import face_recognition

    coords = []
    frames = []
    for p in tqdm(img_list):
        frame = cv2.imread(p)
        if frame is None:
            continue
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        locs = face_recognition.face_locations(rgb, number_of_times_to_upsample=1)
        marks = face_recognition.face_landmarks(rgb, face_locations=locs) if locs else []
        if not marks:
            coords.append(placeholder)
            frames.append(frame)
            continue
        lm = marks[0]
        pts = np.array(
            lm["chin"] + lm["left_eyebrow"] + lm["right_eyebrow"] + lm["nose_bridge"]
            + lm["nose_tip"] + lm["left_eye"] + lm["right_eye"] + lm["top_lip"] + lm["bottom_lip"]
        ).astype(np.int32)
        half_face_coord = pts[29].copy()
        if bbox_shift != 0:
            half_face_coord[1] = bbox_shift + half_face_coord[1]
        half_face_dist = np.max(pts[:, 1]) - half_face_coord[1]
        upper_bond = max(0, half_face_coord[1] - half_face_dist)
        x1, y1 = int(np.min(pts[:, 0])), int(upper_bond)
        x2, y2 = int(np.max(pts[:, 0])), int(np.max(pts[:, 1]))
        if y2 - y1 <= 0 or x2 - x1 <= 0 or x1 < 0:
            t, r, b, l = locs[0]
            coords.append((l, t, r, b))
        else:
            coords.append((x1, y1, x2, y2))
        frames.append(frame)
    return coords, frames


def generate_avatar(video_path, avatar_id, save_path="./data/avatars", bbox_shift=0,
                    extra_margin=10, parsing_mode="jaw", version="v15"):
    root = os.path.join(save_path, avatar_id)
    full = os.path.join(root, "full_imgs")
    mask_dir = os.path.join(root, "mask")
    if os.path.isdir(root):
        shutil.rmtree(root)
    create_dir(full)
    create_dir(mask_dir)

    with open(os.path.join(root, "avator_info.json"), "w") as f:
        json.dump({"avatar_id": avatar_id, "video_path": video_path, "bbox_shift": bbox_shift}, f)

    ext = os.path.splitext(video_path)[1].lower()
    if ext in (".mp4", ".mkv", ".flv", ".avi", ".mov"):
        n = video2imgs(video_path, full)
        print("frames:", n, flush=True)
    else:
        shutil.copyfile(video_path, os.path.join(full, os.path.basename(video_path)))

    img_list = sorted(glob.glob(os.path.join(full, "*.*")))
    print("extracting landmarks...", flush=True)
    coord_list, frame_list = build_coords(img_list, bbox_shift)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    vae_local, unet_local, pe_local = load_all_model(device=device)
    vae_local.vae = vae_local.vae.half().to(device)
    fp_local = FaceParsing(left_cheek_width=90, right_cheek_width=90) if version == "v15" else FaceParsing()

    latents = []
    for idx, (bbox, frame) in enumerate(tqdm(list(zip(coord_list, frame_list)))):
        if tuple(bbox) == (0.0, 0.0, 0.0, 0.0):
            continue
        x1, y1, x2, y2 = bbox
        if version == "v15":
            y2 = min(y2 + extra_margin, frame.shape[0])
            coord_list[idx] = [x1, y1, x2, y2]
        crop = frame[y1:y2, x1:x2]
        crop = cv2.resize(crop, (256, 256), interpolation=cv2.INTER_LANCZOS4)
        latents.append(vae_local.get_latents_for_unet(crop))

    mask_coords = []
    for i, frame in enumerate(tqdm(frame_list)):
        cv2.imwrite(os.path.join(full, f"{i:08d}.png"), frame)
        x1, y1, x2, y2 = coord_list[i]
        mask, crop_box = get_image_prepare_material(frame, [x1, y1, x2, y2], fp=fp_local,
                                                    mode=parsing_mode if version == "v15" else "raw")
        cv2.imwrite(os.path.join(mask_dir, f"{i:08d}.png"), mask)
        mask_coords.append(crop_box)

    with open(os.path.join(root, "mask_coords.pkl"), "wb") as f:
        pickle.dump(mask_coords, f)
    with open(os.path.join(root, "coords.pkl"), "wb") as f:
        pickle.dump(coord_list, f)
    torch.save(latents, os.path.join(root, "latents.pt"))
    print("avatar done:", root, "frames:", len(frame_list), "latents:", len(latents), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--avatar_id", default="partner")
    ap.add_argument("--save_path", default="data/avatars")
    ap.add_argument("--version", default="v15", choices=["v1", "v15"])
    ap.add_argument("--bbox_shift", type=int, default=0)
    ap.add_argument("--extra_margin", type=int, default=10)
    ap.add_argument("--parsing_mode", default="jaw")
    a = ap.parse_args()
    generate_avatar(a.file, a.avatar_id, a.save_path, a.bbox_shift, a.extra_margin,
                    a.parsing_mode, a.version)
