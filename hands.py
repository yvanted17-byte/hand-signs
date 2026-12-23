"""Make hand signs in front of your camera to start a technique with sound."""
import time
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

from audio import load_sounds, play_sign, play_technique
from signs import find_sign, join_signs
from techniques import TECHNIQUES, TechniqueFinder, check_techniques, print_techniques

TITLE = "Hand signs - press Q to quit"

MODEL = Path(__file__).parent / "hand_landmarker.task"
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)

# Which dots are linked with a line (every hand has 21 dots, 0 to 20)
LINES = [
    (0, 1), (1, 2), (2, 3), (3, 4),         # thumb
    (0, 5), (5, 6), (6, 7), (7, 8),         # index finger
    (9, 10), (10, 11), (11, 12),            # middle finger
    (13, 14), (14, 15), (15, 16),           # ring finger
    (0, 17), (17, 18), (18, 19), (19, 20),  # little finger
    (5, 9), (9, 13), (13, 17),              # palm
]

# Colors in OpenCV are blue, green, red
GREEN = (0, 255, 0)
RED = (0, 0, 255)
YELLOW = (0, 255, 255)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

FONT = cv2.FONT_HERSHEY_SIMPLEX


def download_model():
    """Download the hand model (8 MB) the first time you start the program."""
    if MODEL.exists():
        return
    print("Downloading the hand model ...")
    part = MODEL.with_suffix(".part")
    urllib.request.urlretrieve(MODEL_URL, part)
    part.rename(MODEL)


def load_model():
    options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=str(MODEL)),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=2,
    )
    return vision.HandLandmarker.create_from_options(options)


def find_hands(model, frame, milliseconds):
    """Return a list of hands. Every hand is a list of 21 dots (x, y) in pixels."""
    height, width = frame.shape[:2]
    # MediaPipe needs red, green, blue, but OpenCV uses blue, green, red
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    result = model.detect_for_video(image, milliseconds)
    return [[(int(p.x * width), int(p.y * height)) for p in hand]
            for hand in result.hand_landmarks]


def draw_hand(frame, points):
    for start, end in LINES:
        cv2.line(frame, points[start], points[end], GREEN, 2)
    for point in points:
        cv2.circle(frame, point, 5, RED, -1)


def write(frame, text, position, size, color):
    """Write text with a black border, so you can read it on every background."""
    x, y = position
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        cv2.putText(frame, text, (x + dx, y + dy), FONT, size, BLACK, 2, cv2.LINE_AA)
    cv2.putText(frame, text, position, FONT, size, color, 2, cv2.LINE_AA)


def draw_history(frame, history):
    """Show your last signs in the top left corner."""
    for number, sign in enumerate(history):
        write(frame, f"{number + 1}. {sign}", (15, 35 + number * 30), 0.7, YELLOW)


def draw_technique(frame, name):
    """Show the name of the technique in big letters at the bottom."""
    height, width = frame.shape[:2]
    size = 2.2
    text_width = cv2.getTextSize(name, FONT, size, 2)[0][0]
    if text_width > 0.9 * width:  # too long, so make it smaller
        size = size * 0.9 * width / text_width
        text_width = 0.9 * width
    x = int((width - text_width) / 2)
    write(frame, name, (x, height - 30), size, TECHNIQUES[name]["color"])


def window_is_open():
    """Return False if somebody closed the window with the X."""
    try:
        return cv2.getWindowProperty(TITLE, cv2.WND_PROP_VISIBLE) >= 1
    except cv2.error:
        return False


def main():
    check_techniques()
    print_techniques()
    download_model()
    model = load_model()
    sounds = load_sounds()
    finder = TechniqueFinder()

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("No camera found. Is another program using it?")
        return

    start = time.monotonic()
    milliseconds = 0
    while True:
        ok, frame = camera.read()
        if not ok:
            print("The camera does not send pictures.")
            break
        frame = cv2.flip(frame, 1)  # like a mirror

        # The time must be bigger for every new picture
        now = time.monotonic() - start
        milliseconds = max(int(now * 1000), milliseconds + 1)

        signs = []
        for points in find_hands(model, frame, milliseconds):
            sign = find_sign(points)
            signs.append(sign)
            draw_hand(frame, points)
            x, y = points[0]
            write(frame, sign, (x - 50, y + 35), 0.8, WHITE)

        new_sign = finder.update(join_signs(signs), now)
        if new_sign and finder.technique:
            play_technique(sounds, finder.technique)
        elif new_sign:
            play_sign(sounds, new_sign)

        draw_history(frame, finder.history)
        if finder.technique:
            draw_technique(frame, finder.technique)

        cv2.imshow(TITLE, frame)
        if cv2.waitKey(1) & 0xFF == ord("q") or not window_is_open():
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
