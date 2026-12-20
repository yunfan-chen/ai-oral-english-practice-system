"""RAG evaluation: Recall@3, Precision@3, F1, answer accuracy, paired tests.

Benchmark file (S1 questions), list of:
{
  "id": "q001",
  "gold_passages": ["H3-S2", "P12"],
  "taxonomy": "definition"
}

Results file, per framework:
{
  "framework": "proposed",
  "items": [
    {"id": "q001", "retrieved": ["P12", "P14", "P17"],
     "answer_correct": true,
     "cited_passages": ["P12"],
     "faithful": true, "unsupported": false, "attributed": true}
  ]
}

`faithful`, `unsupported`, `attributed` are optional author annotations reported on the
100-item subset; when present they are counted with Wilson intervals.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stats import (wilson, mcnemar_exact, cohen_h, risk_difference,  # noqa: E402
                    paired_bootstrap_diff)


def prf(retrieved: list[str], gold: list[str]) -> tuple[float, float, float]:
    retrieved = set(retrieved)
    gold = set(gold)
    if not retrieved:
        prec = 0.0
    else:
        prec = len(retrieved & gold) / len(retrieved)
    recall = len(retrieved & gold) / len(gold) if gold else 0.0
    if prec + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * prec * recall / (prec + recall)
    return recall, prec, f1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", required=True)
    ap.add_argument("--frameworks", required=True, nargs="+")
    args = ap.parse_args()

    questions = {q["id"]: q for q in json.loads(
        Path(args.benchmark).read_text(encoding="utf-8"))}

    framework_results: dict[str, dict] = {}
    for fp in args.frameworks:
        data = json.loads(Path(fp).read_text(encoding="utf-8"))
        framework = data["framework"]
        rec, prec, f1, correct = [], [], [], []
        faithful, unsupported, attributed = [], [], []
        for it in data["items"]:
            gold = questions[it["id"]]["gold_passages"]
            r, p, f = prf(it["retrieved"], gold)
            rec.append(r)
            prec.append(p)
            f1.append(f)
            correct.append(bool(it["answer_correct"]))
            if "faithful" in it:
                faithful.append(bool(it["faithful"]))
            if "unsupported" in it:
                unsupported.append(bool(it["unsupported"]))
            if "attributed" in it:
                attributed.append(bool(it["attributed"]))
        correct = np.array(correct)
        k = int(correct.sum())
        lo, hi = wilson(k, len(correct))
        framework_results[framework] = {
            "recall": np.mean(rec),
            "precision": np.mean(prec),
            "f1": np.mean(f1),
            "correct": correct,
            "accuracy": k / len(correct),
            "acc_ci": (lo, hi),
            "faithful": faithful,
            "unsupported": unsupported,
            "attributed": attributed,
        }

    print(f"{'framework':<24}{'R@3':>9}{'P@3':>9}{'F1':>9}{'acc':>9}{'95% CI':>16}")
    for name, c in framework_results.items():
        print(f"{name:<24}{c['recall']*100:>8.2f} {c['precision']*100:>8.2f} "
              f"{c['f1']*100:>8.2f} {c['accuracy']*100:>8.2f} "
              f"[{c['acc_ci'][0]*100:5.2f},{c['acc_ci'][1]*100:5.2f}]")

    # Author-annotated answer-level measures, if present.
    for name, c in framework_results.items():
        for label, arr in [("faithful", c["faithful"]), ("unsupported", c["unsupported"]),
                           ("attributed", c["attributed"])]:
            if arr:
                k = int(np.sum(arr))
                lo, hi = wilson(k, len(arr))
                print(f"  {name} {label}: {k}/{len(arr)} "
                      f"({k/len(arr)*100:.1f}%, 95% CI {lo*100:.1f}-{hi*100:.1f})")

    # Paired answer-accuracy comparison against the proposed framework.
    proposed = next((n for n in framework_results if "proposed" in n.lower()), None)
    if proposed and len(framework_results) > 1:
        prop = framework_results[proposed]
        for name, c in framework_results.items():
            if name == proposed:
                continue
            test = mcnemar_exact(prop["correct"], c["correct"])
            h = cohen_h(prop["accuracy"], c["accuracy"])
            rd = risk_difference(prop["correct"], c["correct"])
            print(f"\n{proposed} vs {name}:")
            print(f"  McNemar b={test['b']} c={test['c']} p={test['p']:.3f}")
            print(f"  Cohen's h = {h:.3f}, risk difference = {rd*100:+.2f} pp")


if __name__ == "__main__":
    main()
