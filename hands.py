import math
import time
import urllib.request
from collections import Counter, deque
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
import pygame
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ==================== CHANGE YOUR SETTINGS HERE ====================

# SIGNS
# Order: thumb, index, middle, ring, little finger
# 1 = straight, 0 = bent, None = does not matter
SIGNS = {
    "FIST":      (0, 0, 0, 0, 0),
    "OPEN HAND": (None, 1, 1, 1, 1),
    "POINTING":  (None, 1, 0, 0, 0),
    "PEACE":     (None, 1, 1, 0, 0),
    "THREE":     (None, 1, 1, 1, 0),
    "ROCK":      (None, 1, 0, 0, 1),
    "THUMB":     (1, 0, 0, 0, 0),
    "CALL":      (1, 0, 0, 0, 1),
}

# SONGS FOR THE SIGNS
# file: the name of a song in the musics folder
# start: where your part begins, in seconds
# length: how many seconds you want to hear
SONGS = {
    "FIST":      {"file": "fist.mp3",      "start": 0, "length": 12},
    "OPEN HAND": {"file": "open_hand.mp3", "start": 0, "length": 12},
    "POINTING":  {"file": "pointing.mp3",  "start": 0, "length": 12},
    "PEACE":     {"file": "peace.mp3",     "start": 0, "length": 12},
    "THREE":     {"file": "three.mp3",     "start": 0, "length": 12},
    "ROCK":      {"file": "rock.mp3",      "start": 0, "length": 12},
    "THUMB":     {"file": "thumb.mp3",     "start": 0, "length": 12},
    "CALL":      {"file": "call.mp3",      "start": 0, "length": 12},
}

# TECHNIQUES
# signs: the signs you make one after the other ("A + B" = both hands together)
# sound: the name of a file in the sounds folder, without .wav or .mp3
# color: blue, green, red (each from 0 to 255)
TECHNIQUES = {
    "FIRE BLAST": {
        "signs": ["FIST", "PEACE", "OPEN HAND"],
        "sound": "fire",
        "color": (0, 110, 255),
    },
    "LIGHTNING": {
        "signs": ["PEACE", "ROCK", "POINTING"],
        "sound": "lightning",
        "color": (255, 230, 120),
    },
    "WIND SLASH": {
        "signs": ["THREE", "FIST", "ROCK"],
        "sound": "wind",
        "color": (170, 255, 170),
    },
    "CLONES": {
        "signs": ["PEACE + PEACE"],
        "sound": "clones",
        "color": (255, 255, 255),
    },
    "ENERGY BALL": {
        "signs": ["FIST + FIST", "OPEN HAND + OPEN HAND"],
        "sound": "energy",
        "color": (255, 140, 60),
    },
}

# All times are in seconds
HOLD_TIME = 0.25  # hold a sign this long, then it counts
MAX_PAUSE = 3     # after this time without a new sign we forget all signs
SHOW_TIME = 2     # a technique stays on the screen this long

# ===================================================================

TITLE = "Hand signs - press Q to quit"

FOLDER = Path(__file__).parent
MUSIC = FOLDER / "musics"   # the songs for the signs
SOUNDS = FOLDER / "sounds"  # the sounds for the techniques
MODEL = FOLDER / "hand_landmarker.task"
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


# -------------------- Signs --------------------

