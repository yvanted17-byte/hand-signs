# Hand Signs

Make hand signs in front of your webcam, one after the other, and start a technique with sound, like a ninja in an anime. Every sign also plays its own song.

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

- Hold every sign for about half a second. You hear its song when it counts.
- After 3 seconds without a new sign you have to start again.
- For techniques with one hand, keep the other hand out of the picture.
- For techniques with both hands, leave some space between your hands.

## Signs and songs

| Sign | Straight fingers | Song |
|---|---|---|
| FIST ✊ | none | Beethoven, Symphony No. 5, as a trap beat |
| OPEN HAND ✋ | index, middle, ring, little | Richard Strauss, Also sprach Zarathustra |
| POINTING ☝️ | index | Rossini, William Tell Overture, as electro |
| PEACE ✌️ | index, middle | Beethoven, Ode to Joy, as reggae |
| THREE | index, middle, ring | Johann Strauss II, The Blue Danube (a waltz: 1, 2, 3) |
| ROCK 🤘 | index, little | Grieg, In the Hall of the Mountain King, as metal |
| THUMB 👍 | thumb | Scott Joplin, The Entertainer |
| CALL 🤙 | thumb, little | Francisco Tárrega, Gran Vals, on a phone |

## Use your own songs

1. Put your song into the `musics` folder, for example `mysong.mp3`.
2. Open `audio.py` and change the line of the sign in `SONGS`:

```python
"CALL":      {"file": "mysong.mp3",    "start": 45, "length": 10},
```

This plays 10 seconds of the song and begins at second 45.

You can also change the sounds of the techniques. Put a file with the same name into the `sounds` folder. For example, `fire.mp3` is played instead of `fire.wav`.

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
| `audio.py` | Loads and plays the songs and sounds |
| `musics` | The songs for the signs |
| `sounds` | The sounds for the techniques |
