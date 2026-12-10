"""Generate local narration, render scenes, and assemble publishable deliverables."""

import argparse
import hashlib
import importlib.metadata
import json
import os
import subprocess
import sys
import wave

import imageio_ffmpeg

from video.common import (
    ASSETS,
    BUILD,
    CACHE,
    FONT_FILES,
    FPS,
    ROOT,
    aligned_duration,
    digest,
    download,
    load_story,
    srt_time,
    wav_duration,
)

VOICE = "en_US-ljspeech-high"
VOICE_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ljspeech/high"
VOICE_SOURCE = (
    "https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/high/MODEL_CARD"
)


def run(command, **kwargs):
    print("+", " ".join(str(part) for part in command), flush=True)
    return subprocess.run(command, check=True, **kwargs)


def synthesize(chapters):
    from piper_tts import PiperVoice, SynthesisConfig

    audio_dir = BUILD / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    model = download(f"{VOICE_BASE}/{VOICE}.onnx", CACHE / "voices" / f"{VOICE}.onnx")
    download(f"{VOICE_BASE}/{VOICE}.onnx.json", model.with_suffix(".onnx.json"))
    download(f"{VOICE_BASE}/MODEL_CARD", model.parent / "MODEL_CARD")
    voice = PiperVoice.load(str(model))
    settings = SynthesisConfig(length_scale=1.04, sentence_silence=0.16, noise_scale=0.5)
    model_hash = digest(model)
    for chapter in chapters:
        chapter["segments"] = []
        cursor = 0.0
        for index, text in enumerate(chapter["lines"]):
            spoken = (
                text.replace("kubelet", "kube let")
                .replace("kubeadm", "kube admin")
                .replace("kubectl", "kube control")
            )
            cache_key = hashlib.sha256(f"{model_hash}|{settings}|{spoken}".encode()).hexdigest()[
                :20
            ]
            audio = audio_dir / f"{chapter['id']}-{index:02}-{cache_key}.wav"
            if not audio.exists():
                print(f"Narration: {chapter['id']} / {index + 1}", flush=True)
                temporary = audio.with_suffix(".part.wav")
                with wave.open(str(temporary), "wb") as target:
                    voice.synthesize_wav(spoken, target, syn_config=settings)
                temporary.replace(audio)
            seconds = wav_duration(audio)
            start = cursor + 0.7
            duration = aligned_duration(seconds + 1.4)
            chapter["segments"].append(
                {
                    "text": text,
                    "audio": str(audio.relative_to(ROOT)),
                    "start": start,
                    "speech_duration": seconds,
                    "duration": duration,
                }
            )
            cursor += duration
        chapter["duration"] = aligned_duration(cursor + 0.5)
    return {"model_sha256": model_hash, "voice": VOICE, "source": VOICE_SOURCE}


def write_captions(chapters, destination):
    from video.subtitles import cues_for_segment

    entries = []
    elapsed = 0.0
    for chapter in chapters:
        for segment in chapter["segments"]:
            for start, end, text in cues_for_segment(
                segment["text"], elapsed + segment["start"], segment["speech_duration"]
            ):
                entries.append(
                    f"{len(entries) + 1}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n"
                )
        elapsed += chapter["duration"]
    destination.write_text("\n".join(entries), encoding="utf-8")


def write_description(chapters, destination):
    lines = [
        "Operating System as Code: Introduction to Flatcar Linux",
        "",
        "What changes when the host operating system becomes a versioned artifact?",
        "An animated introduction to Flatcar Container Linux: Butane and Ignition,",
        "the immutable base, A/B updates, containers, and system extensions.",
        "",
        "Chapters",
    ]
    elapsed = 0.0
    for chapter in chapters:
        whole = int(elapsed)
        lines.append(f"{whole // 60:02}:{whole % 60:02} {chapter['title']}")
        elapsed += chapter["duration"]
    lines += [
        "",
        "Learn and try Flatcar",
        "https://www.flatcar.org/",
        "https://www.flatcar.org/docs/latest/",
        "https://github.com/John15321/kubecon-na-2026-/tree/main/demos",
        "https://github.com/John15321/demos",
        "https://github.com/flatcar/sysext-bakery",
        "",
        "Production",
        "2D animation built programmatically with Manim Community and FFmpeg.",
        "Synthetic narration generated locally with Piper, en_US-ljspeech-high.",
        "Voice model and public-domain dataset information:",
        VOICE_SOURCE,
        "https://keithito.com/LJ-Speech-Dataset/",
        "Typeface: Overpass, SIL Open Font License.",
        "Flatcar branding identifies the project; no third-party endorsement is implied.",
        "",
        "The terminal excerpts are real output from a disposable local Flatcar VM.",
        "Boot messages are replayed chronologically from its captured serial log.",
        "Boot waits and unrelated lines are omitted; replay timing is condensed.",
        "Subsequent shell commands show captured command results. Diagram animations",
        "illustrate concepts; A/B updates and dm-verity corruption/kernel panic",
        "are animated explanations, not recorded VM experiments.",
        "dm-verity: https://docs.kernel.org/admin-guide/device-mapper/verity.html",
        "Flatcar panic-on-corruption configuration:",
        (
            "https://github.com/flatcar/bootengine/blob/"
            "1b557b4c39c5af1064da60c7b82996acf6009bc4/minimal-init#L137"
        ),
        "AI-assisted script and animation implementation; no generated demo output.",
        "",
        "#Flatcar #Linux #CloudNative #InfrastructureAsCode",
    ]
    destination.write_text("\n".join(lines) + "\n")


