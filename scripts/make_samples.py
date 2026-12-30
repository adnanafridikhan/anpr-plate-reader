"""Write a few generated sample photos into sample_images/."""

import sys
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anpr.synth import make_scene  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "sample_images"
OUT.mkdir(exist_ok=True)
for name, text, seed, hard in [("sample_clean.jpg", "AB 12345", 1, False),
                               ("sample_tilted.jpg", "XK 7731", 5, True),
                               ("sample_blurry.jpg", "D 48215", 9, True)]:
    cv2.imwrite(str(OUT / name), make_scene(text, seed, hard), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("wrote", name)
