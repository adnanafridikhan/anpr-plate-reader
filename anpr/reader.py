"""Find number plates in a photo and read their text.

Two small pre-trained ONNX models do the work (through the `fast-alpr` package):
  1. a YOLO detector finds where the plate is,
  2. an OCR model reads the characters in the crop.
Everything runs on the CPU. No photo is stored and no plate text is logged.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import cv2
import numpy as np

# A plate is "read" when every character is at least this sure, else "uncertain".
DEFAULT_MIN_CHAR_CONF = 0.60


@dataclass
class Plate:
    text: str                       # e.g. "AB12345" (upper case, no spaces)
    confidence: float               # average OCR confidence over the characters (0-1)
    min_char_confidence: float      # the weakest character (0-1)
    detection_confidence: float     # how sure the detector is that this is a plate (0-1)
    box: tuple[int, int, int, int]  # x1, y1, x2, y2 in pixels
    status: str                     # "read" or "uncertain"

    def to_dict(self) -> dict:
        d = asdict(self)
        d["box"] = list(self.box)
        for k in ("confidence", "min_char_confidence", "detection_confidence"):
            d[k] = round(float(d[k]), 4)
        return d


def clean_text(text: str) -> str:
    """Upper case, drop padding and spaces."""
    return "".join(ch for ch in text.upper() if ch.isalnum())


class PlateReader:
    def __init__(self, alpr=None, min_char_conf: float = DEFAULT_MIN_CHAR_CONF,
                 detector_conf: float = 0.4):
        if alpr is None:
            from fast_alpr import ALPR  # imported late: loading the models takes a few seconds

            alpr = ALPR(detector_conf_thresh=detector_conf)
        self._alpr = alpr
        self.min_char_conf = min_char_conf

    def read(self, image_bgr: np.ndarray) -> list[Plate]:
        """Return the plates found in a BGR image, best detection first.

        If nothing is found, try once more with grey margins around the image.
        This helps with pictures that are only a plate (no car around it),
        because the detector expects a plate inside a scene.
        """
        plates = self._read_once(image_bgr)
        if plates:
            return plates
        h, w = image_bgr.shape[:2]
        px, py = int(w * 0.25), int(h * 0.75)
        padded = cv2.copyMakeBorder(image_bgr, py, py, px, px, cv2.BORDER_CONSTANT, value=(110, 110, 110))
        plates = self._read_once(padded)
        for p in plates:
            x1, y1, x2, y2 = p.box
            p.box = (max(0, x1 - px), max(0, y1 - py), min(w, x2 - px), min(h, y2 - py))
        return plates

    def _read_once(self, image_bgr: np.ndarray) -> list[Plate]:
        plates: list[Plate] = []
        for res in self._alpr.predict(image_bgr):
            if res.ocr is None:
                continue
            text = clean_text(res.ocr.text)
            if not text:
                continue
            conf = res.ocr.confidence
            chars = [float(c) for c in conf] if isinstance(conf, (list, tuple, np.ndarray)) else [float(conf)]
            if not chars:
                continue
            bb = res.detection.bounding_box
            box = (int(bb.x1), int(bb.y1), int(bb.x2), int(bb.y2))
            weakest = min(chars)
            plates.append(Plate(
                text=text,
                confidence=sum(chars) / len(chars),
                min_char_confidence=weakest,
                detection_confidence=float(res.detection.confidence),
                box=box,
                status="read" if weakest >= self.min_char_conf else "uncertain",
            ))
        plates.sort(key=lambda p: p.detection_confidence, reverse=True)
        return plates


def annotate(image_bgr: np.ndarray, plates: list[Plate]) -> np.ndarray:
    """Draw a box and the text on a copy of the image (green = read, orange = uncertain)."""
    out = image_bgr.copy()
    for p in plates:
        colour = (60, 180, 60) if p.status == "read" else (0, 140, 255)
        x1, y1, x2, y2 = p.box
        cv2.rectangle(out, (x1, y1), (x2, y2), colour, 3)
        label = f"{p.text} {p.confidence * 100:.0f}%"
        scale = max(0.6, out.shape[1] / 1400)
        (tw, th), base = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, scale, 2)
        top = max(0, y1 - th - base - 6)
        cv2.rectangle(out, (x1, top), (x1 + tw + 8, top + th + base + 6), colour, -1)
        cv2.putText(out, label, (x1 + 4, top + th + 2), cv2.FONT_HERSHEY_SIMPLEX, scale,
                    (255, 255, 255), 2, cv2.LINE_AA)
    return out
