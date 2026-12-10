"""Select chronological, unmodified boot messages from the real QEMU capture."""

import re
import textwrap

ANSI_ESCAPE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
BOOT_MILESTONES = (
    "Successfully made /usr/ read-only.",
    "Detected virtualization kvm.",
    "Starting ignition-setup-pre.service",
    "Detected first boot.",
    "Hostname set to <flatcar-demo>.",
    "Populated /etc with preset unit settings.",
    "flatcar-demo login:",
)


def select_boot_lines(transcript: str) -> list[str]:
    lines = ANSI_ESCAPE.sub("", transcript).splitlines()
    selected = []
    cursor = 0
    for milestone in BOOT_MILESTONES:
        for index in range(cursor, len(lines)):
            if milestone in lines[index]:
                selected.append(lines[index].strip())
                cursor = index + 1
                break
        else:
            raise ValueError(f"Boot capture is missing chronological milestone: {milestone}")
    return selected


def boot_rows(transcript: str, width: int = 72) -> list[str]:
    return [
        row
        for line in select_boot_lines(transcript)
        for row in textwrap.wrap(
            line,
            width=width,
            subsequent_indent="    ",
            break_long_words=False,
            break_on_hyphens=False,
        )
    ]
