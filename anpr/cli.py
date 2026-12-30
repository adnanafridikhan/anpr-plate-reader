"""Command line: read plates from one photo, a folder of photos, or a video file.

    python -m anpr.cli photo.jpg --save out.jpg
    python -m anpr.cli sample_images --json
    python -m anpr.cli clip.mp4 --every 10
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import cv2

from .imageio import BadImage, decode_image
from .reader import PlateReader, annotate
from .uae import parse_uae

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
VIDEO_EXT = {".mp4", ".avi", ".mov", ".mkv"}


def read_video(reader: PlateReader, path: Path, every: int) -> dict:
    """Read every Nth frame; return each distinct plate text with its best confidence."""
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise BadImage(f"Cannot open video: {path.name}")
    best: dict[str, dict] = {}
    best_conf: dict[str, float] = {}   # unrounded, so ties are really ties
    frame_no = used = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if frame_no % every == 0:
            used += 1
            for p in reader.read(frame):
                if p.text not in best or p.confidence > best_conf[p.text]:
                    d = {**p.to_dict(), "uae": parse_uae(p.text).to_dict()}
                    d["frame"] = frame_no
                    best[p.text] = d
                    best_conf[p.text] = p.confidence
        frame_no += 1
    cap.release()
    return {"file": path.name, "frames": frame_no, "frames_read": used,
            "plates": sorted(best.values(), key=lambda d: -d["confidence"])}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Read number plates with small CPU models.")
    ap.add_argument("path", help="a photo, a folder of photos, or a video")
    ap.add_argument("--save", help="save the marked photo here (single photo only)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of plain text")
    ap.add_argument("--every", type=int, default=10, help="video: read every Nth frame (default 10)")
    args = ap.parse_args(argv)

    src = Path(args.path)
    if not src.exists():
        print(f"Not found: {src}", file=sys.stderr)
        return 2

    reader = PlateReader()
    results = []
    if src.suffix.lower() in VIDEO_EXT:
        results.append(read_video(reader, src, max(1, args.every)))
    else:
        files = sorted(f for f in src.iterdir() if f.suffix.lower() in IMAGE_EXT) if src.is_dir() else [src]
        if not files:
            print("No images found.", file=sys.stderr)
            return 2
        for f in files:
            try:
                img = decode_image(f.read_bytes())
            except BadImage as err:
                results.append({"file": f.name, "error": str(err)})
                continue
            t = time.perf_counter()
            plates = reader.read(img)
            ms = round((time.perf_counter() - t) * 1000)
            results.append({"file": f.name, "took_ms": ms, "plates": [{**p.to_dict(), "uae": parse_uae(p.text).to_dict()} for p in plates]})
            if args.save and len(files) == 1:
                cv2.imwrite(args.save, annotate(img, plates))

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            if "error" in r:
                print(f"{r['file']}: ERROR {r['error']}")
                continue
            if not r["plates"]:
                print(f"{r['file']}: no plate found")
            for p in r["plates"]:
                u = p["uae"]
                fmt = (f"UAE format: code {u['code'] or '-'} number {u['number']}" if u["valid"]
                       else "not UAE format")
                print(f"{r['file']}: {p['text']}  ({p['status']}, {p['confidence'] * 100:.0f}%)  [{fmt}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
