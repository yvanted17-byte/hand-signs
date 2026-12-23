# Hand Signs

Make hand signs in front of your webcam, one after the other, and start a technique with sound, like a ninja in an anime.

## Start

You need a webcam and Python 3.10 to 3.14.

```
git clone https://github.com/yvanted17-byte/hand-signs.git
cd hand-signs
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python hands.py
```

The first start needs internet, because the program downloads the hand model (8 MB).

Press **Q** or close the window to stop.

## Techniques

| Technique | Signs, one after the other |
|---|---|
| FIRE BLAST | FIST → PEACE → OPEN HAND |
| LIGHTNING | PEACE → ROCK → POINTING |
| WIND SLASH | THREE → FIST → ROCK |
| CLONES | PEACE with both hands |
| ENERGY BALL | FIST with both hands → OPEN HAND with both hands |

- Hold every sign for about half a second. You hear a short sound when it counts.
- After 3 seconds without a new sign you have to start again.
- For techniques with one hand, keep the other hand out of the picture.
- For techniques with both hands, leave some space between your hands.

## Signs

| Sign | Straight fingers |
|---|---|
| FIST ✊ | none |
| OPEN HAND ✋ | index, middle, ring, little |
| POINTING ☝️ | index |
| PEACE ✌️ | index, middle |
| THREE | index, middle, ring |
| ROCK 🤘 | index, little |
| THUMB 👍 | thumb |
| CALL 🤙 | thumb, little |

## Use your own sounds

Put an mp3, ogg or wav file into the `sounds` folder and give it the name of the sound you want to replace. For example, `fire.mp3` is played instead of `fire.wav`.

To give a sign its own sound, add it to `SIGN_SOUNDS` in `audio.py`:

```python
"ROCK": "guitar",  # plays sounds/guitar.mp3
```

## Make your own technique

Add it to `TECHNIQUES` in `techniques.py`:

```python
"ICE STORM": {
    "signs": ["OPEN HAND", "THREE", "PEACE + PEACE"],
    "sound": "ice",  # plays sounds/ice.mp3
    "color": (255, 200, 150),
},
```

## How it works

| File | What it does |
|---|---|
| `hands.py` | Reads the camera, finds the 21 dots of each hand and draws everything |
| `signs.py` | Checks which fingers are straight and finds the sign |
| `techniques.py` | Remembers your last signs and finds techniques in them |
| `audio.py` | Loads and plays the sounds |
| `make_sounds.py` | Made the sounds in `sounds` with maths |
