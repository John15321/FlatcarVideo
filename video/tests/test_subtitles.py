import pytest

from video.common import aligned_duration, srt_time
from video.subtitles import aligned_cues, cues_for_segment


def test_long_narration_wraps_without_gaps_or_overlaps():
    text = (
        "Flatcar keeps the base operating system read-only, while configuration "
        "and application data remain writable. Operating system rollback does "
        "not revert that application data."
    )
    cues = list(cues_for_segment(text, 3.7, 12.3))
    assert len(cues) > 1
    assert cues[0][0] == 3.7
    assert cues[-1][1] == pytest.approx(16)
    assert " ".join(cue[2].replace("\n", " ") for cue in cues) == text
    for index, (start, end, subtitle) in enumerate(cues):
        assert start < end
        assert max(map(len, subtitle.splitlines())) <= 42
        if index:
            assert start == cues[index - 1][1]


def test_short_caption_preserves_punctuation_and_entire_interval():
    assert list(cues_for_segment("Read-only /usr. Writable /var.", 1, 4)) == [
        (1, 5, "Read-only /usr. Writable /var.")
    ]


def test_timeline_rounds_up_to_frames_and_subtitles_carry_milliseconds():
    duration = aligned_duration(59.9998)
    assert duration >= 59.9998
    assert duration * 30 == pytest.approx(round(duration * 30))
    assert srt_time(duration) == "00:01:00,000"
    assert srt_time(3599.9998) == "01:00:00,000"


def test_adding_frame_aligned_segments_does_not_invent_an_extra_frame():
    assert aligned_duration(0.1 + 0.2) == 0.3
    assert aligned_duration(sum([1 / 30] * 100)) == 100 / 30


def test_speech_alignment_preserves_authored_spelling_and_interpolates_missing_word():
    recognized = [
        {"word": "The", "start": 0.1, "end": 0.3},
        {"word": "base", "start": 0.4, "end": 0.6},
        {"word": "is", "start": 1.0, "end": 1.2},
        {"word": "read-only.", "start": 1.3, "end": 2.0},
    ]
    assert list(aligned_cues("The base OS is read-only.", recognized, 10, 3)) == [
        (10.1, 12.0, "The base OS is read-only.")
    ]


def test_speech_alignment_rejects_unrelated_or_missing_audio():
    with pytest.raises(ValueError, match="differs substantially"):
        list(
            aligned_cues(
                "The immutable operating system.", [{"word": "music", "start": 0, "end": 1}], 0, 2
            )
        )


@pytest.mark.parametrize(
    "text",
    [
        (
            "Boot it. Inspect what Ignition created. Run a container. The documentation and "
            "downloads are at flatcar dot org, with demo links in the description."
        ),
        (
            "Remember those two servers? A known OS image and a reviewed recipe give each "
            "replacement a starting point you understand. Replace the foundation, preserve "
            "the data, and focus on the applications that matter."
        ),
    ],
)
def test_speech_alignment_rebalances_short_tail_instead_of_flashing_it(text):
    words = text.split()
    recognized = [
        {"word": word, "start": index * 0.3, "end": (index + 1) * 0.3}
        for index, word in enumerate(words)
    ]
    cues = list(aligned_cues(text, recognized, 0, len(words) * 0.3))
    assert " ".join(cue[2].replace("\n", " ") for cue in cues) == text
    assert all(end - start >= 1 for start, end, _ in cues)
    assert all(
        len(caption.splitlines()) <= 2 and max(map(len, caption.splitlines())) <= 42
        for _, _, caption in cues
    )
