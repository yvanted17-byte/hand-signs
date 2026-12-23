"""Finds out which sign a hand makes."""
import math


def distance(a, b):
    """Return how many pixels are between two dots."""
    return math.hypot(a[0] - b[0], a[1] - b[1])
