"""Measure accuracy and speed on generated (fake) plate photos.

    python scripts/evaluate_synthetic.py            # 60 photos, writes docs/results.json

IMPORTANT: these are computer-made photos. They are easier than real street photos,
so the numbers show the pipeline works, not how it performs on real traffic.
"""

import json
import platform
import random
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import onnxruntime  # noqa: E402

from anpr.reader import PlateReader  # noqa: E402
from anpr.synth import make_scene, random_plate_text  # noqa: E402

N = 60


def main():
    reader = PlateReader()
    reader.read(make_scene("AB 12345", 999))   # warm-up, not counted
    rng = random.Random(7)
    rows = {"easy": [], "hard": []}
    for i in range(N):
        kind = "hard" if i % 2 else "easy"
        text = random_plate_text(rng)
        img = make_scene(text, 1000 + i, hard=(kind == "hard"))
        t = time.perf_counter()
        plates = reader.read(img)
        ms = (time.perf_counter() - t) * 1000
        got = plates[0].text if plates else None
        rows[kind].append({"expected": text.replace(" ", ""), "got": got, "ms": ms,
                           "found": bool(plates), "exact": got == text.replace(" ", "")})

    def summary(items):
        return {
            "photos": len(items),
            "plate_found_pct": round(100 * sum(r["found"] for r in items) / len(items), 1),
            "exact_match_pct": round(100 * sum(r["exact"] for r in items) / len(items), 1),
            "median_ms": round(statistics.median(r["ms"] for r in items)),
            "p95_ms": round(sorted(r["ms"] for r in items)[int(0.95 * (len(items) - 1))]),
        }

    out = {
        "note": "Generated photos only (easy = straight and clean, hard = tilted, blurred, noisy).",
        "machine": platform.platform(),
        "python": platform.python_version(),
        "onnxruntime": onnxruntime.__version__,
        "easy": summary(rows["easy"]),
        "hard": summary(rows["hard"]),
        "misses": [r for k in rows for r in rows[k] if not r["exact"]],
    }
    Path(__file__).resolve().parent.parent.joinpath("docs", "results.json").write_text(
        json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("machine", "easy", "hard")}, indent=2))
    print("misses:", len(out["misses"]))


if __name__ == "__main__":
    main()
