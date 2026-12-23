"""Loads and plays the songs and sounds."""
from pathlib import Path

import numpy as np
import pygame

from techniques import TECHNIQUES

MUSIC = Path(__file__).parent / "musics"   # the songs for the signs
SOUNDS = Path(__file__).parent / "sounds"  # the sounds for the techniques

# CHANGE YOUR SONGS HERE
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
