"""
Tạo ảnh placeholder màu sắc cho từng gesture
Chạy script này một lần để có ảnh mẫu, sau đó thay bằng ảnh thật.
"""
import cv2
import numpy as np
import os

os.makedirs("images", exist_ok=True)

gestures = {
    "peace":     ((255, 100, 180), "✌ PEACE",     "images/peace.jpg"),
    "thumbs_up": ((50,  200,  50), "👍 THUMBS UP", "images/thumbs_up.jpg"),
    "open_hand": ((50,  150, 255), "🖐 OPEN HAND",  "images/open_hand.jpg"),
    "fist":      ((200,  50,  50), "✊ FIST",       "images/fist.jpg"),
    "one":       ((255, 200,  50), "☝ ONE",         "images/one.jpg"),
    "ok":        ((150,  50, 255), "👌 OK",          "images/ok.jpg"),
    "none":      ((60,   60,  60), "( no gesture )", "images/none.jpg"),
}

W, H = 640, 480

for name, (color, label, path) in gestures.items():
    img = np.zeros((H, W, 3), dtype=np.uint8)

    # Gradient background
    for y in range(H):
        ratio = y / H
        b = int(color[0] * (1 - ratio * 0.6))
        g = int(color[1] * (1 - ratio * 0.6))
        r = int(color[2] * (1 - ratio * 0.6))
        img[y, :] = (b, g, r)

    # Text lớn ở giữa
    text = label.split()[-1]  # chỉ lấy chữ
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 3.5
    thickness = 8
    (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
    x = (W - tw) // 2
    y = (H + th) // 2

    # Shadow
    cv2.putText(img, text, (x+4, y+4), font, scale, (0, 0, 0), thickness + 4)
    cv2.putText(img, text, (x, y), font, scale, (255, 255, 255), thickness)

    # Sub label
    cv2.putText(img, label, (20, H - 25), font, 0.9, (200, 200, 200), 2)

    cv2.imwrite(path, img)
    print(f"  Created: {path}")

print("\nDone! Thay thế các file trong images/ bằng ảnh thật của bạn.")
