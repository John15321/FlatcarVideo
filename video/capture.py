"""Capture real first-boot results from one disposable, loopback-only QEMU VM."""

import argparse
import json
import shlex
import socket
import subprocess
import time

from video.common import BUILD, CACHE, digest, download

RELEASE = "4757.2.4"
BASE = f"https://stable.release.flatcar-linux.net/amd64-usr/{RELEASE}"
CAPTURE = BUILD / "capture"


def run(command, **kwargs):
    return subprocess.run(command, check=True, text=True, capture_output=True, **kwargs)


def capture():
    CAPTURE.mkdir(parents=True, exist_ok=True)
    image = download(
        f"{BASE}/flatcar_production_qemu_image.img",
        CACHE / f"flatcar-{RELEASE}.qcow2",
    )
    checksums = download(
        f"{BASE}/flatcar_production_qemu_image.img.DIGESTS",
        CACHE / f"flatcar-{RELEASE}.DIGESTS",
    )
    sha512_lines = [line for line in checksums.read_text().splitlines() if len(line.split()) == 2]
    expected = next(line.split()[0] for line in sha512_lines if len(line.split()[0]) == 128)
    if digest(image, "sha512") != expected:
        raise ValueError(f"Flatcar image checksum mismatch: {image}")

    key = CAPTURE / "demo_ed25519"
    if not key.exists():
        run(["ssh-keygen", "-t", "ed25519", "-f", str(key), "-N", "", "-C", "video-demo"])
    public_key = key.with_suffix(".pub").read_text().strip()
    config = f"""variant: flatcar
version: 1.0.0
passwd:
  users:
    - name: core
      ssh_authorized_keys:
        - {public_key}
storage:
  files:
    - path: /etc/hostname
      mode: 0644
      contents:
        inline: flatcar-demo
systemd:
  units:
    - name: hello-world.service
      enabled: true
      contents: |
        [Unit]
        Description=Hello from a declarative configuration
        Requires=docker.service
        After=docker.service network-online.target
        Wants=network-online.target
        [Service]
        Type=oneshot
        RemainAfterExit=yes
        ExecStart=/usr/bin/docker run --rm hello-world
        Restart=on-failure
        RestartSec=5
        [Install]
        WantedBy=multi-user.target
"""
    config_path = CAPTURE / "config.bu"
    config_path.write_text(config)
    ignition = CAPTURE / "config.ign"
    ignition.write_text(run(["butane", "--strict", "--pretty", str(config_path)]).stdout)

    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        port = reservation.getsockname()[1]
    command = [
        "qemu-system-x86_64",
        "-enable-kvm",
        "-cpu",
        "host",
        "-smp",
        "2",
        "-m",
        "1536",
        "-drive",
        f"file={image},if=virtio,format=qcow2",
        "-snapshot",
        "-fw_cfg",
        f"name=opt/com.coreos/config,file={ignition}",
        "-netdev",
        f"user,id=network,hostfwd=tcp:127.0.0.1:{port}-:22",
        "-device",
        "virtio-net-pci,netdev=network",
        "-display",
        "none",
        "-serial",
        f"file:{CAPTURE / 'boot.log'}",
        "-monitor",
        "none",
    ]
    ssh = [
        "ssh",
        "-i",
        str(key),
        "-p",
        str(port),
        "-o",
        "BatchMode=yes",
        "-o",
        "IdentitiesOnly=yes",
        "-o",
        "ConnectTimeout=3",
        "-o",
        "StrictHostKeyChecking=accept-new",
        "-o",
        f"UserKnownHostsFile={CAPTURE / 'known_hosts'}",
        "core@127.0.0.1",
    ]
    records = []
    with (CAPTURE / "qemu.log").open("w") as log:
        process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 360
            while True:
                if process.poll() is not None:
                    raise RuntimeError(f"QEMU exited early; inspect {CAPTURE / 'qemu.log'}")
                ready = subprocess.run(
                    [*ssh, "systemctl is-active hello-world.service"],
                    text=True,
                    capture_output=True,
                    timeout=10,
                    check=False,
                )
                if ready.returncode == 0:
                    break
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"VM did not become ready; inspect {CAPTURE / 'boot.log'}")
                time.sleep(3)

            commands = [
                ("hostname", 0),
                ("grep -E '^(NAME|VERSION|ID)=' /etc/os-release", 0),
                ("systemctl is-active hello-world.service", 0),
                ("journalctl -u hello-world.service -o cat --no-pager", 0),
                ("sudo touch /usr/flatcar-video-proof", 1),
                ("findmnt -no TARGET,OPTIONS /usr", 0),
            ]
            for remote, expected_code in commands:
                result = subprocess.run(
                    [*ssh, remote], text=True, capture_output=True, timeout=30, check=False
                )
                output = (result.stdout + result.stderr).strip()
                if result.returncode != expected_code or not output:
                    raise RuntimeError(f"Unexpected result for {shlex.quote(remote)}: {output}")
                records.append(
                    {"command": remote, "output": output, "returncode": result.returncode}
                )
                print(f"$ {remote}\n{output}", flush=True)
        finally:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
            key.unlink(missing_ok=True)
            key.with_suffix(".pub").unlink(missing_ok=True)

    if "Hello from Docker!" not in records[3]["output"]:
        raise ValueError("Container greeting missing from captured journal")
    if "Read-only file system" not in records[4]["output"]:
        raise ValueError("Read-only filesystem proof missing")
    result = {
        "release": RELEASE,
        "image_url": f"{BASE}/flatcar_production_qemu_image.img",
        "image_sha512": expected,
        "captured_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "records": records,
    }
    (CAPTURE / "demo.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"Captured real demo: {CAPTURE / 'demo.json'}", flush=True)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    capture()
