# Operating System as Code: Introduction to Flatcar Linux

> **Implementation status:** the revised 8:37 candidate is rendered at 1920x1080, 30 fps, with a slower hello-world YAML walkthrough before the provisioning explanation. All 15 tests, lint, formatting, full decoding, local speech/caption alignment, A/B motion, fleet/storage motion and all nine chapter handoffs passed. The changed code and transitions were inspected in the final encoded film. An audit of all 15,517 frames found no single-frame flash candidates or unsafe edge content; all ten clip signatures match current source. The four-hour independent review window ended on 9 December 2026 at 15:25 CET; subsequent explicit revisions were completed afterward. The schedule remains stopped. Source lives in `video/`, outputs in `build/video/`, and the completed cut is archived under `build/video/four-hour-review/pass-08/`. Publication remains pending.

## Direction

### Flow revision

**Implemented:** the directed cut removes the deck frame entirely: no persistent
logo, chapter counter, divider, footer or progress rail. The supplied reference,
[LearnThatStack's LLM explainer](https://www.youtube.com/watch?v=NKnZYvZA7w4),
was inspected through its public storyboard previews. The useful principles
are generous negative space, a single focal diagram, brief typography,
progressive construction and close-up explanations. Its footage, illustrations,
script and colour scheme are not reused.

The visual protagonist is one machine. Open with infrastructure, applications
and container environments already defined as code. Ask why the OS is different,
then show two identical servers diverging through individual fixes. The Dockerfile
workflow makes the contrast tangible: rebuild and recreate instead of hand-editing
the running container. Preserve durable data outside it. Reveal Flatcar as the
same source-driven thinking applied to the OS, using a versioned image and a
reviewed configuration. That foundation
becomes the container host, opens into writable/read-only layers, accepts a
first-boot configuration, becomes the actual boot-log replay and terminal demonstration, and opens
into the two update slots. Objects travel and change purpose instead of each
narration beat replacing an entire slide. Brand identification belongs in the
introduction and closing, not on every shot.

The Dockerfile comparison is the narrative pivot, not another introductory
definition: if you would rebuild and recreate a container, why hand-maintain
its operating system? The same source-driven discipline makes the OS replaceable.
Who or what performs a rollout, and when, is the operator's choice. Keep data
on partitions or persistent volumes that are preserved or reattached across
reprovisioning. Applications and their data are the point, not the identity
of a particular machine. Resolve the opening by returning to those two servers.

Introduce a simple hello-world configuration before the provisioning flow, not
after a discussion of persistent partitions. Start with what the YAML is and
the range of initial OS settings it can declare. Walk through the systemd
service, enabling it at boot, and the command that runs the container. Only then
explain how Butane translates that source and Ignition applies it on first boot.
Keep the SSH-key detail out of the narration.

Use the full widescreen composition, not a small diagram in a central cluster.
Spread sources and destinations across the frame and enlarge single-machine
shots. Introduce the second server in place, rather than flying a text-heavy
copy across the first. Keep typography and connectors outside neighboring objects.
One focal action should occupy each shot. Simplify the host before multiplying
it into VMs. Show the common image/hash once, enlarge the corrupted block and
replace a mismatch label with the panic outcome. Clear Git/IaC annotations before
first boot. For replacement, retain one stationary data object while the host
disconnects, disappears, returns and reconnects. Keep the hello-world service
excerpt large and highlight one relevant section at a time.

Preserve the real demo evidence and the verified technical distinctions. Time visual actions
through each narration beat rather than doing all motion in its first second.
Keep the original A/B versions and slot colours. Use short contextual labels
only where they explain the mechanism, and keep the lower area clear for captions.
Match-cut semantic objects across chapter render boundaries; preserve
local-only production and editable source.

Make a roughly seven-to-eight-minute, English-language introduction for viewers who have
never used an immutable operating system. Briefly explain containers too.
Use narrated 2D motion graphics with short, real terminal recordings.
This is a video built for its medium, not a narrated slide export.
The production pipeline must run programmatically with no paid tools or services
and no required manual timeline editing.

The central idea is already in the Poland talk: "Everything is code. Almost."
Move from the problem of individually maintained hosts to a versioned OS image,
declarative first-boot provisioning, atomic updates and optional extensions.
End by showing a real machine doing what its configuration declared.

Use the actual bundled Overpass Regular and Bold fonts, not a substitute.
Keep the presentation's navy `#12172B`, cyan `#09BAC8` and white `#FFFFFF`,
with amber `#F6B73C` for extensions and staged-update amber `#FFB84D`.
Animate individual layers, arrows and A/B slots instead of moving a screenshot
of an entire slide. Keep text sparse and readable on a phone.

## Recommended tools

| Job | Proposed tool | Why and constraints |
|---|---|---|
| Motion graphics | Manim Community, Python | MIT-licensed animation engine with CLI rendering. Code each diagram, transition and highlight as a scene. Manage project dependencies with uv. |
| Assembly and audio | FFmpeg and ffprobe | Free software, LGPL/GPL depending on the build. Assemble scenes and demo clips, mix/normalize narration, inspect durations and encode the final video without a GUI. |
| Local narration | Piper | GPL-3.0 local text-to-speech engine. Select a voice whose own model license permits the intended publication; engine licensing does not settle voice-model rights. Human-recorded narration remains an optional replacement. |
| Demo capture | Scripted local QEMU sessions and terminal recording | Capture real commands and output, then render the recording into a legible terminal scene. Preserve actual output and label shortened waits. No OBS interaction should be required. |
| Captions | Source-text SRT, aligned with local faster-whisper | Preserve the authored wording and use local word timestamps for timing. No transcription service is required. |

**Recommendation:** Manim + FFmpeg + local Piper narration. AI assists with
the script and animation code, not with generating technical content as pixels.
No subscription, paid API, watermark service or manual editing application
is required. Local compute, storage and electricity are still needed.

Motion Canvas is an MIT-licensed TypeScript alternative for 2D animation, but
keep one primary renderer rather than mixing animation frameworks. Prefer
Manim here for its direct command-line rendering workflow.

The earlier Remotion recommendation is superseded: its organizational license
can require payment, and it is not an OSI-open-source tool. ElevenLabs and
Runway are also excluded from the zero-paid-service pipeline. Blender, OBS,
Shotcut and Kdenlive are free/open-source options, but are not dependencies
of this programmatic 2D approach.

## Storyboard

Timings follow generated narration and are written into the YouTube description.
The revised script leaves space for visual pauses.
Explain immutability before introducing Butane or Ignition.

| Chapter | Story beat | Visual and reusable source |
|---|---|---|
| 1 | Everything as code, except the OS? | Infrastructure, application source and Dockerfile span the frame. Two servers drift; edit/build/recreate contrasts with manual maintenance. Reveal Flatcar after the rhetorical OS question. |
| 2 | Meet Flatcar | Place Flatcar on the machine and containers above it. Explain their roles positively, distinguish Docker/containerd runtimes from optional Kubernetes/k3s orchestration, then show supported environments. |
| 3 | What immutable actually means | A lock marks the read-only base. Three simplified VMs share a trusted image and expected hash. Linux kernel dm-verity checks a read; an altered block produces a panic instead of being accepted. Every VM verifies the expected protected base. Writable state is separate. |
| 4 | Start with hello-world | Introduce readable YAML and declarative OS setup. Slowly highlight the systemd service, `enabled: true`, `contents` and `ExecStart` in one simple excerpt. |
| 5 | From configuration to first boot | Explain the reviewed recipe in Git/IaC, Butane translating YAML to JSON, Ignition reading and applying it on first boot, then systemd starting hello-world. Follow with operator-chosen reprovisioning while persistent data stays in place. |
| 6 | A real machine | Scroll actual selected QEMU boot messages into the login prompt, then show captured OS identity, hostname, container service output and a failed write to `/usr`. |
| 7 | A/B updates | Animate the original five numbered stages, preserving the slot colours, example versions and passive-slot lifecycle. |
| 8 | System extensions | Return to the chosen stack: how do you add host tools? Reveal the original amber-on-read-only-base concept as a compatible extension. No extra cluster installation tutorial. |
| 9 | Bring it together | Distinguish artifact lifecycles, return to the original two servers, and resolve the story around replaceable foundations and preserved data. |
| 10 | Where to start | One local VM, flatcar.org and verified demo-source links in the description. |

Leave GPU drivers, vLLM and Triton for a follow-up video. Omit event schedules,
booth locations, adopter logo walls and most governance detail from this
evergreen introduction.

## Source map

Paths below identify the original optional reference checkouts, which are
ignored rather than included in this repository. Required render assets are
bundled in `video/assets/`; the build does not read the checkouts.
Existing assets are references and
candidate reuse, not an assumption that all embedded third-party material is
cleared for redistribution.

| Material | Local source |
|---|---|
| Main narrative | `cloud-native-days-poland-2026/slides.md` |
| Provisioning animation reference | `kubecon-na-2026-/assets/diagrams/ignition-first-boot.d2` and `.svg` |
| Immutable layers reference | `cloud-native-days-poland-2026/assets/diagrams/immutable-layers.d2` and `.svg` |
| A/B update explanation | `cloud-native-days-poland-2026/slides.md`, its inline five-stage A/B slide and the `.ab-*` rules in `themes/flatcar/base.css` |
| Extension explanation | `kubecon-na-2026-sysext-lightning/slides.md` and `kubecon-na-2026-sysext-lightning/assets/diagrams/os-with-sysext.d2` |
| First-boot proof | `kubecon-na-2026-/demos/01-getting-started-on-flatcar-on-qemu/` |
| Extension proof | `kubecon-na-2026-/demos/02-system-extensions/` |
| Optional Kubernetes proof | `kubecon-na-2026-/demos/03-deploy-kubernetes-with-flatcar/`, including its existing `demo.cast` |

Rebuild conceptual diagrams as separately animatable elements where necessary.
The existing SVGs can serve as references or static inserts, but do not assume
their exported structure supports convenient per-element animation.

## Production and review

```mermaid
flowchart LR
  S["Script and storyboard"] --> P["20-30 second style pilot"]
  P --> N["Narration and real demo capture"]
  N --> A["Timed animation and assembly"]
  A --> Q["Technical, audio and caption review"]
  Q --> E["MP4, subtitles and YouTube description"]
  classDef step fill:#12172B,color:#FFFFFF,stroke:#09BAC8;
  class S,P,N,A,Q,E step;
```

Use an opening pilot to check the look, movement, pacing and narration approach.
Then generate narration and demos, and time the scenes to them.
Target 1920x1080, 16:9, 30 fps with a separate corrected subtitle file.
Keep generated previews and renders in an ignored build directory when the
production pipeline is rerun.

Keep narration text, scene definitions and timings as source files. A build
entry point should generate per-scene narration, measure audio duration, render
Manim scenes to those timings, incorporate terminal recordings, assemble and
normalize the audio/video with FFmpeg, and export MP4 and SRT deliverables.
Cache intermediate outputs so a wording correction need not rebuild everything.
The implemented Makefile targets are documented in the root README.
Speech checks and caption alignment use a local Whisper model; full-video
decoding, stream timing checks and per-beat review frames validate the result.

Before publication, verify the demonstrated configs and commands in a disposable
local VM. Do not provision cloud infrastructure for this intro. Remove personal
paths, account identifiers and credentials from capture. Check asset licenses,
font redistribution terms, branding and any music rights. Do not reuse event
photos or company logos just because they are present in a deck.

Technical review must distinguish the immutable base from writable state:
Ignition is first-boot provisioning, not continuous reconciliation; immutable
does not mean all state is read-only or that drift is impossible. A/B OS rollback
does not revert application data or all configuration, and does not guarantee
workload health. Do not imply that an arbitrary sysext inherits the base image's
verification or atomic-update lifecycle.

The Dockerfile comparison is an analogy for declarative setup, not an image-build
equivalence. Butane configures a prebuilt OS image. The user's IaC/template
tooling renders templates; Butane is not presented as a native template engine.
Git holds the desired OS setup, not live application data or a complete backup.
The Dockerfile analogy extends to lifecycle choices: manual or automated tooling
can recreate/reprovision when the operator chooses. Storage must deliberately
be preserved or reattached; a separate partition is not itself a backup.

For the fleet illustration, use the same OS image and expected hash. dm-verity
is a Linux kernel feature that verifies protected blocks on read, not a
cross-node comparison service or a promise that writable state is identical.
The fleet-wide assurance is that VMs using the same trusted image and expected
hash verify the same protected base. Altered blocks fail when read; this is not
a claim that no tampering can occur anywhere or that unread blocks are scanned
continuously.
Flatcar's boot setup explicitly enables `--panic-on-corruption`, confirmed in
the [pinned bootengine source](https://github.com/flatcar/bootengine/blob/1b557b4c39c5af1064da60c7b82996acf6009bc4/minimal-init#L137).
The [kernel documentation](https://docs.kernel.org/admin-guide/device-mapper/verity.html)
describes verification and the failure modes. Show corruption being detected
when the affected block is read. The panic is an illustration, not a recorded
corruption experiment.

The boot terminal replays selected, chronological lines from the existing
`build/video/capture/boot.log`. Preserve their wording and timestamps, strip only
console controls, wrap for readability and label timing as condensed.
Do not treat boot-time feature warnings as the illustrated corruption event.

Validate pronunciation and captions for Flatcar, Butane, Ignition, sysext and
Kubernetes. Explain any edited-out boot waits; do not present invented terminal
output as recorded proof. Review the final encoded video, including demo text
legibility at phone size, narration intelligibility and caption timing.

## Decision log

| Status | Decision | Reason |
|---|---|---|
| Implemented | Beginner-first, animation-led introduction | Explain immutability before provisioning tools; do not repeat the conference talk structure. |
| Required | Free tools and a fully programmatic 2D pipeline | User requirements: no payment and programmatic production of the whole video. |
| Required | Original presentation palette, Overpass and A/B diagram | Explicit user direction; preserve the five-stage update explanation. |
| Implemented | Manim Community and FFmpeg | Open-source tools with direct command-line rendering and assembly. Supersedes Remotion. |
| Implemented | Persistent animated A/B slots | Interpret the original five-stage table with image writes, a reboot handover and an optional rollback path. Never imply application data is restored. |
| Implemented | Continuous A/B entrance | Keep the slots visible across the demo handoff instead of replaying their entrance. Check intermediate encoded frames to catch a disappearing subject. |
| Implemented | Token-aware code and semantic motion | Pygments handles YAML, embedded units and shell. Animate provisioning, immutable writes, containers and extension merging, not just slide transitions. |
| Implemented | Flowing, object-led film rather than slide framing | User prefers the supplied LearnThatStack reference. Remove repeated branding and carry the machine, image and configuration through the explanation. |
| Implemented | Container-to-OS analogy and two-job provisioning | Explain edit/rebuild/recreate, then Butane preparation and Ignition first boot. Keep JSON subordinate to the readable source. |
| Implemented | Lock and Git icons, desired setup in IaC | Make read-only tangible and configuration ownership explicit without confusing Git with runtime storage or continuous reconciliation. |
| Candidate | As-code hook and lifecycle payoff | Establish the source-driven stack, show two drifting servers, contrast Dockerfile/recreate with hand-editing, then reveal Flatcar. Return to the servers near the end. |
| Candidate | Expanded widescreen staging | Larger hosts, documents and server pairs, broad source-to-destination layouts, and in-place entrances replace the small central cluster. |
| Candidate | Simplified fleet, storage and code shots | Independent direction review found excessive labels and small text. Use large protected bases, stationary storage and separate code excerpts. |
| Candidate | Actual boot-log replay | Scroll selected captured messages, with condensed timing explicitly labelled, before captured shell results. |
| Implemented | Balanced caption endings | Avoid flashing a final word or short phrase. Keep speech-word alignment, reject cues under one second or over 25 characters per second. |
| Implemented | Hello-world before the toolchain | Give YAML, systemd and the container command context before naming the preparation/application steps. Retain the same service through the first-boot animation; omit the SSH-key aside. |
| Implemented | Runtime choice and extension callback | Show Docker/containerd separately from optional Kubernetes/k3s. Later ask how to add compatible host tools, then reveal a system extension. Clear labels before moving the host through their area. |
| Implemented | Fleet-wide integrity payoff | After the altered VM panics, brighten matching nodes and explain the shared expected base. Scope assurance to a trusted image/hash and protected blocks checked on read, not whole-machine live state. |
| Completed | Four-hour independent review window | Scheduled script and direction iterations ran until 15:25 CET on 9 December 2026. Finish explicit last-minute revisions, verify the final cut and stop the scheduler. |
| Implemented | Explain why and how updates arrive | Security and bug fixes motivate A/B. Downloads/staging and reboots are automatic by default, with reboot policy coordinated with workloads, as described in the [update strategy documentation](https://www.flatcar.org/docs/latest/updates-releases/releases/update-strategies/). |
| Implemented | Local QEMU proof only | Real first-boot results, with no cloud costs or provisioning. |
| Implemented | Local Piper `en_US-ljspeech-high` narration | The upstream voice repository is MIT-labelled; this voice's model card identifies the LJ Speech dataset as public domain. No paid speech service. |
| Pending | Publication review | The completed local cut is not an uploaded video or a claim of project endorsement. |

## Tool references

Official pages checked on 9 December 2026:

- [Manim Community license](https://github.com/ManimCommunity/manim/blob/main/LICENSE)
- [Manim quickstart and CLI rendering](https://docs.manim.community/en/stable/tutorials/quickstart.html)
- [Manim installation with uv](https://docs.manim.community/en/stable/installation/uv.html)
- [FFmpeg licensing](https://ffmpeg.org/legal.html)
- [Piper engine](https://github.com/OHF-Voice/piper1-gpl)
- [Piper voice-model licensing guidance](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/VOICES.md)
- [Motion Canvas license](https://github.com/motion-canvas/motion-canvas/blob/main/LICENSE)
- [Remotion pricing, for the superseded option](https://www.remotion.dev/pricing)
