# Operating System as Code: Introduction to Flatcar Linux

Source for an animated Flatcar introduction, rendered locally with Manim,
Piper narration and FFmpeg. The terminal sequences use real output captured
from a disposable Flatcar QEMU VM.

## Build

Run `make` from this directory. It restores the locked Python environment,
runs lint and tests, captures the demo when missing, renders the full film,
aligns subtitles with local speech recognition and verifies the encoded result.
The default is 1920x1080 at 30 fps.

The finished video is `build/video/flatcar-introduction.mp4`. The same directory
contains the `.srt` subtitles, `-youtube.txt` description, provenance manifest,
verification report and review images.

| Target | Result |
|---|---|
| `make` | Build and verify the full-resolution film. |
| `make preview` | Build and verify the full film at 480p. |
| `make sample` | Build and verify the opening at 480p, without a VM capture. |
| `make check` | Restore dependencies, then run Ruff and the focused tests. |
| `make capture` | Capture missing VM evidence without rendering. |

Builds reuse local narration, models, VM images and rendered chapter clips.
Generated files can be removed and rebuilt; they are not repository inputs.
No target publishes a video, creates cloud resources or installs system packages.

### Host prerequisites

The complete pipeline requires Linux on x86-64 with read/write access to
`/dev/kvm`. Install these host tools before building:

| Requirement | Purpose |
|---|---|
| GNU Make and uv | Run the build and restore Python dependencies. uv supplies the required Python version. |
| C compiler, pkg-config, Cairo and Pango development libraries | Build Manim's native dependencies. Homebrew library paths are detected when available. |
| curl and ffprobe | Download models/images and inspect encoded streams. |
| qemu-system-x86_64, butane, ssh and ssh-keygen | Capture the real first-boot demonstration. |

The first build downloads Python dependencies, local speech models and the
pinned Flatcar image. The guest pulls Docker's hello-world image. Allow several
gigabytes of disk space. Rendering and local speech recognition use the CPU;
no paid API, GPU or GUI editor is required. The sample target does not need
QEMU, KVM or Butane.

## Source and assets

Edit `video/story.json` for narration, `video/film.py` for direction and
`video/scenes.py` for shared graphics. See [production details](video/README.md)
and the [creative proposal and decision log](docs/flatcar-introduction-video-proposal.md).

Required fonts and the Flatcar icon are bundled under `video/assets/`, so the
build does not depend on sibling repositories or fonts installed on the host.
Overpass and Adwaita Mono retain their included font licenses. The icon
identifies Flatcar; its use does not imply project endorsement. Model and tool
licenses are separate, with sources linked in the generated description.

The original presentations and demos were reference material. Their existing
local checkouts are ignored and are not needed to build this repository:
[KubeCon presentation](https://github.com/John15321/kubecon-na-2026-),
[Poland presentation](https://github.com/John15321/cloud-native-days-poland-2026)
and [demos](https://github.com/John15321/demos).

The repository includes authored source, the dependency lockfile and required
source assets. `.gitignore` excludes rendered media, captures, downloaded models
and images, virtual environments, caches, local command scripts and reference
checkouts. Temporary guest SSH keys and captured provisioning files stay under
the ignored build directory; the capture deletes its private key on shutdown.
