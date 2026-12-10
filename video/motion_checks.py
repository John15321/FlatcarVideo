"""Check movement and slot colours in the encoded A/B chapter, not its progress rail."""

import io
import subprocess

from PIL import Image, ImageChops, ImageDraw, ImageStat


def frame_at(video, seconds, ffmpeg):
    result = subprocess.run(
        [
            ffmpeg,
            "-v",
            "error",
            "-ss",
            str(seconds),
            "-i",
            str(video),
            "-frames:v",
            "1",
            "-f",
            "image2pipe",
            "-vcodec",
            "png",
            "-",
        ],
        check=True,
        capture_output=True,
    )
    with Image.open(io.BytesIO(result.stdout)) as frame:
        return frame.convert("RGB")


def region(frame, left, bottom, right, top):
    width, height = frame.size
    scale = height / 8
    return frame.crop(
        (
            round(width / 2 + left * scale),
            round(height / 2 - top * scale),
            round(width / 2 + right * scale),
            round(height / 2 - bottom * scale),
        )
    )


def changed_fraction(first, second):
    mask = (
        ImageChops.difference(first, second)
        .convert("L")
        .point(lambda value: 255 if value > 18 else 0)
    )
    return mask.histogram()[255] / (mask.width * mask.height)


def check_fleet_and_storage(video, chapters, ffmpeg):
    elapsed = 0.0
    starts = {}
    for chapter in chapters:
        starts[chapter["visual"]] = []
        cursor = elapsed
        for segment in chapter["segments"]:
            starts[chapter["visual"]].append(cursor)
            cursor += segment["duration"]
        elapsed += chapter["duration"]
    if "immutable" not in starts or "provision" not in starts:
        return None
    corruption = starts["immutable"][3]
    before = frame_at(video, corruption + 1, ffmpeg)
    altered = frame_at(video, corruption + 3, ffmpeg)
    stopped = frame_at(video, corruption + 9.5, ffmpeg)
    bit_change = changed_fraction(
        region(before, -1.6, -0.8, 1.6, -0.1),
        region(altered, -1.6, -0.8, 1.6, -0.1),
    )
    panic_change = changed_fraction(
        region(before, -1.65, -2.05, 1.65, -1.2),
        region(stopped, -1.65, -2.05, 1.65, -1.2),
    )
    other_nodes = [
        changed_fraction(
            region(before, x - 1.65, -2.1, x + 1.65, 1.3),
            region(stopped, x - 1.65, -2.1, x + 1.65, 1.3),
        )
        for x in (-4.25, 4.25)
    ]
    if bit_change < 0.01 or panic_change < 0.02 or max(other_nodes) > 0.005:
        raise ValueError(
            f"Fleet animation failed: block={bit_change}, panic={panic_change}, "
            f"other nodes={other_nodes}"
        )
    rollout = starts["provision"][-1]
    old_node = frame_at(video, rollout + 8.5, ffmpeg)
    detached = frame_at(video, rollout + 9.9, ffmpeg)
    new_node = frame_at(video, rollout + 12.9, ffmpeg)
    storage_change = changed_fraction(
        region(old_node, -2, -2.08, 2, -1.42),
        region(new_node, -2, -2.08, 2, -1.42),
    )
    if storage_change > 0.005:
        raise ValueError(f"Persistent storage moved during node replacement: {storage_change}")
    connector = (-0.1, -1.42, 0.1, -0.9)
    disconnection = changed_fraction(
        region(old_node, *connector),
        region(detached, *connector),
    )
    reconnection_error = changed_fraction(
        region(old_node, *connector),
        region(new_node, *connector),
    )
    replacement = changed_fraction(
        region(old_node, -2.1, 0, 2.1, 0.55),
        region(new_node, -2.1, 0, 2.1, 0.55),
    )
    if disconnection < 0.03 or reconnection_error > 0.005 or replacement < 0.01:
        raise ValueError(
            f"Node replacement failed: disconnect={disconnection}, "
            f"reconnect={reconnection_error}, new settings={replacement}"
        )
    return {
        "corrupted_block_changed_fraction": round(bit_change, 4),
        "panic_label_changed_fraction": round(panic_change, 4),
        "unaffected_vm_changed_fractions": [round(value, 4) for value in other_nodes],
        "persistent_storage_changed_fraction": round(storage_change, 4),
        "storage_disconnect_changed_fraction": round(disconnection, 4),
        "storage_reconnect_error": round(reconnection_error, 4),
        "recreated_node_changed_fraction": round(replacement, 4),
    }


