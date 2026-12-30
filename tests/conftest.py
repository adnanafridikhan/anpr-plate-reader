from types import SimpleNamespace

import numpy as np
import pytest
from fastapi.testclient import TestClient

from anpr.reader import PlateReader
from anpr.server import create_app


class FakeALPR:
    """Stands in for the real models: returns whatever the test puts in `results`."""

    def __init__(self):
        self.results = []

    def predict(self, frame):
        assert isinstance(frame, np.ndarray)
        return self.results


def fake_result(text, confs, det=0.9, box=(10, 20, 110, 60)):
    return SimpleNamespace(
        ocr=SimpleNamespace(text=text, confidence=confs),
        detection=SimpleNamespace(confidence=det, bounding_box=SimpleNamespace(
            x1=box[0], y1=box[1], x2=box[2], y2=box[3])),
    )


@pytest.fixture()
def fake():
    return FakeALPR()


@pytest.fixture()
def reader(fake):
    return PlateReader(alpr=fake)


@pytest.fixture()
def client(reader):
    return TestClient(create_app(reader))
