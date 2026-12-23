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


def tone(frequency, length):
    """A tone. The frequency can be one number or change over time."""
    frequency = np.broadcast_to(frequency, int(length * RATE))
    return np.sin(2 * np.pi * np.cumsum(frequency) / RATE)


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


def fire():
    """A flame: a dark roar, a lighter hiss and small cracks."""
    t = seconds(2.4)
    volume = np.minimum(t / 0.12, 1) * np.exp(-t * 1.3)
    flicker = 1 + 0.5 * darker(noise(2.4), 2000)
    sound = darker(noise(2.4), 40) + 0.8 * darker(noise(2.4), 12)
    sound += 0.3 * darker(noise(2.4), 3) + 0.3 * tone(70 + 90 * np.exp(-t * 5), 2.4)
    sound *= volume * flicker
    for start in random.uniform(0.2, 2.1, 35):
        crack = noise(0.02) * np.exp(-seconds(0.02) * 300)
        add(sound, crack * random.uniform(0.1, 0.4), start)
    return sound


def lightning():
    """Many fast electric chirps and a thunder at the end."""
    sound = np.zeros(int(2.4 * RATE))
    for start in np.arange(0, 1.4, 0.035):
        t = seconds(0.03)
        chirp = tone(random.uniform(3000, 6500) * np.exp(-t * 25), 0.03)
        spark = chirp * 0.5 + noise(0.03) * 0.5
        add(sound, spark * np.exp(-t * 70) * (0.3 + 0.5 * start), start)
    t = seconds(1.0)
    thunder = darker(noise(1.0), 25) + 0.5 * noise(1.0) * np.exp(-t * 18)
    add(sound, thunder * np.exp(-t * 4) * 1.3, 1.4)
    return sound


def wind():
    """Two fast cuts through the air."""
    sound = np.zeros(int(1.5 * RATE))
    for start, amount in ((0, 14), (0.4, 9)):
        t = seconds(0.9)
        volume = np.exp(-((t - 0.2) / 0.09) ** 2) + 0.25 * np.exp(-t * 4)
        whistle = tone(500 + 1400 * np.exp(-((t - 0.2) / 0.12) ** 2), 0.9)
        cut = darker(noise(0.9), amount) + 0.25 * whistle
        add(sound, cut * volume, start)
    return sound


def clones():
    """Three times "poof"."""
    sound = np.zeros(int(1.2 * RATE))
    for start, loud in ((0, 0.7), (0.16, 0.8), (0.34, 1)):
        t = seconds(0.6)
        puff = darker(noise(0.6), 9) * np.exp(-t * 9)
        pop = tone(90 + 330 * np.exp(-t * 40), 0.6) * np.exp(-t * 22)
        add(sound, (puff + pop) * loud, start)
    return sound


def energy():
    """A tone that gets higher and louder, and then a big boom."""
    sound = np.zeros(int(3.0 * RATE))
    t = seconds(1.5)
    wobble = 1 + 0.4 * np.sin(2 * np.pi * (6 + 8 * t) * t)
    charge = tone(200 * 2 ** (t * 1.8), 1.5) + 0.6 * tone(300 * 2 ** (t * 1.8), 1.5)
    charge += 0.5 * darker(noise(1.5), 7)
    add(sound, charge * wobble * (t / 1.5) ** 2 * 0.5, 0)
    t = seconds(1.5)
    boom = tone(50 + 200 * np.exp(-t * 7), 1.5) + 1.2 * darker(noise(1.5), 14)
    add(sound, boom * np.exp(-t * 3) * 1.2, 1.5)
    return sound


def sparkle():
    """Small bells, one higher than the other."""
    sound = np.zeros(int(1.2 * RATE))
    for number, frequency in enumerate((1568, 2093, 2637, 3136, 4186)):
        t = seconds(0.8)
        bell = tone(frequency, 0.8) + 0.3 * tone(frequency * 2.76, 0.8)
        add(sound, bell * np.exp(-t * 7), number * 0.07)
    return sound


def shock():
    """A dramatic "dun!"."""
    t = seconds(1.4)
    sound = np.zeros(len(t))
    for frequency in (146.8, 220, 293.7, 349.2, 440):
        for overtone in range(1, 13):
            sound += tone(frequency * overtone, 1.4) * np.exp(-t * overtone / 3) / overtone
    sound *= np.exp(-t * 2.5)
    add(sound, tone(60 + 200 * np.exp(-t * 20), 1.4) * np.exp(-t * 7) * 4, 0)
    return sound


if __name__ == "__main__":
    for make in (sign, fire, lightning, wind, clones, energy, sparkle, shock):
        save(make.__name__, make())
