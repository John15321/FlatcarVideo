"""Editable vector scenes, using the visual language of the Flatcar decks."""

import json
import os
from contextlib import ExitStack
from pathlib import Path

from manim import (
    BOLD,
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    AddTextLetterByLetter,
    Arc,
    Arrow,
    Circle,
    Circumscribe,
    Create,
    CurvedArrow,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    FadeTransform,
    GrowFromCenter,
    GrowFromEdge,
    Indicate,
    LaggedStart,
    Line,
    MoveAlongPath,
    RoundedRectangle,
    Scene,
    SurroundingRectangle,
    SVGMobject,
    Text,
    Transform,
    TransformFromCopy,
    VGroup,
    config,
    linear,
    register_font,
)

from video.common import ASSETS, BUILD, FONT_FILES
from video.highlighting import highlighted_lines

NAVY = "#12172B"
PANEL = "#1E2540"
TEAL = "#09BAC8"
WHITE = "#FFFFFF"
MUTED = "#C9CEDD"
AMBER = "#F6B73C"
STAGED = "#FFB84D"
FONT = "Overpass"
MONO = "Adwaita Mono"
config.background_color = NAVY


def label(text, size=28, color=WHITE, width=12, bold=False, mono=False):
    item = Text(
        text,
        font=MONO if mono else FONT,
        font_size=size,
        color=color,
        weight=BOLD if bold else "NORMAL",
        line_spacing=1.15,
    )
    if item.width > width:
        item.scale_to_fit_width(width)
    return item


def card(title, subtitle="", color=TEAL, width=3.6, height=1.55, active=True):
    border = color if active else "#7A87A0"
    box = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=0.16,
        stroke_color=border,
        stroke_width=2,
        fill_color=PANEL,
        fill_opacity=1,
    )
    title_text = label(title, 28, color if active else MUTED, width - 0.4, bold=True)
    if subtitle:
        title_text.move_to(box.get_center() + UP * 0.24)
        sub = label(subtitle, 19, MUTED, width - 0.4).move_to(box.get_center() + DOWN * 0.35)
        return VGroup(box, title_text, sub)
    title_text.move_to(box)
    return VGroup(box, title_text)


def connect(a, b, color=TEAL):
    return Arrow(
        a.get_right() + RIGHT * 0.08,
        b.get_left() + LEFT * 0.08,
        buff=0.04,
        stroke_width=3,
        color=color,
        max_tip_length_to_length_ratio=0.18,
    )


def note(text, color=MUTED):
    return label(text, 24, color, 12.8).move_to(DOWN * 2.45)


def stack_row(title, subtitle, y, color=TEAL, width=10.4):
    box = RoundedRectangle(
        width=width,
        height=0.93,
        corner_radius=0.12,
        stroke_color=NAVY,
        fill_color=color,
        fill_opacity=1,
        stroke_width=2,
    )
    item = VGroup(
        box,
        label(title, 23, NAVY, width - 0.4, bold=True),
        label(subtitle, 17, NAVY, width - 0.4),
    )
    item.move_to(UP * y)
    item[1].move_to(box.get_center() + UP * 0.15)
    item[2].move_to(box.get_center() + DOWN * 0.22)
    return item


def pipeline(names, selected):
    result = VGroup()
    cards = []
    for index, (title, subtitle) in enumerate(names):
        tile = card(title, subtitle, width=3.55, active=index <= selected)
        tile.move_to(RIGHT * ((index - 1) * 4.25) + UP * 0.1)
        cards.append(tile)
        result.add(tile)
    result.add(connect(cards[0], cards[1]), connect(cards[1], cards[2]))
    return result


def problem(beat):
    if beat == 0:
        heading = label("Same beginning. Different histories.", 34).move_to(UP * 1.8)
        a = card("SERVER A", "same starting image", width=4.4, height=2.3).move_to(LEFT * 2.85)
        b = card("SERVER B", "same starting image", width=4.4, height=2.3).move_to(RIGHT * 2.85)
        for server in (a, b):
            server[1].shift(UP * 0.5)
            server[2].shift(DOWN * 0.4)
            components = VGroup(
                *[
                    RoundedRectangle(
                        width=3.65,
                        height=0.16,
                        corner_radius=0.04,
                        fill_color=MUTED,
                        fill_opacity=1,
                        stroke_width=0,
                    ).move_to(server.get_center() + UP * (0.25 - index * 0.27))
                    for index in range(3)
                ]
            )
            server.add(components)
        tiles = VGroup(a, b)
    elif beat == 1:
        heading = label("Replace the foundation. Keep it known.", 34).move_to(UP * 1.8)
        a = card("OS IMAGE v1", "a known starting point", width=4.4).move_to(LEFT * 2.85)
        b = card("OS IMAGE v2", "a complete replacement", width=4.4).move_to(RIGHT * 2.85)
        tiles = VGroup(a, b, connect(a, b))
    else:
        heading = label("OPERATING SYSTEM AS CODE", 32, TEAL, bold=True).move_to(UP * 1.8)
        tiles = pipeline(
            [
                ("Versioned image", "your foundation"),
                ("Reviewed config", "your machine's identity"),
                ("New machine", "ready for workloads"),
            ],
            2,
        )
    return VGroup(
        heading,
        tiles,
        note(
            [
                "Small manual changes can add up to different machines.",
                "Version the operating system, not its history of fixes.",
                "Introduction to Flatcar Container Linux",
            ][beat]
        ),
    )


