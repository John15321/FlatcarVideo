# Flatcar introduction video

Locally rendered 2D motion graphics with synthetic narration and real output
from a disposable Flatcar QEMU VM. No paid services or GUI editor are required.
The current verified candidate is 8 minutes 37 seconds, at 1920x1080 and 30 fps.
The requested four-hour script and direction review window ended at 15:25 CET
on 9 December 2026. The final explicit revisions were completed afterward;
the review schedule is stopped.

## Deliverables

The full build writes `build/video/flatcar-introduction.mp4`, its `.srt`
subtitles, a `-youtube.txt` description with chapter timestamps, a provenance
manifest and a verification report. The opening-only build writes `sample.*`.
Build outputs and downloaded models are ignored, not committed.
The revised cut has passed full-file decoding, stream timing checks, local speech
recognition, caption alignment, encoded A/B motion checks and all nine joins
in both the chapter clips and the assembled film. Per-beat review
frames and full-resolution code, terminal, fleet, panic and storage-reconnection
frames have been inspected. Encoded checks also verify that corruption affects
only the illustrated VM, storage stays in place, and the replacement node
disconnects and reconnects.
The A/B entrance check also rejects slots disappearing after the chapter handoff.
Caption checks reject cues shorter than one second or faster than 25 characters
per second. Short trailing fragments are rebalanced with the preceding cue.
It has not been published.
The reviewed creative cut and matching verification/provenance reports are archived in
`build/video/four-hour-review/pass-08/`. Its full-frame audit is in
`build/video/four-hour-review/pass-08-temporal/`.
Later builds regenerate narration and VM evidence, so timings and hashes can
differ. The report beside the current MP4 describes that exact build.

The repository's default `make` target restores locked dependencies, runs lint
and tests, captures a demo if needed,
renders the video, aligns source-text captions with local speech recognition,
fully decodes the final MP4 and creates review frames. `make preview` renders
the full film at 480p; `make sample` builds and verifies the opening without
VM capture. `make check` runs lint, formatting checks and the focused tests.
See the root README for host prerequisites. None of these targets publishes anything.

## Dependencies

Use uv with Python 3.12. `pyproject.toml` and `uv.lock` define the environment.
Manim needs Cairo, Pango and their development headers available through
pkg-config during installation. The build entry point also discovers Homebrew
library paths when Homebrew is installed.

The initial demo capture additionally needs `qemu-system-x86_64`, `/dev/kvm`,
`butane`, `ssh` and `ssh-keygen`. It uses 1536 MB RAM and two virtual CPUs,
binds its SSH forwarding to loopback on a dynamically selected port, uses
snapshot mode, and terminates its own QEMU process after capture.
No cloud resources or container daemon are used on the host.

`ffprobe` must be on PATH. An FFmpeg executable with H.264 support comes from
the imageio-ffmpeg package, so the system FFmpeg need not provide libx264.
Headings and body text use the actual Overpass Regular and Bold TTF files
from the KubeCon presentation, bundled in `video/assets/fonts/` and registered
with Pango during rendering.
They do not use the older Poland deck's Inter fallback or a substitute font.
The source decks also supplied the bundled Flatcar icon. Terminal panels
use the bundled Adwaita Mono font. No reference checkout is needed to render.
Local speech recognition uses short decoding windows to avoid losing later
sentences after a short opening phrase. Source-text matching and caption-speed
checks still reject bad recognition; no unchecked timing fallback is used.

The first build needs internet access to download the Python environment,
Piper and Whisper models, and the Flatcar image. The guest pulls hello-world
from Docker Hub. Subsequent builds reuse local audio, models and chapter clips.
Downloads are not an upload of project content.

## Editing and provenance

Edit `story.json` for narration, `film.py` for shot direction and timed cues,
`scenes.py` for shared diagram/code/terminal assets, `highlighting.py` for token
colours, and `build.py` for audio/timeline assembly. Rendered chapters and
narration segments are cached. Technical terminology and reused visual concepts come
from the adjacent conference presentation repositories.

