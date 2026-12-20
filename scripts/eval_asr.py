"""ASR evaluation: WER, end-of-speech-to-transcript delay, paired comparison.

Manifest format:
{
  "configs": [
    {"name": "fine-tuned", "records": [
      {"ref": "reference transcript", "hyp": "recognizer transcript", "delay_ms": 260}
    ]}
  ],
  "baseline": "name of the baseline config to compare against"
}
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stats import bootstrap_mean, paired_bootstrap_diff  # noqa: E402


def tokens(text: str) -> list[str]:
    return text.lower().strip().split()


def levenshtein(a: list[str], b: list[str]) -> int:
    prev = list(range(len(b) + 1))
    for i, ai in enumerate(a, start=1):
        cur = [i]
        for j, bj in enumerate(b, start=1):
            cost = 0 if ai == bj else 1
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost))
        prev = cur
    return prev[-1]


def wer_record(ref: str, hyp: str) -> tuple[float, int]:
    r, h = tokens(ref), tokens(hyp)
    if not r:
        return 0.0, 0
    return levenshtein(r, h) / len(r), len(r)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    args = ap.parse_args()

    data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    baseline = data.get("baseline")
    rng = np.random.default_rng(42)

    per_config: dict[str, dict] = {}
    for cfg in data["configs"]:
        name = cfg["name"]
        per_item_wer, delays, errors, total = [], [], 0, 0
        for rec in cfg["records"]:
            w, n = wer_record(rec["ref"], rec["hyp"])
            per_item_wer.append(w)
            delays.append(float(rec["delay_ms"]))
            errors += int(round(w * n))
            total += n
        per_item_wer = np.array(per_item_wer)
        delays = np.array(delays)

        # Overall WER = total errors / total reference tokens.
        overall_wer = errors / total if total else 0.0
        _, lo_w, hi_w = bootstrap_mean(per_item_wer, rng=rng)
        mean_delay, lo_d, hi_d = bootstrap_mean(delays, rng=rng)
        per_config[name] = {
            "wer": overall_wer,
            "wer_ci": (lo_w, hi_w),
            "delays": delays,
            "records": cfg["records"],
            "mean_delay": mean_delay,
            "delay_ci": (lo_d, hi_d),
        }

    print(f"{'config':<28}{'WER':>9}{'95% CI':>18}{'delay ms':>12}{'95% CI':>18}")
    for name, c in per_config.items():
        print(f"{name:<28}{c['wer']*100:>8.2f}% "
              f"[{c['wer_ci'][0]*100:5.2f},{c['wer_ci'][1]*100:5.2f}] "
              f"{c['mean_delay']:>10.0f} "
              f"[{c['delay_ci'][0]:5.0f},{c['delay_ci'][1]:5.0f}]")

    if baseline and baseline in per_config:
        base = per_config[baseline]
        base_wer = np.array([wer_record(r["ref"], r["hyp"])[0] for r in base["records"]])
        for name, c in per_config.items():
            if name == baseline:
                continue
            own_wer = np.array([wer_record(r["ref"], r["hyp"])[0] for r in c["records"]])
            w_diff, w_lo, w_hi = paired_bootstrap_diff(own_wer, base_wer, rng=rng)
            d_diff, d_lo, d_hi = paired_bootstrap_diff(c["delays"], base["delays"],
                                                        rng=rng)
            print(f"\n{name} vs {baseline}:")
            print(f"  WER difference {w_diff*100:+.2f} pp "
                  f"[{w_lo*100:+.2f},{w_hi*100:+.2f}]")
            print(f"  delay difference {d_diff:+.0f} ms "
                  f"[{d_lo:+.0f},{d_hi:+.0f}]")


if __name__ == "__main__":
    main()