def assemble(chapters, clips, output, ffmpeg):
    concat = output.with_suffix(".concat.txt")
    concat.write_text("".join(f"file '{clip.as_posix()}'\n" for clip in clips))
    audio_dir = BUILD / "audio"
    normalized = []
    for chapter in chapters:
        chapter_audio = audio_dir / f"{chapter['id']}-mixed.wav"
        pcm = bytearray()
        rate = 22050
        for segment in chapter["segments"]:
            with wave.open(str(ROOT / segment["audio"])) as source:
                if source.getframerate() != rate or source.getnchannels() != 1:
                    raise ValueError("Narration must be mono 22050 Hz")
                prefix = round(0.7 * rate)
                pcm.extend(b"\0\0" * prefix)
                pcm.extend(source.readframes(source.getnframes()))
                used = prefix + source.getnframes()
                pcm.extend(b"\0\0" * (round(segment["duration"] * rate) - used))
        target_frames = round(chapter["duration"] * rate)
        pcm.extend(b"\0\0" * (target_frames - len(pcm) // 2))
        with wave.open(str(chapter_audio), "wb") as target:
            target.setparams((1, 2, rate, 0, "NONE", "not compressed"))
            target.writeframes(pcm)
        normalized.append(chapter_audio)
    audio_concat = audio_dir / "chapters.concat.txt"
    audio_concat.write_text("".join(f"file '{audio.as_posix()}'\n" for audio in normalized))
    run(
        [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat),
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(audio_concat),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-vf",
            f"fps={FPS},tpad=stop_mode=clone:stop_duration=0.1",
            "-t",
            str(sum(chapter["duration"] for chapter in chapters)),
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=7",
            "-ar",
            "48000",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=Operating System as Code: Introduction to Flatcar Linux",
            "-metadata",
            "comment=Local synthetic narration; real QEMU terminal excerpts",
            str(output),
        ]
    )


def build():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true", help="Render the opening chapter only")
    parser.add_argument("--quality", choices=["preview", "final"], default="final")
    args = parser.parse_args()
    BUILD.mkdir(parents=True, exist_ok=True)
    (BUILD / "clips").mkdir(exist_ok=True)
    chapters = load_story()
    if args.sample:
        chapters = chapters[:1]
    elif not (BUILD / "capture" / "demo.json").exists():
        raise FileNotFoundError("Real demo capture is required: run python -m video.capture first")
    provenance = synthesize(chapters)
    timeline = BUILD / ("sample-timeline.json" if args.sample else "timeline.json")
    timeline.write_text(json.dumps(chapters, indent=2) + "\n")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    environment = dict(os.environ, FLATCAR_TIMELINE=str(timeline))
    clips = []
    quality = "-ql" if args.quality == "preview" else "-qh"
    for index, chapter in enumerate(chapters):
        clip = BUILD / "clips" / f"{args.quality}-{chapter['id']}.mp4"
        sources = [
            ROOT / "video" / "scenes.py",
            ROOT / "video" / "film.py",
            ROOT / "video" / "highlighting.py",
            *FONT_FILES,
            ASSETS / "flatcar-icon-color.svg",
        ]
        if chapter["visual"] == "demo":
            sources.extend(
                [
                    ROOT / "video" / "boot_log.py",
                    BUILD / "capture" / "demo.json",
                    BUILD / "capture" / "boot.log",
                ]
            )
        signature = hashlib.sha256(
            (
                json.dumps(chapter, sort_keys=True) + "".join(digest(path) for path in sources)
            ).encode()
        ).hexdigest()
        stamp = clip.with_suffix(".sha256")
        if not clip.exists() or not stamp.exists() or stamp.read_text() != signature:
            run(
                [
                    sys.executable,
                    "-m",
                    "manim",
                    quality,
                    "--fps",
                    str(FPS),
                    "--disable_caching",
                    "--progress_bar",
                    "none",
                    "--media_dir",
                    str(BUILD / "manim"),
                    "-o",
                    str(clip),
                    str(ROOT / "video" / "film.py"),
                    f"Chapter{index + 1:02}",
                ],
                env=environment,
            )
            stamp.write_text(signature)
        clips.append(clip)
    name = "sample" if args.sample else "flatcar-introduction"
    output = BUILD / f"{name}.mp4"
    assemble(chapters, clips, output, ffmpeg)
    write_captions(chapters, BUILD / f"{name}.srt")
    write_description(chapters, BUILD / f"{name}-youtube.txt")
    provenance["packages"] = {
        package: importlib.metadata.version(package)
        for package in ["manim", "piper-tts", "imageio-ffmpeg"]
    }
    provenance["story_sha256"] = digest(ROOT / "video" / "story.json")
    provenance["video_sha256"] = digest(output)
    provenance["duration"] = sum(chapter["duration"] for chapter in chapters)
    provenance["quality"] = args.quality
    (BUILD / f"{name}-manifest.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(f"\nCreated {output} ({provenance['duration']:.1f} seconds)", flush=True)


if __name__ == "__main__":
    build()
