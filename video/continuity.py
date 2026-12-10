"""Verify matching objects at independently encoded chapter boundaries."""

import subprocess
from itertools import pairwise

from PIL import ImageChops, ImageStat

from video.common import FPS
from video.motion_checks import frame_at


def handoff_error(end, start):
    if end.size != start.size:
        raise ValueError("Chapter handoffs must have matching frame dimensions")
    error = sum(ImageStat.Stat(ImageChops.difference(end, start)).mean) / 3
    if error > 3:
        raise ValueError(f"Visible handoff discontinuity: mean RGB error {error:.2f}")
    return error


def verify_handoffs(clips, ffmpeg):
    results = []
    for previous, following in pairwise(clips):
        duration = float(
            subprocess.run(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "default=noprint_wrappers=1:nokey=1",
                    str(previous),
                ],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
        )
        end = frame_at(previous, max(0, duration - 1 / 30), ffmpeg)
        start = frame_at(following, 0, ffmpeg)
        error = handoff_error(end, start)
        results.append(
            {
                "from": previous.stem,
                "to": following.stem,
                "mean_rgb_error": round(error, 3),
            }
        )
    return results


def verify_assembled_handoffs(video, chapters, ffmpeg):
    results = []
    elapsed = 0.0
    for chapter in chapters[:-1]:
        elapsed += chapter["duration"]
        end = frame_at(video, elapsed - 1 / FPS + 0.001, ffmpeg)
        start = frame_at(video, elapsed + 0.001, ffmpeg)
        results.append(
            {
                "after": chapter["id"],
                "seconds": round(elapsed, 3),
                "mean_rgb_error": round(handoff_error(end, start), 3),
            }
        )
    return results
