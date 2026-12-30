"""Safe image loading: size limits, decode errors, huge images."""

import cv2
import numpy as np

MAX_BYTES = 5 * 1024 * 1024   # 5 MB upload limit
MAX_SIDE = 6000               # pixels per side
MIN_SIDE = 16


class BadImage(ValueError):
    """The bytes are not a usable image."""


def decode_image(data: bytes, max_bytes: int = MAX_BYTES, max_side: int = MAX_SIDE) -> np.ndarray:
    """Turn raw bytes into a BGR image, or raise BadImage with a plain message."""
    if not data:
        raise BadImage("The file is empty.")
    if len(data) > max_bytes:
        raise BadImage(f"The image is bigger than {max_bytes // (1024 * 1024)} MB.")
    img = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        raise BadImage("This file is not an image we can read (use JPG or PNG).")
    h, w = img.shape[:2]
    if max(h, w) > max_side:
        raise BadImage(f"The image is too large (more than {max_side} pixels on one side).")
    if min(h, w) < MIN_SIDE:
        raise BadImage("The image is too small.")
    return img