def identity(beat):
    logo_path = ASSETS / "flatcar-icon-color.svg"
    logo = SVGMobject(str(logo_path)).scale_to_fit_height(1.35).move_to(LEFT * 4.6 + UP * 1.1)
    name = label("Flatcar", 66, WHITE, bold=True).move_to(RIGHT * 0.3 + UP * 1.2)
    sub = label("Container Linux", 30, MUTED).next_to(name, DOWN, aligned_edge=LEFT, buff=0.15)
    tiles = VGroup()
    choices = [
        [("Free", "open source"), ("Community", "CNCF project"), ("Linux", "for containers")],
        [
            ("Minimal base", "focused host"),
            ("Containers", "application dependencies"),
            ("Automation", "repeatable provisioning"),
        ],
        [
            ("Cloud", "public and private"),
            ("Virtual machines", "including local QEMU"),
            ("Bare metal", "your hardware"),
        ],
        [("Provisioning", "declarative"), ("Base OS", "immutable"), ("Updates", "atomic")],
    ][beat]
    for i, (title, description) in enumerate(choices):
        tiles.add(card(title, description).move_to(RIGHT * ((i - 1) * 4.2) + DOWN * 1.0))
    if beat == 1:
        tiles = VGroup(
            card("Flatcar: minimal host operating system", width=11, height=0.7).move_to(
                DOWN * 1.55
            ),
            *[
                card("Container", "app + its libraries", width=3.3, height=1.05).move_to(
                    RIGHT * ((index - 1) * 3.8) + DOWN * 0.48
                )
                for index in range(3)
            ],
        )
    return VGroup(
        logo,
        name,
        sub,
        tiles,
        note("A foundation for workloads, not another application platform."),
    )


def provision(beat):
    items = pipeline(
        [
            ("Butane YAML", "config.bu"),
            ("Ignition JSON", "config.ign"),
            ("First boot", "users, files, services"),
        ],
        min(beat, 2),
    )
    over = label(
        [
            "Start with an OS image.",
            "Write YAML. Translate it.",
            "Apply before the normal system starts.",
            "Then systemd starts the services.",
            "First boot is not continuous reconciliation.",
        ][beat],
        33,
        WHITE,
        12.4,
        bold=True,
    ).move_to(UP * 1.8)
    below = label(
        "Disk image + configuration"
        if beat == 0
        else "butane"
        if beat == 1
        else "Ignition runs early in boot"
        if beat == 2
        else "Configured machine -> running workloads"
        if beat == 3
        else "Later configuration changes need their own rollout.",
        25,
        AMBER if beat == 4 else TEAL,
    ).move_to(DOWN * 1.35)
    return VGroup(
        items,
        over,
        below,
        note("One image. An explicit configuration. A repeatable starting point."),
    )


def code_text(line, size=18, width=12):
    indent = len(line.text) - len(line.text.lstrip(" "))
    colours = {
        f"[{max(span.start - indent, 0)}:{span.end - indent}]": span.color
        for span in line.spans
        if span.end > indent
    }
    item = Text(
        line.text[indent:] or " ",
        font=MONO,
        font_size=size,
        color=WHITE,
        t2c=colours,
    )
    if item.width > width:
        item.scale_to_fit_width(width)
    return item


