"""Runs the REAL models on generated photos. Skipped if the models cannot be loaded (offline)."""

import pytest

from anpr.reader import PlateReader
from anpr.synth import make_scene


@pytest.fixture(scope="module")
def real_reader():
    try:
        return PlateReader()
    except Exception as err:  # no internet / models missing
        pytest.skip(f"models not available: {err}")


@pytest.mark.parametrize("text,seed,hard", [("AB 12345", 1, False), ("XK 7731", 5, True)])
def test_reads_generated_plates(real_reader, text, seed, hard):
    plates = real_reader.read(make_scene(text, seed, hard))
    assert plates, "no plate found"
    assert plates[0].text == text.replace(" ", "")


def test_plain_picture_has_no_plate(real_reader):
    import numpy as np
    assert real_reader.read(np.full((480, 640, 3), 127, np.uint8)) == []
