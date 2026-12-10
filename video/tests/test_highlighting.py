import pytest

from video.highlighting import highlighted_lines


def colour_at(line, text):
    position = line.text.index(text)
    return next(span.color for span in line.spans if span.start <= position < span.end)


def test_yaml_preserves_indentation_blank_lines_and_all_source_columns():
    source = "storage:\n  files:\n\n    - path: /etc/hostname\n      mode: 0644\n"
    lines = highlighted_lines(source, "yaml")
    assert "\n".join(line.text for line in lines) == source
    for line in lines:
        covered = [column for span in line.spans for column in range(span.start, span.end)]
        assert covered == list(range(len(line.text)))
    assert colour_at(lines[3], "path") != colour_at(lines[3], "/etc/hostname")
    assert colour_at(lines[4], "mode") != colour_at(lines[4], "0644")


def test_embedded_unit_and_shell_are_not_one_yaml_string():
    source = (
        "systemd:\n"
        "  units:\n"
        "    - enabled: true\n"
        "      contents: |\n"
        "        # service settings\n"
        "        [Service]\n"
        "        ExecStart=/bin/sh -c 'echo hello'\n"
        "storage:\n"
        "  files: []"
    )
    lines = highlighted_lines(source, "yaml")
    assert "\n".join(line.text for line in lines) == source
    assert colour_at(lines[2], "enabled") != colour_at(lines[2], "true")
    assert colour_at(lines[2], "true") != colour_at(lines[6], "'echo hello'")
    assert colour_at(lines[4], "#") != colour_at(lines[6], "ExecStart")
    assert colour_at(lines[6], "ExecStart") != colour_at(lines[6], "'echo hello'")
    assert colour_at(lines[7], "storage") == colour_at(lines[0], "systemd")
    for line in lines:
        assert [i for span in line.spans for i in range(span.start, span.end)] == list(
            range(len(line.text))
        )


def test_shell_preserves_quoted_regex_and_rejects_unknown_language():
    source = "grep -E '^(NAME|VERSION|ID)=' /etc/os-release"
    line = highlighted_lines(source, "bash")[0]
    assert line.text == source
    assert colour_at(line, "'") != colour_at(line, "grep")
    with pytest.raises(ValueError, match="Unsupported"):
        highlighted_lines(source, "python")