def config_diagram(beat, focus=None):
    lines = [
        "variant: flatcar",
        "version: 1.0.0",
        "storage:",
        "  files:",
        "    - path: /etc/hostname",
        "      contents:",
        "        inline: flatcar-demo",
        "systemd:",
        "  units:",
        "    - name: hello-world.service",
        "      enabled: true",
        "      contents: |",
        "        # ... other unit settings omitted",
        "        [Service]",
        "        ExecStart=/usr/bin/docker run --rm hello-world",
    ]
    if focus == "hostname":
        lines = lines[2:7]
    elif focus == "service":
        lines = lines[:2] + lines[7:]
    elif focus is not None:
        raise ValueError(f"Unknown configuration focus: {focus}")
    size = 30 if focus == "hostname" else 26 if focus else 18
    gap = 0.55 if focus == "hostname" else 0.34 if focus else 0.245
    top = (len(lines) - 1) * gap / 2 if focus else 1.68
    block = RoundedRectangle(
        width=12.8,
        height=4.2,
        corner_radius=0.16,
        stroke_color="#7A87A0",
        fill_color=PANEL,
        fill_opacity=1,
    ).move_to(UP * 0.05)
    code = VGroup()
    numbers = VGroup()
    character_width = label("MM", size, mono=True).width - label("M", size, mono=True).width
    for index, spec in enumerate(highlighted_lines("\n".join(lines), "yaml")):
        indent = (len(spec.text) - len(spec.text.lstrip(" "))) * character_width
        line = code_text(spec, size=size, width=11.2 - indent)
        y = top - index * gap
        line.move_to(LEFT * (5.66 - indent) + UP * y, aligned_edge=LEFT)
        code.add(line)
        numbers.add(label(str(index + 1), 12, MUTED, mono=True).move_to(LEFT * 6.05 + UP * y))
    return VGroup(
        block,
        code,
        numbers,
        label(
            f"config.bu / {focus} excerpt" if focus else "config.bu / YAML + embedded systemd unit",
            17 if focus else 13,
            MUTED,
        ).move_to(LEFT * 5.95 + UP * 1.98, aligned_edge=LEFT),
        note(
            [
                "config.bu excerpt: hostname + a container service",
                "SSH public key and full unit omitted from this excerpt.",
                "Review the source. Provision from a known base image.",
                "Pin workload versions separately from the OS.",
            ][beat],
            AMBER if beat in [1, 3] else MUTED,
        ),
    )


def demo(beat):
    capture = json.loads((BUILD / "capture" / "demo.json").read_text())
    records = capture["records"]
    panel = RoundedRectangle(
        width=12.8,
        height=4.2,
        corner_radius=0.16,
        stroke_color="#7A87A0",
        fill_color=NAVY,
        fill_opacity=1,
    ).move_to(UP * 0.05)
    dots = VGroup(*[Dot(color=color, radius=0.055) for color in [MUTED, AMBER, TEAL]])
    dots.arrange(RIGHT, buff=0.1).move_to(LEFT * 5.85 + UP * 1.8)
    title = label("REAL QEMU CAPTURE / EXCERPT", 16, MUTED).move_to(UP * 1.78)
    selected = [
        [records[1]],
        [records[0]],
        [
            records[2],
            {
                "command": records[3]["command"],
                "output": "\n".join(
                    line
                    for line in records[3]["output"].splitlines()
                    if "Hello from Docker!" in line or "installation appears" in line
                ),
            },
        ],
        [records[4]],
        [records[0], records[2], records[4]],
    ][beat]
    body = VGroup()
    y = 1.03
    for record in selected:
        spec = highlighted_lines("$ " + record["command"], "bash")[0]
        command = code_text(spec, size=22, width=11.7)
        command.move_to(LEFT * 5.95 + UP * y, aligned_edge=LEFT)
        output_lines = VGroup()
        y -= 0.48
        for line in record["output"].splitlines()[:4]:
            output = label(line, 22, AMBER if record.get("returncode") else WHITE, 11.7, mono=True)
            output.move_to(LEFT * 5.95 + UP * y, aligned_edge=LEFT)
            output_lines.add(output)
            y -= 0.4
        body.add(VGroup(command, output_lines))
        y -= 0.3
    return VGroup(
        panel,
        dots,
        title,
        body,
        note("Actual output. Boot waits and unrelated journal lines omitted.", AMBER),
    )


def immutable(beat):
    rows = VGroup(
        stack_row("Workloads", "containers and application state", 1.35, WHITE),
        stack_row("Configuration and data", "/etc and /var: writable", 0.22, WHITE),
        stack_row("Base operating system", "/usr: read-only, dm-verity protected", -0.91, TEAL),
    )
    if beat == 1:
        rows[0].set_opacity(0.35)
        rows[1].set_opacity(0.35)
    if beat == 2:
        rows[2].set_opacity(0.35)
    return VGroup(
        rows,
        note(
            [
                "Immutable base does not mean an entirely read-only machine.",
                "Protect the OS binaries and libraries.",
                "Your configuration and data still change.",
                "Application dependencies belong in containers.",
                "Less base drift. Not a substitute for security or backups.",
            ][beat],
            AMBER if beat == 4 else MUTED,
        ),
    )


def update_slot(name, version, state):
    fill = {"active": NAVY, "passive": "#EEF1F8", "staged": STAGED}[state]
    ink = WHITE if state == "active" else NAVY
    box = RoundedRectangle(
        width=4.7,
        height=1.75,
        corner_radius=0.16,
        stroke_width=2,
        stroke_color=TEAL if state == "active" else fill,
        fill_color=fill,
        fill_opacity=1,
    )
    letter = label(f"SLOT {name}", 24, TEAL if state == "active" else NAVY, bold=True)
    letter.move_to(UP * 0.48)
    value = label(version, 40, ink, bold=True).move_to(DOWN * 0.04)
    status = label(state.upper(), 16, ink).move_to(DOWN * 0.57)
    return VGroup(box, letter, value, status)


