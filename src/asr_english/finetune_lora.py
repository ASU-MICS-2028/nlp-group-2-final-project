"""E3: fine-tune Whisper-small with LoRA on a small AfriSpeech clinical training set (PLAN E3, ADR-1).

LoRA = freeze the original weights and train only small add-on matrices inside the attention layers.
Plain training loop (no Trainer) so every step can be explained:
  for each batch: audio -> log-mel features, text -> token ids, forward pass, loss, backward, optimizer step.

Input : a manifest.csv from `python -m manifest.make_manifest --e3-train --out data/e3-train`
Output: <out>/ (the merged model, loadable by evaluation.run_eval --model <out>) and <out>.train.txt (loss log).
        Model files are git-ignored; never commit them.

Run:
  PYTHONPATH=src .venv/bin/python -m asr_english.finetune_lora data/e3-train/manifest.csv --out data/e3-lora
"""

from __future__ import annotations

import argparse
import random
import time
from pathlib import Path

BASE_MODEL = "openai/whisper-small"
SAMPLE_RATE = 16_000
# Regex: attention q/v projections inside the decoder only. The encoder stays frozen, so autograd skips the
# (expensive) encoder backward pass. A speed choice for the 2-day sprint; we report it as a limitation.
DECODER_ONLY_TARGETS = r".*decoder.*\.(q_proj|v_proj)"


def pick_device() -> str:
    import torch

    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def make_batches(rows: list[dict], batch_size: int, seed: int, epoch: int) -> list[list[dict]]:
    """Shuffle with a seed that depends on the epoch, then cut into batches. Same seed -> same batches."""
    order = list(rows)
    random.Random(seed + epoch).shuffle(order)
    return [order[i : i + batch_size] for i in range(0, len(order), batch_size)]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="LoRA fine-tune Whisper-small on a manifest (E3).")
    parser.add_argument("manifest")
    parser.add_argument("--out", required=True, help="folder for the merged model (git-ignored, e.g. data/e3-lora)")
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--rank", type=int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--decoder-only", action="store_true", help="LoRA in the decoder only (much faster)")
    parser.add_argument("--max-steps", type=int, help="stop early (smoke test)")
    args = parser.parse_args(argv)

    import soundfile as sf
    import torch
    from peft import LoraConfig, get_peft_model
    from transformers import WhisperForConditionalGeneration, WhisperProcessor

    from evaluation.run_eval import load_manifest

    torch.manual_seed(args.seed)
    device = pick_device()
    rows = load_manifest(args.manifest)
    print(f"{len(rows)} training clips, device {device}, seed {args.seed}")

    processor = WhisperProcessor.from_pretrained(BASE_MODEL, language="english", task="transcribe")
    model = WhisperForConditionalGeneration.from_pretrained(BASE_MODEL)
    model.config.forced_decoder_ids = None
    model.generation_config.forced_decoder_ids = None
    config = LoraConfig(r=args.rank, lora_alpha=2 * args.rank, target_modules=DECODER_ONLY_TARGETS if args.decoder_only else ["q_proj", "v_proj"], lora_dropout=0.05)
    peft_model = get_peft_model(model, config)
    peft_model.print_trainable_parameters()
    peft_model.to(device).train()
    optimizer = torch.optim.AdamW([p for p in peft_model.parameters() if p.requires_grad], lr=args.lr)

    log: list[str] = [f"model {BASE_MODEL} rank {args.rank} lr {args.lr} epochs {args.epochs} bs {args.batch_size} "
                      f"decoder_only {args.decoder_only} seed {args.seed} clips {len(rows)} device {device}"]
    step, start = 0, time.perf_counter()
    for epoch in range(args.epochs):
        for batch in make_batches(rows, args.batch_size, args.seed, epoch):
            audio = []
            for row in batch:
                samples, rate = sf.read(row["audio_path"], dtype="float32")  # load_manifest made it a full path
                if rate != SAMPLE_RATE:
                    raise ValueError(f"{row['audio_path']}: sample rate {rate}, expected {SAMPLE_RATE}")
                audio.append(samples[: 30 * SAMPLE_RATE])  # Whisper reads 30 s windows
            features = processor.feature_extractor(audio, sampling_rate=SAMPLE_RATE, return_tensors="pt").input_features
            labels = processor.tokenizer([r["reference"] for r in batch], padding=True, return_tensors="pt")
            label_ids = labels.input_ids.masked_fill(labels.attention_mask == 0, -100)  # -100 = ignore padding
            # The tokenizer already starts each text with <|startoftranscript|>; the model shifts labels itself,
            # so we drop that first token from the labels (standard Whisper fine-tuning recipe).
            if (label_ids[:, 0] == model.config.decoder_start_token_id).all():
                label_ids = label_ids[:, 1:]
            out = peft_model(input_features=features.to(device), labels=label_ids.to(device))
            out.loss.backward()
            optimizer.step()
            optimizer.zero_grad()
            step += 1
            line = f"epoch {epoch} step {step} loss {out.loss.item():.4f} elapsed {time.perf_counter() - start:.0f}s"
            log.append(line)
            if step % 5 == 0 or step == 1:
                print(line, flush=True)
            if args.max_steps and step >= args.max_steps:
                break
        if args.max_steps and step >= args.max_steps:
            break

    merged = peft_model.merge_and_unload()  # fold the add-on matrices into the base weights
    merged.save_pretrained(args.out)
    processor.save_pretrained(args.out)
    Path(f"{args.out}.train.txt").write_text("\n".join(log) + "\n", encoding="utf-8")
    print(f"saved merged model to {args.out}; log {args.out}.train.txt")


if __name__ == "__main__":
    main()
