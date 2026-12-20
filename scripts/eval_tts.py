"""TTS evaluation: UTMOS predicted naturalness, round-trip WER, first-packet delay.

UTMOS is a predicted score, not a human MOS. Round-trip WER is the recognizer's WER on
audio synthesized from the reference sentence and transcribed back.

Manifest format:
{
  "configs": [
    {"name": "fine-tuned GPT-SoVits v2",
     "utmos": [4.18, 4.02, ...],
     "records": [{"ref": "sentence", "hyp": "transcribed back", "delay_ms": 320}]}
  ]
}
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stats import bootstrap_mean  # noqa: E402
from eval_asr import wer_record  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    args = ap.parse_args()

    data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    rng = np.random.default_rng(42)

    print(f"{'config':<28}{'UTMOS':>9}{'95% CI':>16}{'RT WER':>10}{'delay ms':>11}")
    for cfg in data["configs"]:
        name = cfg["name"]
        utmos = np.array(cfg["utmos"], dtype=float)
        records = cfg["records"]
        errors, total = 0, 0
        delays = []
        for rec in records:
            w, n = wer_record(rec["ref"], rec["hyp"])
            errors += int(round(w * n))
            total += n
            delays.append(float(rec["delay_ms"]))
        delays = np.array(delays)
        mean_u, lo_u, hi_u = bootstrap_mean(utmos, rng=rng)
        mean_d, lo_d, hi_d = bootstrap_mean(delays, rng=rng)
        rt_wer = errors / total if total else 0.0
        print(f"{name:<28}{mean_u:>9.2f} [{lo_u:4.2f},{hi_u:4.2f}] "
              f"{rt_wer*100:>8.2f}% {mean_d:>8.0f}")


if __name__ == "__main__":
    main()
