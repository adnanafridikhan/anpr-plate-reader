import numpy as np
import pytest

from anpr.imageio import BadImage, decode_image
from anpr.reader import annotate, clean_text
from tests.conftest import fake_result

BLANK = np.zeros((100, 200, 3), dtype=np.uint8)


def test_clean_text_removes_padding_and_spaces():
    assert clean_text("ab 12_345__") == "AB12345"


def test_confident_plate_is_read(reader, fake):
    fake.results = [fake_result("AB12345", [0.99] * 7)]
    (p,) = reader.read(BLANK)
    assert p.text == "AB12345" and p.status == "read"
    assert p.box == (10, 20, 110, 60)


def test_one_weak_character_makes_plate_uncertain(reader, fake):
    fake.results = [fake_result("AB12345", [0.99] * 6 + [0.40])]
    (p,) = reader.read(BLANK)
    assert p.status == "uncertain"
    assert p.min_char_confidence == pytest.approx(0.40)


def test_threshold_is_inclusive(reader, fake):
    fake.results = [fake_result("A1", [0.60, 0.60])]
    assert reader.read(BLANK)[0].status == "read"


def test_no_detection_gives_empty_list(reader, fake):
    fake.results = []
    assert reader.read(BLANK) == []


def test_empty_text_and_missing_ocr_are_skipped(reader, fake):
    fake.results = [fake_result("___", [0.9] * 3),
                    type("R", (), {"ocr": None, "detection": None})()]
    assert reader.read(BLANK) == []


def test_best_detection_comes_first(reader, fake):
    fake.results = [fake_result("LOW111", [0.9] * 6, det=0.5),
                    fake_result("TOP222", [0.9] * 6, det=0.95)]
    assert [p.text for p in reader.read(BLANK)] == ["TOP222", "LOW111"]


def test_annotate_draws_on_a_copy(reader, fake):
    fake.results = [fake_result("AB12345", [0.99] * 7)]
    plates = reader.read(BLANK)
    out = annotate(BLANK, plates)
    assert out.shape == BLANK.shape
    assert out.any() and not BLANK.any()      # original untouched, copy has drawings


def test_decode_rejects_bad_files():
    with pytest.raises(BadImage):
        decode_image(b"")
    with pytest.raises(BadImage):
        decode_image(b"not an image at all")
    with pytest.raises(BadImage):
        decode_image(b"x" * 100, max_bytes=50)
