import pytest

from video.boot_log import boot_rows, select_boot_lines

CAPTURE = """
[1.8] device-mapper: verity: sha256 using shash "sha256-generic"
[2.3] systemd[1]: Successfully made /usr/ read-only.
ignored console noise
[2.6] systemd[1]: Detected virtualization kvm.
\x1b[32m[2.9] systemd[1]: Starting ignition-setup-pre.service - Ignition env setup...\x1b[0m
[3.0] systemd[1]: Finished ignition-setup-pre.service - Ignition env setup.
[7.3] systemd[1]: Detected first boot.
[7.4] systemd[1]: Hostname set to <flatcar-demo>.
[7.6] systemd[1]: Populated /etc with preset unit settings.
\x1b]8;;file:///boot\x1b\\flatcar-demo login: core (automatic login)\x1b]8;;\x1b\\
"""


def test_boot_replay_preserves_real_messages_and_order_without_console_controls():
    selected = select_boot_lines(CAPTURE.replace("\n", "\r\n"))
    assert len(selected) == 7
    assert selected[2] == (
        "[2.9] systemd[1]: Starting ignition-setup-pre.service - Ignition env setup..."
    )
    assert selected[-1] == "flatcar-demo login: core (automatic login)"
    assert "\x1b" not in "\n".join(selected)
    assert " ".join(" ".join(boot_rows(CAPTURE, 58)).split()) == " ".join(
        " ".join(selected).split()
    )


def test_boot_replay_rejects_missing_or_out_of_order_evidence():
    with pytest.raises(ValueError, match="Detected first boot"):
        select_boot_lines(CAPTURE.replace("Detected first boot.", "Unrelated message."))
    reordered = CAPTURE.replace("flatcar-demo login: core (automatic login)", "")
    with pytest.raises(ValueError, match="flatcar-demo login"):
        select_boot_lines("flatcar-demo login: core (automatic login)\n" + reordered)
