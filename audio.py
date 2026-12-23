"""Loads and plays the sounds."""
from pathlib import Path

import pygame

from techniques import TECHNIQUES

FOLDER = Path(__file__).parent / "sounds"


def load_sounds():
    """Load all files from the sounds folder. fire.mp3 is used instead of fire.wav."""
    sounds = {}
    try:
        pygame.mixer.init()
    except pygame.error:
        print("No speaker found, so there is no sound.")
        return sounds

    for ending in ("wav", "ogg", "mp3"):
        for file in FOLDER.glob(f"*.{ending}"):
            try:
                sounds[file.stem] = pygame.mixer.Sound(file)
            except pygame.error:
                print(f"I can not open sounds/{file.name}. Is it a real {ending} file?")

    needed = {technique["sound"] for technique in TECHNIQUES.values()}
    for name in sorted(needed - sounds.keys()):
        print(f"Missing sound: sounds/{name}.wav or sounds/{name}.mp3")
    return sounds
