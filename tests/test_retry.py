import numpy as np



def test_retries_with_margins_when_nothing_found(fake, reader):

    from tests.conftest import fake_result
    calls = []
    real = fake.predict

    def predict(frame):
        calls.append(frame.shape)
        return [] if len(calls) == 1 else [fake_result("A12345", [0.9] * 6, box=(300, 200, 500, 260))]

    fake.predict = predict
    plates = reader.read(np.full((100, 400, 3), 200, np.uint8))
    assert len(calls) == 2 and calls[1] == (250, 600, 3)
    assert plates[0].box == (200, 125, 400, 100)  # moved back, clipped to the image
