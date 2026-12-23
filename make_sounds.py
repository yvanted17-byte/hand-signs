"""Makes the sound effects with maths. You only need this to change them.

Start it with: python make_sounds.py
"""
import wave
from pathlib import Path

import numpy as np

FOLDER = Path(__file__).parent / "sounds"
RATE = 44100  # numbers per second

random = np.random.default_rng(7)


def seconds(length):
    """The time of every number in the sound, from 0 to length."""
    return np.arange(int(length * RATE)) / RATE


def noise(length):
    """Random numbers sound like "shhh"."""
    return random.uniform(-1, 1, int(length * RATE))


def darker(sound, amount):
    """The average of neighbours removes high tones. A bigger amount is darker."""
    for _ in range(2):
        sound = np.convolve(sound, np.ones(amount) / amount, "same")
    return sound / np.abs(sound).max()


def add(sound, extra, start):
    """Mix another sound into a sound, starting at this second."""
    first = int(start * RATE)
    part = sound[first:first + len(extra)]
    part += extra[:len(part)]


def save(name, sound):
    """Save the sound as a wav file."""
    fade = int(0.03 * RATE)
    sound[-fade:] *= np.linspace(1, 0, fade)  # no click at the end
    sound = np.tanh(2 * sound / np.abs(sound).max())  # makes quiet parts louder
    sound = sound / np.abs(sound).max() * 0.9
    FOLDER.mkdir(exist_ok=True)
    with wave.open(str(FOLDER / f"{name}.wav"), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((sound * 32767).astype("<i2").tobytes())
    print(f"sounds/{name}.wav")


def sign():
    """A fast swish and a short clap."""
    t = seconds(0.25)
    swish = darker(noise(0.25), 8) * np.exp(-((t - 0.07) / 0.03) ** 2)
    clap = noise(0.12) * np.exp(-seconds(0.12) * 60)
    add(swish, clap, 0.11)
    return swish


if __name__ == "__main__":
    for make in (sign,):
        save(make.__name__, make())