def check_updates(video, chapters, ffmpeg):
    offset = 0.0
    for chapter in chapters:
        if chapter["visual"] == "updates":
            break
        offset += chapter["duration"]
    else:
        return None
    starts = []
    elapsed = offset
    for segment in chapter["segments"]:
        starts.append(elapsed)
        elapsed += segment["duration"]
    settled = region(frame_at(video, offset + 3, ffmpeg), -5.5, -1.05, 5.5, 0.75)
    entrance_changes = [
        changed_fraction(
            settled,
            region(frame_at(video, offset + seconds, ffmpeg), -5.5, -1.05, 5.5, 0.75),
        )
        for seconds in (0.7, 1.1, 1.7)
    ]
    if max(entrance_changes) > 0.005:
        raise ValueError(f"A/B slots disappear after the chapter handoff: {entrance_changes}")
    records, tiles = [], []
    for beat, passive, early, late in [(1, "B", 2.0, 3.8), (4, "A", 2.4, 4.2)]:
        first = frame_at(video, starts[beat] + early, ffmpeg)
        second = frame_at(video, starts[beat] + late, ffmpeg)
        x = 3.25 if passive == "B" else -3.25
        write = changed_fraction(
            region(first, x - 2, -0.95, x + 2, -0.8),
            region(second, x - 2, -0.95, x + 2, -0.8),
        )
        live = changed_fraction(
            region(first, -x - 2.2, -0.92, -x + 2.2, 0.7),
            region(second, -x - 2.2, -0.92, -x + 2.2, 0.7),
        )
        if write < 0.03 or live > 0.005:
            raise ValueError(f"A/B motion failed: staging {passive}, write={write}, live={live}")
        records.append(
            {
                "staging": passive,
                "write_region_changed_fraction": round(write, 4),
                "live_slot_changed_fraction": round(live, 4),
            }
        )
        tiles.extend([(first, f"Writing {passive}: early"), (second, f"Writing {passive}: late")])
    states = [
        (0, 4, "#12172B", "#EEF1F8"),
        (1, 6, "#12172B", "#FFB84D"),
        (2, 5, "#EEF1F8", "#12172B"),
        (3, 5, "#EEF1F8", "#12172B"),
        (4, 6, "#FFB84D", "#12172B"),
    ]
    for beat, seconds, a, b in states:
        frame = frame_at(video, starts[beat] + seconds, ffmpeg)
        for x, colour in [(-5.1, a), (5.1, b)]:
            observed = ImageStat.Stat(region(frame, x - 0.06, 0.14, x + 0.06, 0.26)).mean
            expected = bytes.fromhex(colour[1:])
            if (
                max(abs(actual - target) for actual, target in zip(observed, expected, strict=True))
                > 18
            ):
                raise ValueError(f"Incorrect slot colour in A/B stage {beat + 1}: {observed}")
        tiles.append((frame, f"Stage {beat + 1}: slot colours passed"))
    before = frame_at(video, starts[2] + 1.8, ffmpeg)
    after = frame_at(video, starts[2] + 3.5, ffmpeg)
    handover = changed_fraction(
        region(before, -5.5, 0.78, 5.5, 1.32),
        region(after, -5.5, 0.78, 5.5, 1.32),
    )
    if handover < 0.01:
        raise ValueError("The boot pointer did not move on reboot")
    sheet = Image.new("RGB", (1920, 388 * 3), "#12172B")
    for index, (frame, title) in enumerate(tiles):
        tile = Image.new("RGB", (640, 388), "#12172B")
        tile.paste(frame.resize((640, 360)), (0, 0))
        ImageDraw.Draw(tile).text((12, 367), title, fill="white")
        sheet.paste(tile, ((index % 3) * 640, (index // 3) * 388))
    path = video.with_suffix(".motion-sheet.jpg")
    sheet.save(path, quality=92)
    return {
        "entrance_slot_changed_fractions": [round(value, 4) for value in entrance_changes],
        "staging": records,
        "five_slot_states": "passed",
        "boot_pointer_changed_fraction": round(handover, 4),
        "review_sheet": path.name,
    }
