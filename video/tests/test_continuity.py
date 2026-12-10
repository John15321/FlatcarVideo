import pytest
from PIL import Image, ImageDraw

from video.continuity import handoff_error


def test_handoff_tolerates_encoding_noise_but_rejects_a_missing_subject():
    frame = Image.new("RGB", (320, 180), "#12172B")
    ImageDraw.Draw(frame).rectangle((70, 50, 250, 130), fill="#09BAC8")
    almost = frame.copy()
    ImageDraw.Draw(almost).rectangle((70, 50, 250, 130), fill="#0AB9C7")
    assert 0 < handoff_error(frame, almost) < 1
    blank = Image.new("RGB", frame.size, "#12172B")
    with pytest.raises(ValueError, match="discontinuity"):
        handoff_error(frame, blank)


def test_handoff_rejects_dimension_changes():
    with pytest.raises(ValueError, match="dimensions"):
        handoff_error(Image.new("RGB", (320, 180)), Image.new("RGB", (640, 360)))
