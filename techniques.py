"""Remembers your last signs and finds techniques in them."""
from collections import Counter, deque

from signs import SIGNS, join_signs

# CHANGE YOUR TECHNIQUES HERE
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
                    print(f'{name}: there is no sign "{sign}" in signs.py')
        for other in TECHNIQUES:
            if other != name and contains(get_steps(name), get_steps(other)):
                print(f"{name}: all signs of {other} are in it, so {other} may start first")


def print_techniques():
    """Print all techniques, so you know which signs to make."""
    print("Techniques:")
    for name in TECHNIQUES:
        print(f"  {name}: {' > '.join(get_steps(name))}")
