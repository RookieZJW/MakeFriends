import numpy as np
import cv2

def get_image_blending(image,face,face_box,mask_array,crop_box):
    body = image
    h, w = body.shape[:2]
    x, y, x1, y1 = face_box
    ox, oy, ex, ey = crop_box

    # crop_box 可能超出画面（人脸较大/贴近画面边缘时），先裁剪到画面范围，
    # mask 同步平移，避免 blendLinear 尺寸不匹配
    x_s, y_s = max(0, int(ox)), max(0, int(oy))
    x_e, y_e = min(w, int(ex)), min(h, int(ey))
    if (x_s, y_s, x_e, y_e) != (ox, oy, ex, ey):
        mx, my = x_s - ox, y_s - oy
        mask_array = mask_array[my:my+(y_e-y_s), mx:mx+(x_e-x_s)]

    face_large = body[y_s:y_e, x_s:x_e].copy()
    face_large[y-y_s:y1-y_s, x-x_s:x1-x_s]=face

    mask_image = cv2.cvtColor(mask_array,cv2.COLOR_BGR2GRAY)
    mask_image = (mask_image/255).astype(np.float32)

    body[y_s:y_e, x_s:x_e] = cv2.blendLinear(face_large,body[y_s:y_e, x_s:x_e],mask_image,1-mask_image)
    return body
