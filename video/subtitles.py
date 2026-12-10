"""Readable source-text captions, optionally aligned to locally recognized speech."""

import re
import textwrap
from difflib import SequenceMatcher


def word_chunks(words):
    chunks = []
    first = 0
    for index in range(len(words)):
        if index > first and len(" ".join(words[first : index + 1])) > 72:
            chunks.append((first, index))
            first = index
    if words:
        chunks.append((first, len(words)))
    if len(chunks) > 1 and len(" ".join(words[chunks[-1][0] :])) < 24:
        first = chunks[-2][0]
        split = min(
            range(first + 1, len(words)),
            key=lambda index: max(len(" ".join(words[first:index])), len(" ".join(words[index:]))),
        )
        chunks[-2:] = [(first, split), (split, len(words))]
    yield from chunks


def cues_for_segment(text: str, start: float, duration: float):
    words = text.split()
    chunks = [" ".join(words[first:last]) for first, last in word_chunks(words)]
    weights = [len(re.sub(r"\s+", "", chunk)) for chunk in chunks]
    total = sum(weights)
    elapsed = 0
    for chunk, weight in zip(chunks, weights):
        end = elapsed + weight
        yield (
            start + duration * elapsed / total,
            start + duration * end / total,
            "\n".join(textwrap.wrap(chunk, width=42)),
        )
        elapsed = end


def aligned_cues(text, recognized, start, duration):
    """Keep the authored text but anchor cue boundaries to locally recognized words."""
    words = text.split()

    def normalize(word):
        return re.sub(r"[^a-z0-9]", "", word.lower())

    matcher = SequenceMatcher(
        None,
        [normalize(word) for word in words],
        [normalize(word["word"]) for word in recognized],
        autojunk=False,
    )
    if matcher.ratio() < 0.75:
        raise ValueError(f"Narration recognition differs substantially from source: {text}")
    times = [None] * len(words)
    for block in matcher.get_matching_blocks():
        for offset in range(block.size):
            source = recognized[block.b + offset]
            times[block.a + offset] = (
                max(0, min(duration, source["start"])),
                max(0, min(duration, source["end"])),
            )
    index = 0
    while index < len(times):
        if times[index] is not None:
            index += 1
            continue
        end = index
        while end < len(times) and times[end] is None:
            end += 1
        left = times[index - 1][1] if index else 0
        right = times[end][0] if end < len(times) else duration
        right = max(left, right)
        for missing in range(index, end):
            fraction = (missing - index) / (end - index)
            next_fraction = (missing - index + 1) / (end - index)
            times[missing] = (
                left + (right - left) * fraction,
                left + (right - left) * next_fraction,
            )
        index = end

    for first, last in word_chunks(words):
        cue_start = times[first][0]
        cue_end = max(times[last - 1][1], cue_start + 0.05)
        yield (
            start + cue_start,
            start + min(duration, cue_end),
            "\n".join(textwrap.wrap(" ".join(words[first:last]), width=42)),
        )
