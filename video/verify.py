"""Verify the encoded result and align authored subtitles using local speech recognition."""

import argparse
import json
import subprocess
from itertools import pairwise

import imageio_ffmpeg
import srt
from PIL import Image, ImageDraw

from video.common import BUILD, CACHE, FPS, ROOT, digest, srt_time
from video.continuity import verify_assembled_handoffs, verify_handoffs
from video.motion_checks import check_fleet_and_storage, check_updates
from video.subtitles import aligned_cues

TRANSCRIPTION_CHUNK_SECONDS = 5


def probe(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def align_captions(chapters, destination):
    from faster_whisper import WhisperModel

    model = WhisperModel(
        "small.en",
        device="cpu",
        compute_type="int8",
        cpu_threads=4,
        download_root=str(CACHE / "whisper"),
    )
    entries = []
    elapsed = 0.0
    recognition = []
    for chapter in chapters:
        for segment in chapter["segments"]:
            audio = ROOT / segment["audio"]
            transcript = audio.with_suffix(
                f".small-en-chunk{TRANSCRIPTION_CHUNK_SECONDS}.transcript.json"
            )
            if transcript.exists():
                words = json.loads(transcript.read_text())
            else:
                parts, _ = model.transcribe(
                    str(audio),
                    language="en",
                    beam_size=5,
                    word_timestamps=True,
                    chunk_length=TRANSCRIPTION_CHUNK_SECONDS,
                    initial_prompt="Flatcar, Butane, Ignition, systemd, dm-verity, Kubernetes.",
                )
                words = [
                    {"word": word.word, "start": word.start, "end": word.end}
                    for part in parts
                    for word in part.words
                ]
                transcript.write_text(json.dumps(words, indent=2) + "\n")
            recognition.append(
                {
                    "chapter": chapter["id"],
                    "expected": segment["text"],
                    "recognized": "".join(word["word"] for word in words),
                }
            )
            for start, end, text in aligned_cues(
                segment["text"], words, elapsed + segment["start"], segment["speech_duration"]
            ):
                entries.append(
                    f"{len(entries) + 1}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n"
                )
        elapsed += chapter["duration"]
    destination.write_text("\n".join(entries), encoding="utf-8")
    destination.with_suffix(".recognition.json").write_text(
        json.dumps(recognition, indent=2) + "\n"
    )


def contact_sheet(video, chapters, ffmpeg):
    frames = BUILD / "review-frames"
    frames.mkdir(exist_ok=True)
    images = []
    elapsed = 0.0
    for chapter in chapters:
        for index, segment in enumerate(chapter["segments"]):
            path = frames / f"{chapter['id']}-{index:02}.png"
            timestamp = elapsed + segment["start"] + min(3, segment["speech_duration"] / 2)
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-ss",
                    str(timestamp),
                    "-i",
                    str(video),
                    "-frames:v",
                    "1",
                    "-vf",
                    "scale=640:360",
                    str(path),
                ],
                check=True,
            )
            with Image.open(path) as source:
                tile = Image.new("RGB", (640, 388), "#12172B")
                tile.paste(source, (0, 0))
            ImageDraw.Draw(tile).text(
                (12, 367), f"{chapter['id']} / {index + 1} / {timestamp:.1f}s", fill="white"
            )
            images.append(tile)
        elapsed += chapter["duration"]
    columns = 4
    rows = (len(images) + columns - 1) // columns
    sheet = Image.new("RGB", (640 * columns, 388 * rows), "#12172B")
    for index, image in enumerate(images):
        sheet.paste(image, ((index % columns) * 640, (index // columns) * 388))
    sheet_path = video.with_suffix(".contact-sheet.jpg")
    sheet.save(sheet_path, quality=90)
    return sheet_path


def verify():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true")
    parser.add_argument("--quality", choices=["preview", "final"], default="final")
    args = parser.parse_args()
    name = "sample" if args.sample else "flatcar-introduction"
    video = BUILD / f"{name}.mp4"
    timeline = BUILD / ("sample-timeline.json" if args.sample else "timeline.json")
    chapters = json.loads(timeline.read_text())
    metadata = probe(video)
    video_stream = next(stream for stream in metadata["streams"] if stream["codec_type"] == "video")
    audio_stream = next(stream for stream in metadata["streams"] if stream["codec_type"] == "audio")
    expected_size = (1920, 1080) if args.quality == "final" else (854, 480)
    actual_size = (video_stream["width"], video_stream["height"])
    if actual_size != expected_size or video_stream["r_frame_rate"] != f"{FPS}/1":
        raise ValueError(f"Unexpected video dimensions or frame rate: {actual_size}")
    expected_duration = sum(chapter["duration"] for chapter in chapters)
    actual_duration = float(metadata["format"]["duration"])
    if abs(expected_duration - actual_duration) > 0.15:
        raise ValueError(f"Output duration differs: {expected_duration} vs {actual_duration}")
    if abs(float(video_stream["duration"]) - float(audio_stream["duration"])) > 0.15:
        raise ValueError("Audio and video durations diverge")
    clip_durations = []
    clips = []
    for chapter in chapters:
        clip = BUILD / "clips" / f"{args.quality}-{chapter['id']}.mp4"
        seconds = float(probe(clip)["format"]["duration"])
        if abs(seconds - chapter["duration"]) > 1 / FPS + 0.003:
            raise ValueError(f"Chapter timing differs: {chapter['id']}")
        clip_durations.append(seconds)
        clips.append(clip)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [ffmpeg, "-hide_banner", "-v", "error", "-xerror", "-i", str(video), "-f", "null", "-"],
        check=True,
    )
    loudness = subprocess.run(
        [
            ffmpeg,
            "-hide_banner",
            "-i",
            str(video),
            "-af",
            "volumedetect",
            "-vn",
            "-sn",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    captions = BUILD / f"{name}.srt"
    align_captions(chapters, captions)
    cues = list(srt.parse(captions.read_text()))
    if not cues or cues[-1].end.total_seconds() > actual_duration:
        raise ValueError("Missing or out-of-range captions")
    for previous, current in pairwise(cues):
        if previous.end > current.start or current.end <= current.start:
            raise ValueError("Overlapping or empty captions")
    caption_durations = []
    caption_reading_speeds = []
    for cue in cues:
        if len(cue.content.splitlines()) > 2 or any(
            len(line) > 42 for line in cue.content.splitlines()
        ):
            raise ValueError("Caption exceeds readable line length")
        seconds = (cue.end - cue.start).total_seconds()
        if seconds < 1:
            raise ValueError(f"Caption {cue.index} disappears in less than one second")
        reading_speed = len(cue.content.replace("\n", " ")) / seconds
        if reading_speed > 25:
            raise ValueError(f"Caption {cue.index} exceeds 25 characters per second")
        caption_durations.append(seconds)
        caption_reading_speeds.append(reading_speed)
    sheet = contact_sheet(video, chapters, ffmpeg)
    motion = check_updates(video, chapters, ffmpeg)
    continuity = verify_handoffs(clips, ffmpeg)
    assembled_continuity = verify_assembled_handoffs(video, chapters, ffmpeg)
    report = {
        "video": str(video.relative_to(ROOT)),
        "sha256": digest(video),
        "duration": actual_duration,
        "dimensions": actual_size,
        "fps": FPS,
        "chapter_durations": clip_durations,
        "caption_cues": len(cues),
        "caption_sha256": digest(captions),
        "caption_readability": {
            "minimum_duration_seconds": min(caption_durations),
            "maximum_characters_per_second": max(caption_reading_speeds),
        },
        "full_decode": "passed",
        "local_speech_recognition": "passed",
        "audio_levels": [
            line.strip()
            for line in loudness.stderr.splitlines()
            if "mean_volume:" in line or "max_volume:" in line
        ],
        "contact_sheet": str(sheet.relative_to(ROOT)),
        "ab_animation": motion,
        "fleet_and_storage": check_fleet_and_storage(video, chapters, ffmpeg),
        "chapter_handoffs": continuity,
        "assembled_handoffs": assembled_continuity,
    }
    (BUILD / f"{name}-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    verify()
