import cv2
import numpy as np
import pytest

from anpr import cli
from anpr.reader import PlateReader
from tests.conftest import FakeALPR, fake_result


def make_video(path, frames=20):
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (160, 120))
    if not vw.isOpened():
        pytest.skip("this OpenCV build cannot write test videos")
    for i in range(frames):
        vw.write(np.full((120, 160, 3), i * 5, np.uint8))
    vw.release()


def test_video_reads_every_nth_frame_and_keeps_best_per_plate(tmp_path):
    video = tmp_path / "clip.avi"
    make_video(video, frames=20)

    class Scripted(FakeALPR):
        calls = 0

        def predict(self, frame):
            Scripted.calls += 1
            # first read: weak reading of AB12345, later reads: strong
            conf = 0.70 if Scripted.calls == 1 else 0.95
            return [fake_result("AB12345", [conf] * 7)]

    reader = PlateReader(alpr=Scripted())
    res = cli.read_video(reader, video, every=5)
    assert res["frames"] == 20
    assert res["frames_read"] == 4              # frames 0, 5, 10, 15
    assert len(res["plates"]) == 1              # same plate is listed once
    assert res["plates"][0]["confidence"] == pytest.approx(0.95)
    assert res["plates"][0]["frame"] == 5       # the best frame, not the first


def test_unreadable_video_gives_clear_error(tmp_path):
    bad = tmp_path / "bad.mp4"
    bad.write_bytes(b"not a video")
    with pytest.raises(cli.BadImage):
        cli.read_video(PlateReader(alpr=FakeALPR()), bad, every=1)


def test_cli_missing_path_returns_2(capsys):
    assert cli.main(["definitely_not_here.jpg"]) == 2
    assert "Not found" in capsys.readouterr().err
