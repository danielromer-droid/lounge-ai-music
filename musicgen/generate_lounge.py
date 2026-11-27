"""Generate a lounge track with Meta's MusicGen (Hugging Face transformers)."""
import argparse
import os
import time

# Keep downloaded models inside the project folder.
os.environ.setdefault("HF_HOME", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".hf_cache"))

import numpy as np
import scipy.io.wavfile
import torch
from transformers import AutoProcessor, MusicgenForConditionalGeneration

DEFAULT_PROMPT = (
    "smooth chill lounge music, warm rhodes electric piano, soft jazzy chords, "
    "mellow bass, brushed drums, relaxing sunset cafe del mar vibe, 90 bpm"
)


def pick_model() -> str:
    if torch.cuda.is_available():
        vram_gb = torch.cuda.get_device_properties(0).total_memory / 1024**3
        if vram_gb >= 8:
            return "facebook/musicgen-medium"
    return "facebook/musicgen-small"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("--seconds", type=int, default=30)
    parser.add_argument("--out", default="lounge_ai_01.wav")
    parser.add_argument("--model", default=None, help="override, e.g. facebook/musicgen-medium")
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model_id = args.model or pick_model()
    print(f"Device: {device} | Model: {model_id}")

    processor = AutoProcessor.from_pretrained(model_id)
    model = MusicgenForConditionalGeneration.from_pretrained(model_id).to(device)

    inputs = processor(text=[args.prompt], padding=True, return_tensors="pt").to(device)
    max_new_tokens = min(args.seconds * 50, 1500)

    print(f"Generating ~{max_new_tokens / 50:.0f}s of audio...")
    start = time.time()
    with torch.no_grad():
        audio = model.generate(
            **inputs, do_sample=True, guidance_scale=3, max_new_tokens=max_new_tokens
        )
    elapsed = time.time() - start

    rate = model.config.audio_encoder.sampling_rate
    data = audio[0, 0].cpu().float().numpy()
    scipy.io.wavfile.write(args.out, rate=rate, data=data.astype(np.float32))
    print(f"Saved {args.out} ({len(data) / rate:.1f}s at {rate} Hz) in {elapsed:.0f}s")


if __name__ == "__main__":
    main()
