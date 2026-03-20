"""
Hand Gesture Tracker - MediaPipe + OpenCV
Detects hand gestures and displays corresponding images (single display window)
"""

import cv2
import mediapipe as mp
import numpy as np
import os

# ─── Config ──────────────────────────────────────────────────────────────────
IMAGE_DIR = "images"
IMAGE_WINDOW_SIZE = (480, 360)
WEBCAM_WINDOW_SIZE = (960, 540)

# Map gesture → image filename (str = single image, list = images displayed side by side)
GESTURE_IMAGE_MAP = {
    "peace":       "peace.jpg",
    "thumbs_up":   "thumbs_up.jpg",
    "open_hand":   "open_hand.jpg",
    "fist":        "fist.jpg",
    "one":         "one.jpg",
    "ok":          "ok.jpg",
    "i_love_you":  ["i_love_you_i.jpg", "i_love_you_love.jpg", "i_love_you_you.jpg"],
    "none":        "none.jpg",
}

# ─── Helpers ──────────────────────────────────────────────────────────────────
def ensure_bgr(img):
    if img is None:
        return None
    if len(img.shape) == 2:
        return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 4:
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return img


def load_image(path, size=IMAGE_WINDOW_SIZE):
    """Load image and resize to standard size. Creates placeholder if file not found."""
    if os.path.exists(path):
        img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        img = ensure_bgr(img)
    else:
        # Create dark placeholder with filename as label
        img = np.zeros((size[1], size[0], 3), dtype=np.uint8)
        img[:] = (40, 40, 40)
        name = os.path.splitext(os.path.basename(path))[0].upper()
        cv2.putText(img, name, (size[0]//2 - len(name)*18, size[1]//2),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (100, 200, 255), 4)
        cv2.putText(img, "Place your image in images/", (30, size[1]-30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (150, 150, 150), 1)

    return cv2.resize(img, size)


def load_all_images():
    """Load all images. Multi-image gestures return a list; others return a single image."""
    images = {}
    os.makedirs(IMAGE_DIR, exist_ok=True)
    for gesture, filenames in GESTURE_IMAGE_MAP.items():
        if isinstance(filenames, list):
            images[gesture] = [load_image(os.path.join(IMAGE_DIR, f)) for f in filenames]
        else:
            images[gesture] = load_image(os.path.join(IMAGE_DIR, filenames))
    return images


# ─── Gesture Detection ────────────────────────────────────────────────────────
def fingers_up(hand_landmarks):
    """Returns [thumb, index, middle, ring, pinky] - 1=up, 0=down."""
    lm = hand_landmarks.landmark
    fingers = []

    # Thumb: compare along X axis
    thumb_tip = lm[4]
    thumb_ip  = lm[3]
    fingers.append(1 if thumb_tip.x < thumb_ip.x else 0)

    # Other fingers: compare along Y axis (smaller Y = higher on screen)
    tips   = [8, 12, 16, 20]
    joints = [6, 10, 14, 18]
    for tip, joint in zip(tips, joints):
        fingers.append(1 if lm[tip].y < lm[joint].y else 0)

    return fingers


def classify_gesture(hand_landmarks):
    f = fingers_up(hand_landmarks)
    total = sum(f)

    # I Love You (ASL deaf sign): thumb + index + pinky up, middle + ring down
    if f == [1, 1, 0, 0, 1]:
        return "i_love_you"

    # Peace / V sign: index + middle up, rest down
    if f == [0, 1, 1, 0, 0]:
        return "peace"

    # Thumbs up: only thumb
    if f == [1, 0, 0, 0, 0]:
        return "thumbs_up"

    # Open hand: all fingers up
    if total == 5:
        return "open_hand"

    # Fist: all fingers down
    if total == 0:
        return "fist"

    # One: only index finger
    if f == [0, 1, 0, 0, 0]:
        return "one"

    # OK: thumb + index close together, remaining fingers up
    if f[2] == 1 and f[3] == 1 and f[4] == 1:
        lm = hand_landmarks.landmark
        dist = ((lm[4].x - lm[8].x)**2 + (lm[4].y - lm[8].y)**2) ** 0.5
        if dist < 0.07:
            return "ok"

    return "none"


# ─── Display Helpers ──────────────────────────────────────────────────────────
def build_gesture_frame(img_data, gesture, iw, ih):
    """Build display frame: stacks images horizontally if img_data is a list.
    Returns (frame, total_width).
    """
    if isinstance(img_data, list):
        frame   = np.hstack(img_data)
        total_w = iw * len(img_data)
    else:
        frame   = img_data.copy()
        total_w = iw

    # Draw gesture label in top-left corner
    cv2.rectangle(frame, (0, 0), (total_w, 52), (0, 0, 0), -1)
    cv2.putText(frame, gesture.upper().replace("_", " "), (12, 36),
                cv2.FONT_HERSHEY_SIMPLEX, 0.95, (100, 200, 255), 2)
    return frame, total_w


# ─── Main ─────────────────────────────────────────────────────────────────────
def main():
    print("Hand Gesture Tracker")
    print("   Press Q to quit\n")

    images = load_all_images()

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Cannot open webcam. Please check your connection.")

    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  WEBCAM_WINDOW_SIZE[0])
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, WEBCAM_WINDOW_SIZE[1])

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        model_complexity=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    )
    mp_draw = mp.solutions.drawing_utils
    mp_style = mp.solutions.drawing_styles

    IW, IH = IMAGE_WINDOW_SIZE

    # One webcam window + one gesture image window
    cv2.namedWindow("Webcam",   cv2.WINDOW_NORMAL)
    cv2.namedWindow("Gesture",  cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Webcam",  *WEBCAM_WINDOW_SIZE)
    cv2.resizeWindow("Gesture", IW, IH)
    cv2.moveWindow("Webcam",    0, 50)
    cv2.moveWindow("Gesture",   0, WEBCAM_WINDOW_SIZE[1] + 80)

    # Current gesture state (hand-agnostic)
    current_gesture = "none"

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb   = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        detected_gesture = "none"

        if result.multi_hand_landmarks and result.multi_handedness:
            pairs = zip(result.multi_hand_landmarks, result.multi_handedness)
            for hand_lm, handedness in pairs:
                # Draw landmarks
                mp_draw.draw_landmarks(
                    frame, hand_lm,
                    mp_hands.HAND_CONNECTIONS,
                    mp_style.get_default_hand_landmarks_style(),
                    mp_style.get_default_hand_connections_style(),
                )

                # Use first non-"none" gesture found across any detected hand
                g = classify_gesture(hand_lm)
                if g != "none":
                    detected_gesture = g

        # Update on gesture change
        if detected_gesture != current_gesture:
            current_gesture = detected_gesture
            print(f"  Gesture: {current_gesture}")

        # Build and display gesture frame (resizes window for multi-image gestures)
        img_data = images.get(current_gesture, images["none"])
        gesture_show, total_w = build_gesture_frame(img_data, current_gesture, IW, IH)
        cv2.resizeWindow("Gesture", total_w, IH)

        cv2.imshow("Webcam",  frame)
        cv2.imshow("Gesture", gesture_show)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    hands.close()
    cv2.destroyAllWindows()
    print("Exited.")


if __name__ == "__main__":
    main()
