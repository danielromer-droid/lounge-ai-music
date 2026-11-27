# Lounge AI Music (MusicGen)

Generates lounge music locally with Meta's free MusicGen model via Hugging Face `transformers`.
Uses `facebook/musicgen-small` on CPU, or `musicgen-medium` on an NVIDIA GPU with 8 GB+ VRAM.

## Run

```powershell
cd lounge-ai-music/musicgen
.\.venv\Scripts\Activate.ps1
python generate_lounge.py
```

If PowerShell blocks the activate script, run once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
(or skip activation and call `.\.venv\Scripts\python.exe generate_lounge.py`).

## Custom prompt

```powershell
python generate_lounge.py --prompt "deep house lounge, airy pads, soft saxophone, 110 bpm" --seconds 20 --out my_track.wav
```

Options:
- `--prompt` text description of the music (default: chill rhodes lounge, 90 bpm)
- `--seconds` length, default 30, max 30 (1500 tokens)
- `--out` output WAV file, default `lounge_ai_01.wav`
- `--model` force a model, e.g. `facebook/musicgen-medium` (bigger, slower, better)

Each run gives a different result (sampling). The model downloads once into `.hf_cache\` inside this folder.

## Setup

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch torchaudio            # CPU
# NVIDIA GPU: pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
.\.venv\Scripts\python.exe -m pip install transformers scipy accelerate
```

## Sample

[`../samples/lounge_ai_01.wav`](../samples/lounge_ai_01.wav): 30 s with the default prompt, musicgen-small on CPU (about 7.5 minutes to generate).

## Easiest way (Windows)

Double-click `make_track.bat`, type a description of the music, then choose a length. The track is saved as `track_<date_time>.wav` and plays when it's done.