class UpdateDiagram(VGroup):
    """Keep the same two slots on screen throughout the original five stages."""

    captions = (
        "Active: navy / Passive: pale / New image: amber",
        "The live operating system keeps running during staging.",
        "The reboot is the handover. Coordinate it with workloads.",
        "OS rollback does not roll back application data.",
        "The passive slot is never automatically synchronized.",
    )

    def __init__(self):
        super().__init__()
        self.active = "A"
        self.versions = {"A": "1.2.3", "B": "1.2.3"}
        self.staged = None
        self.steps = VGroup()
        for index, name in enumerate(["Start", "Stage B", "Reboot", "Keep old", "Stage A"]):
            x = (index - 2) * 2.5
            dot = Circle(
                radius=0.14,
                color=TEAL if index == 0 else MUTED,
                fill_color=TEAL if index == 0 else NAVY,
                fill_opacity=1,
                stroke_width=1.5,
            ).move_to(RIGHT * x + UP * 1.99)
            number = label(str(index + 1), 12, NAVY if index == 0 else MUTED).move_to(dot)
            title = label(name, 17, WHITE if index == 0 else MUTED).move_to(RIGHT * x + UP * 1.61)
            self.steps.add(VGroup(dot, number, title))
        self.slots = VGroup(self.slot("A", "active"), self.slot("B", "passive"))
        self.pointer = self.boot_pointer("A")
        self.data = label("/var / workload data: separate from OS slots", 20, MUTED).move_to(
            DOWN * 1.38
        )
        self.caption = note(self.captions[0])
        self.rollback = VGroup()
        self.add(self.steps, self.slots, self.pointer, self.data, self.caption, self.rollback)

    @staticmethod
    def x(name):
        return -3.25 if name == "A" else 3.25

    def slot(self, name, state, version=None):
        return update_slot(name, version or self.versions[name], state).move_to(
            RIGHT * self.x(name) + DOWN * 0.12
        )

    def boot_pointer(self, name):
        title = label(f"RUNNING FROM {name}", 17, TEAL, bold=True).move_to(
            RIGHT * self.x(name) + UP * 1.14
        )
        arrow = Arrow(
            RIGHT * self.x(name) + UP * 0.98,
            RIGHT * self.x(name) + UP * 0.79,
            buff=0,
            color=TEAL,
            stroke_width=3,
            max_tip_length_to_length_ratio=0.6,
        )
        return VGroup(title, arrow)

    def stage_update(self, scene, name, version):
        if name == self.active:
            raise ValueError("An update must never overwrite the running slot")
        index = 0 if name == "A" else 1
        image = card("OS IMAGE", version, color=STAGED, width=1.65, height=0.85)
        image[1].move_to(UP * 0.16)
        image[2].move_to(DOWN * 0.2)
        image.move_to(UP * 1.03)
        flow = Arrow(
            image.get_left() if name == "A" else image.get_right(),
            RIGHT * self.x(name) + UP * 0.79,
            buff=0.07,
            color=STAGED,
            stroke_width=3,
        )
        scene.play(FadeIn(image, shift=DOWN * 0.25), Create(flow), run_time=0.6)
        writing = self.slot(name, "staged", version)
        writing[3].become(label("WRITING IMAGE...", 16, NAVY).move_to(writing[3]))
        scene.play(Transform(self.slots[index], writing), run_time=0.4)
        start = RIGHT * self.x(name) + DOWN * 0.89 + LEFT * 1.96
        bar = Line(start, start + RIGHT * 0.01, color=NAVY, stroke_width=6)
        full = Line(start, start + RIGHT * 3.92, color=NAVY, stroke_width=6)
        packets = VGroup(
            *[Dot(color=STAGED, radius=0.075).move_to(flow.get_start()) for _ in range(4)]
        )
        scene.add(bar, packets)
        scene.play(
            Transform(bar, full),
            LaggedStart(
                *[MoveAlongPath(packet, flow, rate_func=linear) for packet in packets],
                lag_ratio=0.35,
            ),
            run_time=3,
        )
        self.versions[name] = version
        self.staged = name
        scene.play(
            Transform(self.slots[index], self.slot(name, "staged")),
            FadeOut(bar),
            FadeOut(packets),
            FadeOut(flow),
            FadeOut(image),
            run_time=0.6,
        )
        scene.play(Indicate(self.pointer, color=TEAL, scale_factor=1.06), run_time=0.6)

    def reboot(self, scene):
        if self.staged is None:
            raise ValueError("A reboot transition needs a staged image")
        target = self.staged
        cycle = Arc(radius=0.29, start_angle=0.7, angle=5.1, color=TEAL, stroke_width=4)
        cycle.add_tip(tip_length=0.12)
        title = label("REBOOT", 16, TEAL).next_to(cycle, DOWN, buff=0.2)
        badge = VGroup(cycle, title)
        scene.play(FadeIn(badge), run_time=0.4)
        scene.play(cycle.animate.rotate(-2 * PI), run_time=1.2)
        scene.play(
            Transform(self.pointer, self.boot_pointer(target), path_arc=-PI / 12),
            Transform(self.slots[0], self.slot("A", "active" if target == "A" else "passive")),
            Transform(self.slots[1], self.slot("B", "active" if target == "B" else "passive")),
            run_time=1.3,
        )
        self.active, self.staged = target, None
        scene.play(FadeOut(badge), run_time=0.4)

    def play_beat(self, scene, beat):
        if beat:
            scene.play(
                self.steps[beat][0].animate.set_fill(TEAL).set_stroke(TEAL),
                self.steps[beat][1].animate.set_color(NAVY),
                self.steps[beat][2].animate.set_color(WHITE),
                Transform(self.caption, note(self.captions[beat], AMBER if beat >= 3 else MUTED)),
                run_time=0.4,
            )
        if beat == 0:
            scene.play(
                LaggedStart(*[GrowFromCenter(slot) for slot in self.slots], lag_ratio=0.3),
                run_time=1.2,
            )
            scene.play(Indicate(self.pointer, scale_factor=1.08, color=TEAL), run_time=0.7)
        elif beat in (1, 4):
            if beat == 4:
                scene.play(FadeOut(self.rollback), run_time=0.4)
                self.remove(self.rollback)
            self.stage_update(scene, "B" if beat == 1 else "A", "1.2.4" if beat == 1 else "1.2.5")
        elif beat == 2:
            self.reboot(scene)
        else:
            path = CurvedArrow(
                RIGHT * 3.25 + DOWN * 1.65,
                LEFT * 3.25 + DOWN * 1.65,
                angle=-PI / 12,
                color=MUTED,
                stroke_width=2,
            )
            dashed = DashedVMobject(path, num_dashes=35)
            title = label("A is an OS rollback target, not a data restore", 19, MUTED).move_to(
                DOWN * 2.08
            )
            self.rollback.add(dashed, title)
            scene.play(Create(dashed), FadeIn(title), run_time=1.3)
            scene.play(Circumscribe(self.slots[0], color=TEAL, buff=0.06), run_time=0.8)
            self.add(self.rollback)


