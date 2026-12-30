import cv2
import numpy as np

from tests.conftest import fake_result


def jpg_bytes(h=120, w=240):
    ok, buf = cv2.imencode(".jpg", np.full((h, w, 3), 128, np.uint8))
    assert ok
    return buf.tobytes()


def post(client, data, ctype="image/jpeg", name="car.jpg"):
    return client.post("/api/read", files={"file": (name, data, ctype)})


def test_health_and_home_page(client):
    assert client.get("/api/health").json()["status"] == "ok"
    page = client.get("/")
    assert page.status_code == 200 and "Number plate reader" in page.text


def test_reads_a_plate(client, fake):
    fake.results = [fake_result("AB12345", [0.99] * 7)]
    r = post(client, jpg_bytes())
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == 1 and body["message"] == "Plate read."
    assert body["plates"][0]["text"] == "AB12345"
    assert body["plates"][0]["status"] == "read"
    assert body["annotatedImage"].startswith("data:image/jpeg;base64,")


def test_uncertain_plate_message(client, fake):
    fake.results = [fake_result("AB12345", [0.99] * 6 + [0.3])]
    body = post(client, jpg_bytes()).json()
    assert body["plates"][0]["status"] == "uncertain"
    assert "uncertain" in body["message"]


def test_no_plate_is_not_an_error(client, fake):
    fake.results = []
    r = post(client, jpg_bytes())
    assert r.status_code == 200
    assert r.json()["count"] == 0 and "No number plate" in r.json()["message"]


def test_rejects_non_image_type(client):
    r = post(client, b"hello", ctype="text/plain", name="a.txt")
    assert r.status_code == 400


def test_rejects_fake_image_bytes(client):
    r = post(client, b"this is not a jpeg")
    assert r.status_code == 400


def test_rejects_big_upload(client):
    r = post(client, b"\xff" * (5 * 1024 * 1024 + 10))
    assert r.status_code == 413


def test_rejects_huge_dimensions(client):
    ok, buf = cv2.imencode(".png", np.zeros((10, 7000, 3), np.uint8))
    assert ok
    r = post(client, buf.tobytes(), ctype="image/png", name="wide.png")
    assert r.status_code == 400 and "too large" in r.json()["detail"]


def test_missing_file_field(client):
    assert client.post("/api/read").status_code == 422


def test_response_does_not_leak_into_next_request(client, fake):
    fake.results = [fake_result("AAA111", [0.9] * 6)]
    assert post(client, jpg_bytes()).json()["plates"][0]["text"] == "AAA111"
    fake.results = []
    assert post(client, jpg_bytes()).json()["count"] == 0


def test_api_adds_uae_format(client, fake):
    from tests.conftest import fake_result
    import numpy as np, cv2
    fake.results = [fake_result("A12345", [0.9] * 6)]
    ok, jpg = cv2.imencode(".jpg", np.full((80, 120, 3), 200, np.uint8))
    r = client.post("/api/read", files={"file": ("x.jpg", jpg.tobytes(), "image/jpeg")})
    u = r.json()["plates"][0]["uae"]
    assert u["valid"] and u["code"] == "A" and u["number"] == "12345"
