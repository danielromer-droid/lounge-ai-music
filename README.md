# Lounge Generator

Free, open-source procedural lounge / chill music generator. Needs only Python 3 + numpy (ffmpeg optional for MP3).

```bash
pip install numpy
python lounge_generator.py --seed 7 --bpm 86 --bars 48 --out lounge.wav
ffmpeg -i lounge.wav -b:a 192k lounge.mp3   # optional
```

Each `--seed` composes a different track: jazzy 7th/9th chord progression, Rhodes-style electric piano,
warm pad, sub bass, swung soft drums, an improvised melody, reverb and a touch of vinyl crackle.
The output is yours to use, royalty-free.

## Sample

[`samples/lounge_sunset.mp3`](samples/lounge_sunset.mp3) was generated with `--seed 7 --bpm 86 --bars 48`.
