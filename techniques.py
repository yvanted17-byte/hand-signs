"""Remembers your last signs and finds techniques in them."""
from collections import Counter, deque

# All times are in seconds
HOLD_TIME = 0.25  # hold a sign this long, then it counts
MAX_PAUSE = 3     # after this time without a new sign we forget all signs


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
        self.pictures = deque()                   # time and sign of the last pictures
        self.history = deque(maxlen=5)            # signs that really count
        self.steady_sign = ""                     # the sign you make right now
        self.last_time = 0                        # time of the last new sign

    def update(self, sign, now):
        """Call this for every picture. Returns a new sign, or "" if nothing is new."""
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
        if best == "":
            return ""

        self.history.append(best)
        self.last_time = now
        return best
