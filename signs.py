"""Finds out which sign a hand makes."""
import math

# CHANGE YOUR SIGNS HERE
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
