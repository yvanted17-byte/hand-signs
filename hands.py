"""Make hand signs in front of your camera."""
import urllib.request
from pathlib import Path

import cv2
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

TITLE = "Hand signs - press Q to quit"

MODEL = Path(__file__).parent / "hand_landmarker.task"
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)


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
        num_hands=1,
    )
    return vision.HandLandmarker.create_from_options(options)


def window_is_open():
    """Return False if somebody closed the window with the X."""
    try:
        return cv2.getWindowProperty(TITLE, cv2.WND_PROP_VISIBLE) >= 1
    except cv2.error:
        return False


def main():
    download_model()
    model = load_model()

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("No camera found. Is another program using it?")
        return

    while True:
        ok, frame = camera.read()
        if not ok:
            print("The camera does not send pictures.")
            break
        frame = cv2.flip(frame, 1)  # like a mirror

        cv2.imshow(TITLE, frame)
        if cv2.waitKey(1) & 0xFF == ord("q") or not window_is_open():
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
