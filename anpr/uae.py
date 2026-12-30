"""UAE plate format check on top of the plain text the OCR gives.

What it does: split the text into the code (letters, if any) and the number,
and say if it fits a UAE style. What it does NOT do: it does not read Arabic,
and it does not guess the emirate (that comes from the plate's colour, logo and
Arabic name, not from the letters). Treat the result as a format hint.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

_LETTER_CODE = re.compile(r"^([A-Z]{1,2})(\d{1,5})$")
_NUMBER_ONLY = re.compile(r"^\d{1,5}$")
_MERGED = re.compile(r"^\d{6,7}$")
_DIGIT_FIX = str.maketrans({"O": "0", "I": "1"})


@dataclass
class UaePlate:
    valid: bool
    code: str | None = None      # e.g. "A" on a Dubai-style plate
    number: str | None = None    # up to 5 digits
    corrected: bool = False      # we fixed O->0 or I->1 in the digits
    note: str = ""

    def to_dict(self) -> dict:
        return {"valid": self.valid, "code": self.code, "number": self.number,
                "corrected": self.corrected, "note": self.note}


def parse_uae(text: str) -> UaePlate:
    t = "".join(ch for ch in (text or "").upper() if ch.isalnum())
    if not t:
        return UaePlate(False, note="empty text")
    m = _LETTER_CODE.match(t)
    if m:
        return UaePlate(True, m.group(1), m.group(2))
    if _NUMBER_ONLY.match(t):
        return UaePlate(True, None, t, note="number only (code may be missing or on another line)")
    if _MERGED.match(t):
        return UaePlate(True, None, t, note="code digits and number are joined; cannot split safely")
    # one repair: letters at the front, then digits with O/I mistakes
    m = re.match(r"^([A-Z]{1,2}?)([0-9OI]{1,5})$", t)
    if m and any(c.isdigit() for c in m.group(2)):
        digits = m.group(2).translate(_DIGIT_FIX)
        return UaePlate(True, m.group(1), digits, corrected=True, note="fixed O/I in the number")
    return UaePlate(False, note="does not look like a UAE plate (letters then up to 5 digits)")
