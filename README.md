# hand-gesture-image-trigger

Real-time hand gesture recognition using MediaPipe + OpenCV that displays custom images per gesture — including ASL "I Love You" sign support.

## Demo

Point your hand at the webcam → the app detects your gesture and instantly shows the matching image in a separate window.

| Gesture | Fingers up | Image file |
|---|---|---|
| ✌️ Peace | Index + Middle | `peace.jpg` |
| 👍 Thumbs Up | Thumb only | `thumbs_up.jpg` |
| 🖐 Open Hand | All 5 | `open_hand.jpg` |
| ✊ Fist | None | `fist.jpg` |
| ☝️ One | Index only | `one.jpg` |
| 👌 OK | Thumb + Index pinched, rest up | `ok.jpg` |
| 🤟 I Love You | Thumb + Index + Pinky | `i_love_you_i.jpg` + `i_love_you_love.jpg` + `i_love_you_you.jpg` |

> **I Love You** is the ASL (American Sign Language) deaf sign — when detected, **3 images are displayed side by side**.

## Requirements

- Python 3.9+
- Webcam

## Installation

```bash
git clone https://github.com/your-username/hand-gesture-image-trigger.git
cd hand-gesture-image-trigger

pip install -r requirements.txt
```

## Usage

```bash
python hand_tracker.py
```

Press **Q** to quit.

## Adding Your Own Images

Place `.jpg` images in the `images/` folder matching the filenames in the table above.

If an image file is missing, a dark placeholder is shown automatically — so the app always runs even without images.

To generate all placeholders at once:

```bash
python create_placeholder_images.py
```

### Customizing gestures

Edit `GESTURE_IMAGE_MAP` at the top of `hand_tracker.py`:

```python
GESTURE_IMAGE_MAP = {
    "peace":      "peace.jpg",
    "i_love_you": ["i_love_you_i.jpg", "i_love_you_love.jpg", "i_love_you_you.jpg"],
    # add more gestures here ...
}
```

- **Single image:** use a string filename
- **Multiple images (displayed side by side):** use a list of filenames

## Project Structure

```
hand-gesture-image-trigger/
├── hand_tracker.py              # Main app
├── create_placeholder_images.py # Utility to generate placeholder images
├── requirements.txt
└── images/                      # Place your gesture images here
    ├── peace.jpg
    ├── thumbs_up.jpg
    ├── open_hand.jpg
    ├── fist.jpg
    ├── one.jpg
    ├── ok.jpg
    ├── i_love_you_i.jpg
    ├── i_love_you_love.jpg
    ├── i_love_you_you.jpg
    └── none.jpg
```

## Tech Stack

- [MediaPipe](https://developers.google.com/mediapipe) — hand landmark detection
- [OpenCV](https://opencv.org/) — webcam capture & display
- [NumPy](https://numpy.org/) — image array processing
