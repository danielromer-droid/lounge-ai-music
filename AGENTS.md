# AGENTS.md — Lounge AI Music (Lounge Generator)

Instructions for any AI coding agent (Claude, Antigravity, Codex, Copilot…) working in this repo.

## What this project is
A free, open-source procedural lounge / chill music generator. Each `--seed` composes a different track: jazzy chords, Rhodes-style piano, pad, bass, swung drums, an improvised melody, reverb, vinyl crackle. The output is royalty-free.

## Setup
- One script: `lounge_generator.py`. Needs only Python 3 + numpy; ffmpeg is optional, for MP3.
- Run: `python lounge_generator.py --seed 7 --bpm 86 --bars 48 --out lounge.wav`
- `samples/`: example output (`lounge_sunset.mp3` = seed 7, 86 bpm, 48 bars).

## Project rules
- Keep the dependencies to Python 3 + numpy (ffmpeg optional). No paid or online services.
- Use no copyrighted samples or melodies. Everything is generated in code.
- The same seed and settings must keep giving the same track.
- Document new command-line options in `README.md`.

## Rules for all of Daniel's projects (the same in every repo)
- **Free only.** Use free plans and free services. Ask the owner before adding anything paid.
- **No secrets in the repo.** API keys, passwords and tokens go in Cloudflare or GitHub secrets.
- **Keep the owner's private email address out** of the code and the website.
- **Don't break links.** Keep existing URLs, page titles and sitemaps working (Google ranking).
- **`main` is live.** In most repos a push to `main` publishes the site or builds a new app release. Only push work that builds and has been checked.
- **Explain changes simply.** Give a short, plain-language summary of what changed and how to check it.
- **Keep this file current** when the setup changes. Claude reads it through `CLAUDE.md`. Antigravity, Codex and Copilot read `AGENTS.md` directly.