def distance(a, b):
    """Return how many pixels are between two dots."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


def is_straight(points, tip, joint):
    """A finger is straight if its tip is further from the wrist than its joint."""
    wrist = points[0]
    return distance(points[tip], wrist) > distance(points[joint], wrist)


def is_thumb_straight(points):
    """The thumb moves to the side, so we measure from the little finger."""
    little_finger = points[17]
    return distance(points[4], little_finger) > distance(points[3], little_finger)


def get_fingers(points):
    """Return five numbers (1 = straight, 0 = bent), starting with the thumb."""
    return [
        int(is_thumb_straight(points)),
        int(is_straight(points, 8, 6)),    # index finger
        int(is_straight(points, 12, 10)),  # middle finger
        int(is_straight(points, 16, 14)),  # ring finger
        int(is_straight(points, 20, 18)),  # little finger
    ]


def find_sign(points):
    """Return the name of the sign, or "" if there is no sign like this."""
    fingers = get_fingers(points)
    for name, pattern in SIGNS.items():
        if all(p is None or p == f for p, f in zip(pattern, fingers)):
            return name
    return ""


def join_signs(signs):
    """Make one name for both hands: ["PEACE", "FIST"] becomes "FIST + PEACE"."""
    return " + ".join(sorted(sign for sign in signs if sign))


# -------------------- Techniques --------------------

def get_steps(name):
    """Return the signs of a technique. "B + A" and "A + B" are the same."""
    steps = TECHNIQUES[name]["signs"]
    return [join_signs(s.strip() for s in step.split("+")) for step in steps]


def contains(history, steps):
    """True if all steps are in the history in the right order.

    Other signs in between are allowed, so one mistake does not matter.
    """
    position = 0
    for sign in history:
        if sign == steps[position]:
            position += 1
            if position == len(steps):
                return True
    return False


class TechniqueFinder:
    """Gets the sign of every picture and tells you when a technique is done."""

    def __init__(self):
        longest = max(len(get_steps(name)) for name in TECHNIQUES)
        self.pictures = deque()                   # time and sign of the last pictures
        self.history = deque(maxlen=longest + 2)  # signs that really count
        self.steady_sign = ""                     # the sign you make right now
        self.last_time = 0                        # time of the last new sign
        self.technique = ""                       # the technique on the screen

    def update(self, sign, now):
        """Call this for every picture. Returns a new sign, or "" if nothing is new."""
        if now - self.last_time > SHOW_TIME:
            self.technique = ""
        if now - self.last_time > MAX_PAUSE:
            self.history.clear()

        # Look at all pictures of the last moment. One wrong picture is no problem,
        # because the sign only has to be in 70 % of them.
        self.pictures.append((now, sign))
        while now - self.pictures[0][0] > HOLD_TIME:
            self.pictures.popleft()
        signs = [picture[1] for picture in self.pictures]
        best, count = Counter(signs).most_common(1)[0]
        if count < 0.7 * len(signs) or best == self.steady_sign:
            return ""
        self.steady_sign = best

        # New signs do not count while a technique is on the screen
        if best == "" or self.technique:
            return ""

        self.history.append(best)
        self.last_time = now
        done = [name for name in TECHNIQUES if contains(self.history, get_steps(name))]
        if done:
            self.technique = max(done, key=lambda name: len(get_steps(name)))
            self.history.clear()
        return best


def check_techniques():
    """Print a hint if a technique can not work."""
    for name in TECHNIQUES:
        for step in get_steps(name):
            for sign in step.split(" + "):
                if sign not in SIGNS:
                    print(f'{name}: there is no sign "{sign}" in SIGNS')
        for other in TECHNIQUES:
            if other != name and contains(get_steps(name), get_steps(other)):
                print(f"{name}: all signs of {other} are in it, so {other} may start first")


def print_techniques():
    """Print all techniques, so you know which signs to make."""
    print("Techniques:")
    for name in TECHNIQUES:
        print(f"  {name}: {' > '.join(get_steps(name))}")


# -------------------- Songs and sounds --------------------

def open_file(file):
    """Open a sound file. Returns None if it does not work."""
    name = f"{file.parent.name}/{file.name}"
    if not file.exists():
        print(f"Missing file: {name}")
        return None
    try:
        return pygame.mixer.Sound(file)
    except pygame.error:
        print(f"I can not open {name}. Please use a real mp3, ogg or wav file.")
        return None


def cut(song, start, length):
    """Return only the part of a song that you want to hear."""
    rate = pygame.mixer.get_init()[0]  # how many numbers are one second of sound
    part = pygame.sndarray.array(song)[int(start * rate):int((start + length) * rate)]
    fade = min(rate, len(part))  # the last second gets quieter and quieter
    part[-fade:] = part[-fade:] * np.linspace(1, 0, fade)[:, np.newaxis]
    return pygame.sndarray.make_sound(part)


def load_sounds():
    """Load the songs for the signs and the sounds for the techniques."""
    sounds = {}
    try:
        pygame.mixer.init()
    except pygame.error:
        print("No speaker found, so there is no sound.")
        return sounds

    for sign, song in SONGS.items():
        music = open_file(MUSIC / song["file"])
        if music is None:
            continue
        if song["start"] >= music.get_length():
            seconds = int(music.get_length())
            print(f"{song['file']} has only {seconds} seconds. Use a smaller start.")
            continue
        sounds[sign] = cut(music, song["start"], song["length"])

    # fire.mp3 is used instead of fire.wav
    for ending in ("wav", "ogg", "mp3"):
        for file in SOUNDS.glob(f"*.{ending}"):
            sound = open_file(file)
            if sound is not None:
                sounds[file.stem] = sound

    for technique in TECHNIQUES.values():
        if technique["sound"] not in sounds:
            print(f"Missing sound: sounds/{technique['sound']}.wav or .mp3")
    return sounds


def play_sign(sounds, sign):
    """Play the song of a sign. Both hands together only play a short sound."""
    if sign in sounds:
        pygame.mixer.fadeout(200)  # only one song at the same time
        sounds[sign].play()
    elif "sign" in sounds:
        sounds["sign"].play()


def play_technique(sounds, technique):
    """Stop the song and play the sound of a technique."""
    name = TECHNIQUES[technique]["sound"]
    if name in sounds:
        pygame.mixer.fadeout(200)
        sounds[name].play()


# -------------------- Camera and hands --------------------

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


# -------------------- Drawing --------------------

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


# -------------------- Start --------------------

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
