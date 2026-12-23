"""Finds out which sign a hand makes."""
import math


def distance(a, b):
    """Return how many pixels are between two dots."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


def is_straight(points, tip, joint):
    """A finger is straight if its tip is further from the wrist than its joint."""
    wrist = points[0]
    return distance(points[tip], wrist) > distance(points[joint], wrist)
