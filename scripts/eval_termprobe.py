"""Term-level round-trip probe: accuracy by term type and overall.

Manifest format:
{"items": [
  {"term": "torque", "type": "word", "correct": true},
  {"term": "1200 rpm", "type": "number_unit", "correct": false}
]}
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from stats import wilson

TYPES = ["word", "compound", "number_unit"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    args = ap.parse_args()

    data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    items = data["items"]

    for t in TYPES:
        group = [x for x in items if x["type"] == t]
        if not group:
            continue
        k = int(sum(bool(x["correct"]) for x in group))
        lo, hi = wilson(k, len(group))
        print(f"{t:<14}{k}/{len(group):<4} {k/len(group)*100:5.1f}% "
              f"[{lo*100:4.1f},{hi*100:4.1f}]")

    k = int(sum(bool(x["correct"]) for x in items))
    lo, hi = wilson(k, len(items))
    print(f"{'overall':<14}{k}/{len(items):<4} {k/len(items)*100:5.1f}% "
          f"[{lo*100:4.1f},{hi*100:4.1f}]")


if __name__ == "__main__":
    main()