def updates(beat):
    return UpdateDiagram()


def extensions(beat):
    base = stack_row("Flatcar base", "read-only OS image, unchanged underneath", -0.55)
    overlay = stack_row(
        "System extension",
        "kubelet   /   kubeadm   /   kubectl" if beat >= 2 else "a compatible filesystem image",
        0.65,
        AMBER,
    )
    view = label(
        "Visible /usr: base + extension" if beat >= 1 else "Add host software as an image",
        33,
        WHITE,
        bold=True,
    ).move_to(UP * 1.95)
    return VGroup(
        base,
        overlay,
        view,
        note(
            [
                "systemd-sysext",
                "Merged view, without rewriting the base image.",
                "Example: Kubernetes host components",
                "Compatibility, verification and updates need an explicit policy.",
            ][beat],
            AMBER if beat == 3 else MUTED,
        ),
    )


def workflow(beat):
    tiles = pipeline(
        [
            ("OS image", "versioned foundation"),
            ("Configuration", "reviewed initial setup"),
            ("Container host", "running your workloads"),
        ],
        2,
    )
    if beat == 1:
        tiles = VGroup(
            stack_row("Containers", "applications and their dependencies", 1.05, WHITE),
            stack_row(
                "Host extensions", "compatible components, separately versioned", -0.07, AMBER
            ),
            stack_row("OS image", "replace the base as one unit", -1.19, TEAL),
        )
    elif beat == 2:
        tiles = VGroup(
            *[
                card(
                    f"NODE {index + 1:02}", "same image + same config", width=3.6, height=1.8
                ).move_to(RIGHT * ((index - 1) * 4.25))
                for index in range(3)
            ]
        )
    upper = label(
        [
            "A base image and a configuration.",
            "Separate the lifecycles.",
            "Reproduce. Replace. Roll forward.",
            "Automated hosts for container workloads.",
        ][beat],
        34,
        WHITE,
        bold=True,
    ).move_to(UP * 1.85)
    return VGroup(
        tiles,
        upper,
        note(
            [
                "Image + configuration is a starting point, not all application state.",
                "OS updates / host extensions / application containers",
                "No undocumented history required.",
                "Cloud, virtual machines and bare metal",
            ][beat]
        ),
    )


def closing(beat):
    title = label("flatcar.org", 76, TEAL, bold=True).move_to(UP * 0.95)
    sub = label("Start with one local VM.", 36, WHITE).move_to(DOWN * 0.1)
    bottom = label(
        [
            "No cloud account required.",
            "Boot. Inspect. Run a container.",
            "Documentation and demo links in the description.",
            "A versioned foundation. Built for containers.",
        ][beat],
        26,
        MUTED,
    ).move_to(DOWN * 1.15)
    return VGroup(
        title, sub, bottom, note("Operating System as Code: Introduction to Flatcar Linux")
    )


