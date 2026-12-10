"""Shared paths and timing helpers for rendering and tests."""

import hashlib
import json
import math
import subprocess
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build" / "video"
CACHE = ROOT / ".cache" / "video"
STORY = ROOT / "video" / "story.json"
ASSETS = ROOT / "video" / "assets"
FONT_FILES = tuple(
    ASSETS / "fonts" / name
    for name in ("Overpass-Regular.ttf", "Overpass-Bold.ttf", "AdwaitaMono-Regular.ttf")
)
FPS = 30


def load_story():
    chapters = json.loads(STORY.read_text())
    ids = [chapter["id"] for chapter in chapters]
    if not chapters or len(ids) != len(set(ids)):
        raise ValueError("Story needs chapters with unique identifiers")
    for chapter in chapters:
        if not chapter["lines"] or any(not line.strip() for line in chapter["lines"]):
            raise ValueError(f"Empty narration in {chapter['id']}")
    return chapters


def download(url: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not destination.exists():
        temporary = destination.with_suffix(destination.suffix + ".part")
        print(f"Downloading {url}", flush=True)
        subprocess.run(
            [
                "curl",
                "--fail",
                "--location",
                "--retry",
                "3",
                "--connect-timeout",
                "30",
                "--max-time",
                "900",
                "--output",
                str(temporary),
                url,
            ],
            check=True,
        )
        temporary.replace(destination)
    return destination


def digest(path: Path, algorithm: str = "sha256") -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, algorithm).hexdigest()


def wav_duration(path: Path) -> float:
    with wave.open(str(path)) as audio:
        return audio.getnframes() / audio.getframerate()


def aligned_duration(seconds: float) -> float:
    return math.ceil(seconds * FPS - 1e-9) / FPS


def srt_time(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"