`build/video/capture/demo.json` contains the real command results; `boot.log`
retains the serial log. Terminal panels re-typeset those captured excerpts,
not a continuous screen recording. Displayed YAML is explicitly an excerpt.
The capture directory is ignored. The throwaway SSH keypair is deleted when
the QEMU session ends; only captured output and provisioning artifacts remain.

The Flatcar image is pinned to stable 4757.2.4 and checked against its official
SHA-512 digest over HTTPS. This is a checksum check, not GPG verification.
The demo container follows the original hello-world example; its resolved
image digest is preserved in the captured journal.

Piper uses `en_US-ljspeech-high`. Its upstream model card identifies the
training dataset as public domain; see the linked model card and LJ Speech
dataset in the generated description. Tool, model, font and branding rights
are separate. Both font licenses are included beside their bundled files.
The five-stage A/B sequence animates the original table as two persistent slots.
Image packets and a filling write bar show staging into the passive slot while
the active slot stays unchanged. The running pointer moves only on reboot.
A dashed rollback path indicates an available target, not a performed rollback.
The next image overwrites the other passive slot. Example versions and
active/passive/staged colours match the presentation.

YAML uses Pygments tokens, with separate systemd and shell lexing inside unit
block scalars. Keys, strings, booleans, numbers, comments and unit sections have
distinct colours; source indentation and monospace columns are preserved.
Terminal commands type onto the screen before the genuine captured output appears.
Other motion follows the machine through divergent manual changes, a replaceable
foundation, container close-ups, blocked writes, first-boot provisioning,
extension merging and node replication.
The opening starts with infrastructure, application source and Dockerfile across
the frame, then asks why the OS is different. Two servers drift before the
Dockerfile edit/build/recreate workflow provides the contrast. Flatcar is the
reveal, bringing that discipline to the host underneath containers. Larger
hosts and server pairs, wider layouts and in-place entrances keep the action
readable without a small central cluster. Runtime choices appear beside the
host only after it moves clear: Docker/containerd are distinguished from optional
Kubernetes/k3s orchestration. System extensions later answer how to add compatible
host tools for that chosen stack, without implying every tool requires an extension.
A lock marks the read-only base. Three simple
VMs illustrate a matching protected base from the same image and expected hash.
Linux kernel dm-verity verifies blocks on read; a corrupted block triggers
Flatcar's configured panic-on-corruption behavior. This is an illustration,
not a recorded corruption experiment. The healthy VMs brighten after the altered
node halts, reinforcing that every VM verifies the expected protected base.
This does not certify writable state or imply continuous scanning of unread blocks.
The Dockerfile question animates edit/rebuild/recreate before
introducing Butane as initial setup for a prebuilt OS image, not an image builder.
Git and IaC hold and template the desired setup; live data remains separate.
The first configuration example precedes the toolchain and storage explanation.
One hello-world service stays on screen while the narration introduces YAML,
declarative OS setup, `systemd`, `enabled`, the unit's `contents` and `ExecStart`.
There is no SSH-key aside. Then provisioning has two visible jobs: Butane
translates YAML into Ignition JSON, and Ignition reads and applies that
configuration on first boot. Systemd starts the declared hello-world service.
The operator chooses when and how to
recreate/reprovision. A stationary data volume disconnects from the old host
and reconnects to its replacement. The code is explicitly an excerpt; the full
captured demo configuration includes the unit's dependencies and boot target.
The boot terminal scrolls genuine selected messages from `capture/boot.log`,
preserving their timestamps and marking the replay as condensed. It then
continues into the captured command results from the same VM.
The verifier compares encoded write-bar frames, checks that the live slot does
not change during staging, checks all five slot-colour states and confirms
the boot pointer moves on reboot. It saves a separate `.motion-sheet.jpg`.
The primary palette is the presentation's navy `#12172B`, cyan `#09BAC8`
and white `#FFFFFF`, with its amber extension and staged-update accents.
The film has no persistent logo, title bar, footer, slide number or progress rail.
One machine and its image/configuration carry the narrative. Visual actions are
scheduled through the narration, not concentrated at each beat's entrance.
Chapter clips share matching handoff objects; encoded boundary comparisons check
that independent rendering does not create visible jumps.
No event photos, adopter logos, background music or third-party stock footage
are used.