VISUALS = {
    "problem": problem,
    "identity": identity,
    "provision": provision,
    "config": config_diagram,
    "demo": demo,
    "immutable": immutable,
    "updates": updates,
    "extensions": extensions,
    "workflow": workflow,
    "closing": closing,
}


class FlatcarChapter(Scene):
    chapter_index = 0

    def construct(self):
        with ExitStack() as fonts:
            for path in FONT_FILES:
                fonts.enter_context(register_font(str(path)))
            self.animate_chapter()

    def enter_board(self, visual, beat, previous, board):
        if isinstance(board, UpdateDiagram):
            if previous is None:
                self.play(
                    FadeIn(board.steps),
                    FadeIn(board.pointer),
                    FadeIn(board.data),
                    FadeIn(board.caption),
                    run_time=0.6,
                )
            board.play_beat(self, beat)
        elif visual == "demo":
            bezel = VGroup(board[0], board[1], board[2], board[-1])
            self.play(
                FadeIn(bezel) if previous is None else FadeTransform(previous, bezel),
                run_time=0.4,
            )
            for command, output in board[3]:
                self.play(AddTextLetterByLetter(command), run_time=1.5, rate_func=linear)
                self.play(
                    LaggedStart(
                        *[FadeIn(line, shift=UP * 0.06) for line in output], lag_ratio=0.15
                    ),
                    run_time=0.5,
                )
        elif visual == "config":
            if previous is None:
                self.play(
                    FadeIn(VGroup(board[0], *board[2:])),
                    run_time=0.5,
                )
                self.play(
                    LaggedStart(
                        *[FadeIn(line, shift=RIGHT * 0.08) for line in board[1]], lag_ratio=0.08
                    ),
                    run_time=1.7,
                )
            else:
                self.play(Transform(previous[-1], board[-1]), run_time=0.5)
        elif visual == "extensions":
            if previous is None:
                self.play(
                    GrowFromEdge(board[0], DOWN),
                    FadeIn(board[2]),
                    FadeIn(board[-1]),
                    run_time=0.7,
                )
                self.play(FadeIn(board[1], shift=LEFT * 7), run_time=1.3)
            else:
                self.play(Transform(previous, board), run_time=0.6)
        elif visual == "immutable":
            if previous is None:
                self.play(
                    LaggedStart(
                        *[GrowFromEdge(row, DOWN) for row in reversed(board[0])], lag_ratio=0.4
                    ),
                    FadeIn(board[-1]),
                    run_time=1.5,
                )
            else:
                self.play(Transform(previous, board), run_time=0.6)
        elif visual == "identity" and beat == 1:
            shell = VGroup(board[0], board[1], board[2], board[-1])
            self.play(FadeTransform(previous, shell), run_time=0.5)
            self.play(GrowFromEdge(board[3][0], DOWN), run_time=0.6)
            self.play(
                LaggedStart(
                    *[FadeIn(item, shift=DOWN * 1.4) for item in board[3][1:]], lag_ratio=0.3
                ),
                run_time=1.4,
            )
        elif visual == "workflow" and beat in (1, 2):
            self.play(FadeTransform(previous, VGroup(board[1], board[-1])), run_time=0.5)
            if beat == 1:
                self.play(
                    LaggedStart(*[GrowFromEdge(row, DOWN) for row in board[0]], lag_ratio=0.7),
                    run_time=2.2,
                )
            else:
                self.play(GrowFromCenter(board[0][0]), run_time=0.6)
                self.play(TransformFromCopy(board[0][0], board[0][1]), run_time=1.1)
                self.play(TransformFromCopy(board[0][1], board[0][2]), run_time=1.1)
        elif visual == "closing" and previous is None:
            self.play(AddTextLetterByLetter(board[0]), run_time=1, rate_func=linear)
            self.play(
                LaggedStart(*[FadeIn(part, shift=UP * 0.25) for part in board[1:]], lag_ratio=0.25),
                run_time=0.8,
            )
        elif previous is None:
            self.play(
                LaggedStart(*[FadeIn(part, shift=UP * 0.25) for part in board], lag_ratio=0.15),
                run_time=0.8,
            )
        else:
            self.play(FadeTransform(previous, board), run_time=0.6)
        if previous is not None and previous is not board:
            self.remove(previous)
        self.add(board)

    def semantic_motion(self, visual, beat, board):
        if visual == "problem" and beat == 0:
            a, b = board[1]
            self.wait(1.0)
            self.play(
                a[3][0].animate.set_fill(TEAL).stretch(0.82, 0, about_edge=LEFT),
                Transform(a[2], label("a package upgrade", 19, MUTED).move_to(a[2])),
                run_time=0.9,
            )
            self.wait(0.7)
            self.play(
                b[3][2].animate.set_fill(AMBER).stretch(0.65, 0, about_edge=RIGHT),
                b[0].animate.set_stroke(AMBER),
                Transform(b[2], label("a manual fix", 19, MUTED).move_to(b[2])),
                run_time=0.9,
            )
            self.play(a.animate.shift(LEFT * 0.25), b.animate.shift(RIGHT * 0.25), run_time=0.8)
        elif visual == "immutable":
            if beat == 1:
                shackle = Arc(radius=0.17, start_angle=0, angle=PI, color=TEAL)
                shackle.move_to(RIGHT * 5.75 + DOWN * 0.54)
                lock = RoundedRectangle(
                    width=0.46,
                    height=0.37,
                    corner_radius=0.04,
                    color=TEAL,
                    fill_color=TEAL,
                    fill_opacity=1,
                ).move_to(RIGHT * 5.75 + DOWN * 0.9)
                write = label("write", 17, AMBER).move_to(RIGHT * 5.9 + UP * 0.6)
                cross = VGroup(
                    Line(LEFT * 0.1 + DOWN * 0.1, RIGHT * 0.1 + UP * 0.1, color=AMBER),
                    Line(LEFT * 0.1 + UP * 0.1, RIGHT * 0.1 + DOWN * 0.1, color=AMBER),
                ).move_to(RIGHT * 5.75 + DOWN * 0.25)
                self.play(Create(shackle), GrowFromCenter(lock), FadeIn(write), run_time=0.6)
                self.play(write.animate.shift(DOWN * 0.55), run_time=0.6)
                self.play(Create(cross), run_time=0.3)
                self.play(write.animate.shift(UP * 0.55), run_time=0.6)
                self.play(FadeOut(VGroup(write, cross, lock, shackle)), run_time=0.5)
            elif beat in (2, 3):
                row_y = 0.22 if beat == 2 else 1.35
                chip = card(
                    "write" if beat == 2 else "app + libs",
                    width=1.35,
                    height=0.5,
                    color=TEAL,
                ).move_to(RIGHT * 5.95 + UP * row_y)
                self.play(FadeIn(chip), run_time=0.4)
                self.play(chip.animate.move_to(RIGHT * 4.3 + UP * row_y), run_time=1.2)
                self.play(Circumscribe(chip, color=TEAL, buff=0.06), run_time=0.6)
                self.play(FadeOut(chip), run_time=0.4)
        elif visual == "provision" and beat in (1, 2, 3):
            start = -4.25 if beat == 1 else 0 if beat == 2 else 4.25
            document = card(
                "YAML" if beat == 1 else "JSON" if beat == 2 else "systemd",
                width=1.25,
                height=0.5,
            ).move_to(RIGHT * start + UP * 1.12)
            self.play(FadeIn(document, shift=UP * 0.2), run_time=0.4)
            if beat in (1, 2):
                self.play(
                    document.animate.shift(RIGHT * 4.25),
                    run_time=1.5,
                    rate_func=linear,
                )
                if beat == 1:
                    self.play(
                        Transform(document, card("JSON", width=1.25, height=0.5).move_to(document)),
                        run_time=0.6,
                    )
                else:
                    self.play(document.animate.shift(DOWN * 0.55).scale(0.5), run_time=0.6)
            else:
                self.play(Circumscribe(document, color=TEAL, buff=0.06), run_time=0.8)
            self.play(FadeOut(document), run_time=0.4)
            if beat == 2:
                outputs = VGroup(
                    *[
                        card(text, width=0.95, height=0.45).move_to(
                            RIGHT * (3.15 + index * 1.1) + UP * 1.12
                        )
                        for index, text in enumerate(["users", "files", "units"])
                    ]
                )
                self.play(
                    LaggedStart(*[GrowFromCenter(item) for item in outputs], lag_ratio=0.3),
                    run_time=0.8,
                )
                self.play(FadeOut(outputs), run_time=0.4)
        elif visual == "config":
            focus = SurroundingRectangle(
                VGroup(*board[1][4:7] if beat == 0 else board[1][:2]),
                color=TEAL,
                buff=0.025,
                corner_radius=0.04,
                stroke_width=2,
            )
            self.play(Create(focus), run_time=0.5)
            if beat == 0:
                self.wait(2)
                self.play(
                    Transform(
                        focus,
                        SurroundingRectangle(
                            VGroup(*board[1][9:]),
                            color=TEAL,
                            buff=0.025,
                            corner_radius=0.04,
                            stroke_width=2,
                        ),
                    ),
                    run_time=0.8,
                )
            else:
                stamp = card("REVIEW / VERSION", "config.bu", width=3.0, height=0.9)
                stamp.move_to(RIGHT * 3.9 + UP * 1.15)
                self.play(FadeIn(stamp, shift=DOWN * 0.35), run_time=0.7)
                self.play(FadeOut(stamp), run_time=0.4)
            self.play(FadeOut(focus), run_time=0.4)
        elif visual == "extensions":
            if beat == 1:
                outline = SurroundingRectangle(
                    VGroup(board[0], board[1]),
                    color=WHITE,
                    buff=0.14,
                    corner_radius=0.16,
                    stroke_width=2,
                )
                scan = RoundedRectangle(
                    width=0.2,
                    height=2.2,
                    corner_radius=0.04,
                    stroke_width=0,
                    fill_color=WHITE,
                    fill_opacity=0.2,
                ).move_to(LEFT * 5.2 + UP * 0.05)
                self.play(Create(outline), FadeIn(scan), run_time=0.6)
                self.play(scan.animate.shift(RIGHT * 10.4), run_time=2, rate_func=linear)
                self.play(FadeOut(scan), FadeOut(outline), run_time=0.5)
            elif beat == 2:
                tools = VGroup(
                    *[
                        card(tool, color=AMBER, width=2.8, height=0.55).move_to(
                            RIGHT * ((index - 1) * 3.35) + DOWN * 1.55
                        )
                        for index, tool in enumerate(["kubelet", "kubeadm", "kubectl"])
                    ]
                )
                self.play(
                    LaggedStart(*[FadeIn(tool, shift=DOWN * 0.6) for tool in tools], lag_ratio=0.3),
                    run_time=1.3,
                )
                self.play(FadeOut(tools), run_time=0.5)
        elif visual in {"problem", "workflow", "provision"}:
            arrows = [part for part in board.get_family() if isinstance(part, Arrow)]
            for arrow in arrows:
                packet = RoundedRectangle(
                    width=0.14,
                    height=0.23,
                    corner_radius=0.025,
                    color=TEAL,
                    fill_color=TEAL,
                    fill_opacity=1,
                ).move_to(arrow.get_start())
                self.add(packet)
                self.play(MoveAlongPath(packet, arrow), run_time=0.6)
                self.remove(packet)

    def animate_chapter(self):
        timeline = json.loads(Path(os.environ["FLATCAR_TIMELINE"]).read_text())
        chapter = timeline[self.chapter_index]
        brand = label("FLATCAR  /  LEARN", 17, TEAL, bold=True)
        brand.move_to(LEFT * 6.45 + UP * 3.55, aligned_edge=LEFT)
        number = label(f"{self.chapter_index + 1:02} / 10", 17, MUTED)
        number.move_to(RIGHT * 6.4 + UP * 3.55, aligned_edge=RIGHT)
        heading = label(chapter["title"], 40, WHITE, 12.8, bold=True)
        heading.move_to(UP * 2.82)
        divider = Line(
            LEFT * 6.45 + UP * 2.35, RIGHT * 6.45 + UP * 2.35, color="#7A87A0", stroke_width=1
        )
        footer = label("OPERATING SYSTEM AS CODE", 14, MUTED).move_to(DOWN * 3.58)
        rail = Line(
            LEFT * 6.45 + DOWN * 3.19, RIGHT * 6.45 + DOWN * 3.19, color="#7A87A0", stroke_width=2
        )
        self.add(brand, number, heading, divider, footer, rail)
        previous = None
        marker = None
        target_time = 0.0
        for beat, segment in enumerate(chapter["segments"]):
            board = (
                previous
                if chapter["visual"] == "updates" and previous is not None
                else VISUALS[chapter["visual"]](beat)
            )
            if board.width > 13.4 or board.get_top()[1] > 2.3 or board.get_bottom()[1] < -2.85:
                raise ValueError(f"Scene content exceeds safe area: {chapter['id']} beat {beat}")
            progress = Line(
                LEFT * 6.45 + DOWN * 3.19,
                LEFT * 6.45 + RIGHT * (12.9 * (beat + 1) / len(chapter["segments"])) + DOWN * 3.19,
                color=TEAL,
                stroke_width=3,
            )
            if marker is not None:
                self.remove(marker)
            self.add(progress)
            marker = progress
            self.enter_board(chapter["visual"], beat, previous, board)
            self.semantic_motion(chapter["visual"], beat, board)
            target_time += segment["duration"]
            frames_left = round(target_time * 30) - round(self.renderer.time * 30)
            if frames_left < 0:
                raise ValueError(f"Animation exceeds narration time in {chapter['id']}")
            if frames_left:
                # Cairo floors frozen waits to frames; an epsilon avoids losing boundary frames.
                self.wait((frames_left + 0.001) / 30)
            previous = board
        self.play(FadeOut(previous), run_time=0.5)


class Chapter01(FlatcarChapter):
    chapter_index = 0


class Chapter02(FlatcarChapter):
    chapter_index = 1


class Chapter03(FlatcarChapter):
    chapter_index = 2


class Chapter04(FlatcarChapter):
    chapter_index = 3


class Chapter05(FlatcarChapter):
    chapter_index = 4


class Chapter06(FlatcarChapter):
    chapter_index = 5


class Chapter07(FlatcarChapter):
    chapter_index = 6


class Chapter08(FlatcarChapter):
    chapter_index = 7


class Chapter09(FlatcarChapter):
    chapter_index = 8


class Chapter10(FlatcarChapter):
    chapter_index = 9
