"""Object-led direction: one machine, its configuration, and a replaceable foundation."""

import json
import os
from contextlib import ExitStack
from pathlib import Path

from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    AddTextLetterByLetter,
    Arc,
    Arrow,
    Circumscribe,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Group,
    GrowFromCenter,
    GrowFromEdge,
    LaggedStart,
    Line,
    ReplacementTransform,
    RoundedRectangle,
    Scene,
    Succession,
    SurroundingRectangle,
    Transform,
    TransformFromCopy,
    VGroup,
    config,
    register_font,
)

from video.boot_log import boot_rows
from video.common import BUILD, FONT_FILES, FPS
from video.scenes import (
    AMBER,
    MUTED,
    NAVY,
    PANEL,
    TEAL,
    WHITE,
    UpdateDiagram,
    config_diagram,
    demo,
    label,
    stack_row,
)

config.background_color = NAVY


def words(text, y=2.65, size=42, color=WHITE):
    return label(text, size, color, width=12.8, bold=True).move_to(UP * y)


def caption(text, color=MUTED):
    return label(text, 25, color, width=12.7).move_to(DOWN * 2.45)


def slab(title="OS IMAGE", version="v1", color=TEAL, width=4.8):
    box = RoundedRectangle(
        width=width,
        height=0.85,
        corner_radius=0.12,
        fill_color=color,
        fill_opacity=1,
        stroke_width=0,
    )
    text = label(title, 24, NAVY, width - 1.4, bold=True).shift(LEFT * 0.4)
    tag = label(version, 20, NAVY, bold=True).move_to(RIGHT * (width / 2 - 0.55))
    return VGroup(box, text, tag)


def container(name="APP", width=1.35):
    box = RoundedRectangle(
        width=width,
        height=1.1,
        corner_radius=0.12,
        stroke_color=TEAL,
        stroke_width=2,
        fill_color=PANEL,
        fill_opacity=1,
    )
    title = label(name, 19, WHITE, width - 0.2, bold=True).shift(UP * 0.17)
    libs = VGroup(
        *[
            Line(LEFT * 0.36, RIGHT * 0.36, stroke_width=3, color=MUTED).shift(
                DOWN * (0.12 + index * 0.13)
            )
            for index in range(2)
        ]
    )
    return VGroup(box, title, libs)


def machine():
    base = slab("BASE OS", "v1").move_to(DOWN * 1.1)
    state = RoundedRectangle(
        width=4.8,
        height=0.65,
        corner_radius=0.1,
        stroke_color=WHITE,
        fill_color=PANEL,
        fill_opacity=1,
        stroke_width=1.5,
    ).move_to(DOWN * 0.24)
    state = VGroup(state, label("configuration + data", 20, MUTED).move_to(state))
    apps = VGroup(
        *[
            container(name).move_to(RIGHT * ((index - 1) * 1.65) + UP * 0.92)
            for index, name in enumerate(["WEB", "API", "WORKER"])
        ]
    )
    return VGroup(base, state, apps)


def document(kind="YAML", color=TEAL):
    page = RoundedRectangle(
        width=2.4,
        height=2.7,
        corner_radius=0.12,
        fill_color=PANEL,
        fill_opacity=1,
        stroke_color=color,
        stroke_width=2,
    )
    tag = label(kind, 25, color, width=2, bold=True).move_to(UP * 0.85)
    lines = VGroup(
        *[
            Line(
                LEFT * 0.75, RIGHT * (0.65 if index % 2 == 0 else 0.25), color=MUTED, stroke_width=3
            ).shift(UP * (0.25 - index * 0.32))
            for index in range(4)
        ]
    )
    return VGroup(page, tag, lines)


def arrow_between(start, end, color=TEAL):
    return Arrow(
        start,
        end,
        color=color,
        buff=0.14,
        stroke_width=3,
        max_tip_length_to_length_ratio=0.12,
    )


def badge(text, color=TEAL, width=2.5):
    box = RoundedRectangle(
        width=width,
        height=0.58,
        corner_radius=0.1,
        stroke_color=color,
        stroke_width=1.5,
        fill_color=PANEL,
        fill_opacity=1,
    )
    return VGroup(box, label(text, 20, color, width - 0.25).move_to(box))


def lock_icon():
    shackle = Arc(radius=0.32, start_angle=0, angle=PI, color=TEAL, stroke_width=5)
    shackle.shift(UP * 0.2)
    body = RoundedRectangle(
        width=0.95,
        height=0.7,
        corner_radius=0.1,
        fill_color=TEAL,
        fill_opacity=1,
        stroke_width=0,
    ).shift(DOWN * 0.15)
    key = VGroup(
        Dot(radius=0.075, color=NAVY),
        Line(UP * 0.02, DOWN * 0.18, stroke_width=4, color=NAVY),
    ).shift(DOWN * 0.1)
    return VGroup(shackle, body, key)


def repo_icon():
    points = [LEFT * 0.3 + DOWN * 0.45, LEFT * 0.3 + UP * 0.45, RIGHT * 0.35 + UP * 0.3]
    paths = VGroup(
        Line(points[0], points[1], color=TEAL, stroke_width=4),
        Line(points[0], points[2], color=TEAL, stroke_width=4),
    )
    nodes = VGroup(
        *[
            Dot(point, radius=0.105, fill_color=NAVY, stroke_color=TEAL, stroke_width=3)
            for point in points
        ]
    )
    return VGroup(paths, nodes)


HANDOFFS = (
    "image",
    "host",
    "host",
    "host",
    "document",
    "terminal",
    "slots",
    "host",
    "host",
    "host",
    "end",
)


def handoff(kind):
    if kind == "image":
        return slab()
    if kind == "host":
        return machine()
    if kind == "document":
        return document()
    if kind == "code":
        board = config_diagram(0, focus="hostname")
        board.remove(board[-1])
        return board
    if kind == "terminal":
        board = demo(0)
        return VGroup(board[0], board[1], board[2])
    if kind == "slots":
        return UpdateDiagram().slots
    if kind == "end":
        return VGroup(label("flatcar.org", 65, TEAL, bold=True))
    raise ValueError(f"Unknown visual handoff: {kind}")


class DirectedChapter(Scene):
    chapter_index = 0

    def construct(self):
        with ExitStack() as fonts:
            for path in FONT_FILES:
                fonts.enter_context(register_font(str(path)))
            timeline = json.loads(Path(os.environ["FLATCAR_TIMELINE"]).read_text())
            chapter = timeline[self.chapter_index]
            self.chapter = chapter
            self.beat_start = 0.0
            self.beat_index = 0
            self.bridge = handoff(HANDOFFS[self.chapter_index])
            if self.chapter_index:
                self.add(self.bridge)
            for index, segment in enumerate(chapter["segments"]):
                self.beat_index = index
                getattr(self, f"direct_{chapter['visual']}")(index)
                self.beat_start += segment["duration"]
                self.hold_until(self.beat_start)
                self.check_composition()
            if self.chapter_index == 9:
                self.play(FadeOut(Group(*self.mobjects)), run_time=0.5)
            else:
                self.play(
                    FadeOut(Group(*self.mobjects), shift=UP * 0.12),
                    FadeIn(handoff(HANDOFFS[self.chapter_index + 1]), shift=UP * 0.12),
                    run_time=0.5,
                )

    def hold_until(self, seconds):
        frames = round(seconds * FPS) - round(self.renderer.time * FPS)
        if frames < 0:
            raise ValueError(
                f"Direction overran {self.chapter['id']} beat {self.beat_index}: "
                f"{self.renderer.time:.3f} > {seconds:.3f}"
            )
        if frames:
            self.wait((frames + 0.001) / FPS)

    def cue(self, seconds, *animations, duration=0.7):
        self.hold_until(self.beat_start + seconds)
        self.play(*animations, run_time=duration)

    def check_composition(self):
        for item in self.mobjects:
            if not item.has_points() and not item.submobjects:
                continue
            if (
                item.get_left()[0] < -6.85
                or item.get_right()[0] > 6.85
                or item.get_top()[1] > 3.55
                or item.get_bottom()[1] < -2.95
            ):
                raise ValueError(
                    f"Content outside title/caption safe area: {self.chapter['id']} "
                    f"beat {self.beat_index}, {item}"
                )

    def headline(self, text, color=WHITE, size=42):
        new = words(text, color=color, size=size)
        if hasattr(self, "title"):
            old, self.title = self.title, new
            return Succession(FadeOut(old, shift=UP * 0.08), FadeIn(new, shift=UP * 0.08))
        self.title = new
        return FadeIn(self.title, shift=UP * 0.25)

    def subline(self, text, color=MUTED):
        new = caption(text, color)
        if hasattr(self, "sub"):
            old, self.sub = self.sub, new
            return Succession(FadeOut(old, shift=UP * 0.08), FadeIn(new, shift=UP * 0.08))
        self.sub = new
        return FadeIn(self.sub, shift=UP * 0.12)

    def direct_problem(self, beat):
        if beat == 0:
            self.sources = VGroup(
                *[
                    document(name).move_to(RIGHT * x + UP * 0.1)
                    for name, x in [
                        ("Infrastructure", -4.5),
                        ("Application", 0),
                        ("Dockerfile", 4.5),
                    ]
                ]
            )
            self.cue(
                0,
                self.headline("Most of our stack is already code."),
                self.subline("Versioned. Reviewed. Recreated."),
                GrowFromEdge(self.sources[0], DOWN),
                duration=0.9,
            )
            self.cue(1.9, GrowFromEdge(self.sources[1], DOWN), duration=0.8)
            self.cue(3.8, GrowFromEdge(self.sources[2], DOWN), duration=0.8)
            self.cue(
                7,
                self.sources.animate.set_opacity(0.35),
                self.headline("So why isn't your OS as code?", color=TEAL),
                self.subline("The layer underneath is still a machine we maintain by hand."),
                duration=1,
            )
        elif beat == 1:
            self.servers = VGroup(
                machine().scale(0.98).move_to(LEFT * 3.25),
                machine().scale(0.98).move_to(RIGHT * 3.25),
            )
            self.cue(
                0,
                FadeOut(self.sources),
                self.headline("They started identical."),
                self.subline("Two nodes. The same starting point."),
                GrowFromEdge(self.servers[0], DOWN),
                duration=1,
            )
            self.cue(2, GrowFromEdge(self.servers[1], DOWN), duration=1)
            self.cue(
                4,
                self.servers[0][0][0].animate.set_fill(AMBER),
                self.subline("An upgrade here."),
                duration=0.8,
            )
            patch = SurroundingRectangle(
                self.servers[1][1],
                color=AMBER,
                corner_radius=0.1,
                buff=0.04,
                stroke_width=2,
            )
            self.cue(
                6,
                Create(patch),
                self.subline("A quick fix there."),
            )
            self.cue(
                8,
                self.headline("Now, why are they different?", size=40),
                self.servers[0].animate.shift(LEFT * 0.18),
                self.servers[1].animate.shift(RIGHT * 0.18),
                patch.animate.shift(RIGHT * 0.18),
                self.subline("The machine remembers every manual change."),
                duration=1,
            )
            self.patch = patch
        elif beat == 2:
            self.container_workflow()
        else:
            self.host = machine().scale(1.35).move_to(RIGHT * 2.6 + UP * 0.1)
            self.host[0][1].become(label("FLATCAR", 27, NAVY, bold=True).move_to(self.host[0][1]))
            self.os_config = document("OS config").move_to(LEFT * 4.3 + UP * 0.1)
            self.cue(
                0,
                FadeOut(self.recipe),
                FadeOut(self.app_image),
                FadeOut(self.build_path),
                FadeOut(self.run_path),
                FadeOut(self.container_data),
                FadeOut(self.container_storage_path),
                ReplacementTransform(self.app, self.host),
                self.headline("Flatcar brings that thinking to the OS.", color=TEAL, size=40),
                self.subline("A versioned foundation. A declared machine."),
                duration=1.1,
            )
            self.cue(3, GrowFromEdge(self.os_config, DOWN), duration=0.9)
            config_path = arrow_between(self.os_config.get_right(), self.host[1].get_left())
            self.cue(
                5,
                Create(config_path),
                self.subline("The desired setup lives in your repository."),
                duration=0.9,
            )
            self.cue(
                8,
                Circumscribe(self.host[0], color=TEAL, buff=0.12),
                self.headline("Operating System as Code.", color=TEAL, size=48),
                duration=1.1,
            )

    def container_workflow(self):
        self.app = container("RUNNING APP", width=3).move_to(RIGHT * 4.4 + UP * 0.25)
        self.recipe = document("Dockerfile").move_to(LEFT * 4.4 + UP * 0.25)
        self.app_image = slab("APP IMAGE", "v2", width=3.1).move_to(UP * 0.25)
        self.build_path = arrow_between(self.recipe.get_right(), self.app_image.get_left())
        self.run_path = arrow_between(self.app_image.get_right(), self.app.get_left())
        self.cue(
            0,
            ReplacementTransform(self.servers, self.app),
            FadeOut(self.patch),
            self.headline("You wouldn't hand-edit a container."),
            self.subline("For a lasting change, start from its source."),
            duration=1,
        )
        self.cue(2.4, GrowFromEdge(self.recipe, DOWN), duration=0.8)
        self.cue(4, Create(self.build_path), duration=0.6)
        self.cue(4.8, TransformFromCopy(self.recipe, self.app_image), duration=0.9)
        self.cue(6.2, Create(self.run_path), self.subline("Edit. Rebuild. Recreate."), duration=0.7)
        new_app = container("NEW CONTAINER", width=3).move_to(self.app)
        self.cue(7.5, ReplacementTransform(self.app, new_app), duration=1)
        self.app = new_app
        self.container_data = badge("PERSISTENT DATA", WHITE, width=4.2).move_to(
            RIGHT * 4.4 + DOWN * 1.45
        )
        self.container_data[1].become(
            label("PERSISTENT DATA", 26, WHITE, width=3.9).move_to(self.container_data)
        )
        self.container_storage_path = Line(
            self.app.get_bottom(), self.container_data.get_top(), color=WHITE, stroke_width=2
        )
        self.cue(
            9.5,
            FadeIn(self.container_data),
            Create(self.container_storage_path),
            self.subline("Replace the container. Preserve its data."),
            duration=0.9,
        )
        self.cue(
            12.5,
            self.headline("So why hand-maintain the OS?", color=TEAL, size=46),
            self.subline("Bring that same discipline to the layer underneath."),
            duration=1,
        )

    def direct_identity(self, beat):
        if beat == 0:
            self.host = machine().scale(1.35)
            self.host[0][1].become(label("FLATCAR", 24, NAVY, bold=True).move_to(self.host[0][1]))
            self.cue(
                0,
                ReplacementTransform(self.bridge, self.host),
                self.headline("A small OS. A clear job."),
                duration=0.8,
            )
            self.cue(
                3.2, self.subline("Linux for your servers and virtual machines."), duration=0.8
            )
            self.cue(
                7,
                Circumscribe(self.host[0], color=TEAL, buff=0.12),
                self.subline("Flatcar on the machine. Containers on Flatcar."),
                duration=1,
            )
        elif beat == 1:
            self.package = container("YOUR APP", width=3).scale(1.3).move_to(LEFT * 3.6 + UP * 0.25)
            self.cue(
                0,
                self.headline("An app brings its own dependencies."),
                self.host.animate.scale(0.82).move_to(RIGHT * 3.1),
                FadeIn(self.package, shift=UP * 0.2),
                self.subline("The container packages the application."),
                duration=1.1,
            )
            self.cue(
                4.5,
                Circumscribe(self.package[2], color=AMBER, buff=0.12),
                self.subline("Its libraries travel with it."),
                duration=0.9,
            )
            self.cue(
                8.5,
                FadeOut(self.package),
                Circumscribe(self.host[2][1], color=TEAL, buff=0.08),
                self.host[2].animate.set_opacity(1),
                self.headline("Flatcar is the host underneath."),
                self.subline("A small, shared foundation for your applications."),
                duration=1.1,
            )
            self.runtime_options = VGroup(
                label("Container runtime", 24, MUTED).move_to(RIGHT * 3.6 + UP * 1.1),
                label("Docker / containerd", 32, TEAL, width=5.4).move_to(RIGHT * 3.6 + UP * 0.5),
            )
            self.stack_options = VGroup(
                label("Optional orchestration", 24, MUTED).move_to(RIGHT * 3.6 + DOWN * 0.4),
                label("Kubernetes / k3s / ...", 30, WHITE, width=5.4).move_to(
                    RIGHT * 3.6 + DOWN * 1
                ),
            )
            self.cue(
                11,
                self.host.animate.move_to(LEFT * 2.8),
                self.headline("Your runtime. Your stack."),
                self.subline("Choose the tools your applications need."),
                duration=1,
            )
            self.cue(12.2, FadeIn(self.runtime_options), duration=0.6)
            self.cue(14.5, FadeIn(self.stack_options), duration=0.9)
        else:
            self.cue(
                0,
                FadeOut(self.runtime_options),
                FadeOut(self.stack_options),
                duration=0.35,
            )
            self.cue(
                0.4,
                self.host.animate.scale(0.75 / 0.82).move_to(UP * 0.35),
                self.headline("The same idea, anywhere."),
                self.subline("Kubernetes is a use case, not a requirement."),
                duration=1,
            )
            self.places = VGroup(
                *[
                    badge(text, width=3.15).move_to(RIGHT * ((i - 1) * 4.1) + DOWN * 1.65)
                    for i, text in enumerate(["CLOUD", "VIRTUAL MACHINE", "BARE METAL"])
                ]
            )
            self.cue(
                2.2,
                LaggedStart(*[GrowFromCenter(item) for item in self.places], lag_ratio=0.4),
                duration=1.8,
            )
            paths = VGroup(
                *[
                    arrow_between(self.host.get_bottom(), item.get_top() + UP * 0.2, MUTED)
                    for item in self.places
                ]
            )
            self.cue(5.5, *[Create(path) for path in paths], duration=1.1)

    def direct_immutable(self, beat):
        if beat == 0:
            self.host = machine().scale(1.25)
            self.cue(
                0,
                ReplacementTransform(self.bridge, self.host),
                self.headline("Immutable does not mean frozen."),
                self.subline("The foundation is replaceable, not edited in place."),
                duration=1,
            )
            self.cue(3.5, self.host[2].animate.shift(UP * 0.25), duration=0.9)
            self.lock = lock_icon().move_to(RIGHT * 4.65 + DOWN * 1.25)
            self.cue(
                6,
                Circumscribe(self.host[0], color=TEAL, buff=0.12),
                Create(self.lock[0]),
                GrowFromCenter(self.lock[1]),
                FadeIn(self.lock[2]),
                duration=1,
            )
            self.add(self.lock)
        elif beat == 1:
            self.cue(
                0,
                self.headline("/usr is read-only."),
                self.host[1].animate.set_opacity(0.25),
                self.host[2].animate.set_opacity(0.25),
                self.subline("System binaries + libraries on a read-only filesystem."),
                duration=0.9,
            )
            self.write = badge("write to /usr", AMBER).move_to(RIGHT * 4.65 + UP * 0.3)
            self.cue(3, FadeIn(self.write, shift=DOWN * 0.6), duration=0.7)
            self.cue(4.7, self.write.animate.move_to(RIGHT * 4.65 + DOWN * 0.35), duration=0.8)
            self.blocked = label("BLOCKED", 19, AMBER, bold=True).move_to(
                RIGHT * 4.65 + DOWN * 1.95
            )
            self.cue(5.8, FadeIn(self.blocked), self.write.animate.shift(UP * 0.35), duration=0.7)
            self.cue(8.7, FadeOut(self.write), FadeOut(self.blocked), duration=0.6)
        elif beat == 2:
            self.fleet = VGroup(
                *[
                    VGroup(
                        RoundedRectangle(
                            width=3.65,
                            height=2.2,
                            corner_radius=0.16,
                            stroke_color=MUTED,
                            stroke_width=1.5,
                            fill_color=PANEL,
                            fill_opacity=1,
                        ),
                        label(f"VM {index + 1:02}", 25, WHITE).move_to(UP * 0.65),
                        slab("OS IMAGE", "v1", width=3.25).move_to(DOWN * 0.45),
                    ).move_to(RIGHT * x)
                    for index, x in enumerate((-4.25, 0, 4.25))
                ]
            )
            self.fleet_status = VGroup(
                *[
                    lock_icon().scale(0.42).move_to(RIGHT * x + DOWN * 1.65)
                    for x in (-4.25, 0, 4.25)
                ]
            )
            self.expected_hash = badge(
                "same image + same expected hash",
                width=6.2,
            ).move_to(UP * 1.75)
            self.cue(
                0,
                self.headline("One image. Three matching foundations."),
                ReplacementTransform(self.host, self.fleet[0]),
                FadeOut(self.lock),
                self.subline("The protected base is bit-for-bit identical."),
                duration=1,
            )
            self.cue(
                2,
                TransformFromCopy(self.fleet[0], self.fleet[1]),
                duration=1,
            )
            self.cue(
                3.5,
                TransformFromCopy(self.fleet[0], self.fleet[2]),
                duration=1,
            )
            self.cue(5.5, FadeIn(self.expected_hash), duration=0.8)
            self.cue(
                8,
                self.headline("dm-verity is a Linux kernel feature."),
                self.subline("Protected blocks are verified against the image hash on read."),
                duration=0.8,
            )
            self.cue(
                10.2,
                LaggedStart(
                    *[Circumscribe(node[2], color=TEAL, buff=0.08) for node in self.fleet],
                    lag_ratio=0.5,
                ),
                LaggedStart(
                    *[FadeIn(status, shift=UP * 0.1) for status in self.fleet_status], lag_ratio=0.5
                ),
                duration=2,
            )
        elif beat == 3:
            blocks = VGroup(
                *[
                    RoundedRectangle(
                        width=0.65,
                        height=0.48,
                        corner_radius=0.04,
                        fill_color=NAVY,
                        fill_opacity=1,
                        stroke_width=0,
                    ).move_to(RIGHT * x + DOWN * 0.45)
                    for x in (-0.85, 0, 0.85)
                ]
            )
            self.cue(
                0,
                self.headline("The kernel checks what it reads."),
                FadeOut(self.expected_hash),
                FadeOut(self.fleet[1][2][1]),
                FadeOut(self.fleet[1][2][2]),
                self.fleet[0].animate.set_opacity(0.3),
                self.fleet[2].animate.set_opacity(0.3),
                self.fleet_status[0].animate.set_opacity(0.3),
                self.fleet_status[2].animate.set_opacity(0.3),
                FadeIn(blocks),
                self.subline("Illustration: one protected block is corrupted."),
                duration=0.8,
            )
            corrupt = blocks[1]
            self.cue(
                2,
                corrupt.animate.set_fill(AMBER),
                self.title.animate.set_opacity(0),
                self.sub.animate.set_opacity(0),
                duration=0.6,
            )
            read = Dot(corrupt.get_bottom(), radius=0.07, color=WHITE)
            self.cue(3.5, FadeIn(read), duration=0.4)
            self.cue(4.2, read.animate.move_to(self.fleet_status[1].get_top()), duration=0.8)
            mismatch = badge("HASH MISMATCH", AMBER, width=3.2).move_to(self.fleet_status[1])
            self.cue(
                5.3,
                FadeOut(read),
                FadeOut(self.fleet_status[1]),
                FadeIn(mismatch),
                duration=0.6,
            )
            panic = badge("KERNEL PANIC", AMBER, width=3.2).move_to(mismatch)
            self.cue(
                8,
                FadeOut(mismatch),
                FadeIn(panic),
                self.fleet[1][0].animate.set_stroke(AMBER),
                self.subline("Flatcar enables panic-on-corruption."),
                duration=1,
            )
            self.cue(
                12,
                self.fleet[0].animate.set_opacity(1),
                self.fleet[2].animate.set_opacity(1),
                self.fleet_status[0].animate.set_opacity(1),
                self.fleet_status[2].animate.set_opacity(1),
                self.headline("Every VM verifies the expected base.", color=TEAL, size=40),
                self.subline("Same trusted image and hash. Protected blocks checked on read."),
                duration=1,
            )
        elif beat == 4:
            outgoing = Group(
                *[item for item in self.mobjects if item not in (self.title, self.sub)]
            )
            self.host = machine().scale(1.25)
            self.host[2].shift(UP * 0.25)
            self.lock = lock_icon().move_to(RIGHT * 4.65 + DOWN * 1.25)
            self.cue(
                0,
                FadeOut(outgoing),
                FadeIn(self.host),
                FadeIn(self.lock),
                self.headline("Your state can still change."),
                self.subline("/etc: configuration     /var: data"),
                duration=1,
            )
            changes = VGroup(
                *[
                    badge(text, WHITE, 2).move_to(LEFT * 4.9 + UP * (0.55 - i * 0.9))
                    for i, text in enumerate(["settings", "new data"])
                ]
            )
            self.cue(2.5, FadeIn(changes[0], shift=RIGHT * 0.4), duration=0.6)
            self.cue(4, changes[0].animate.move_to(self.host[1]).scale(0.6), duration=0.9)
            self.cue(5.4, FadeOut(changes[0]), FadeIn(changes[1]), duration=0.6)
            self.cue(7, changes[1].animate.move_to(self.host[1]).scale(0.6), duration=0.9)
            self.cue(9.1, FadeOut(changes[1]), duration=0.5)
        else:
            self.cue(
                0,
                self.headline("Put dependencies in the container."),
                self.subline("No traditional host package manager."),
                duration=0.8,
            )
            bundle = container("APP + LIBS", width=2.1).move_to(LEFT * 4.8 + UP * 0.9)
            self.cue(2.2, FadeIn(bundle, shift=RIGHT * 0.6), duration=0.7)
            self.cue(
                4.3,
                Transform(bundle, self.host[2][0].copy()),
                duration=1.3,
            )
            self.cue(6, FadeOut(bundle), duration=0.4)
            self.cue(
                8.2,
                Circumscribe(self.host[0], color=TEAL, buff=0.12),
                self.subline("Let the base stay small."),
                duration=1,
            )

    def direct_provision(self, beat):
        if beat == 0:
            self.node = machine().scale(0.95).move_to(RIGHT * 3.3)
            self.node[1][1].become(label("initial settings", 16, MUTED).move_to(self.node[1][1]))
            self.node[2].become(
                VGroup(container("hello-world", width=3).scale(0.95).move_to(self.node[2]))
            )
            self.node[2].set_opacity(0.15)
            self.config_file = document("config.bu").scale(0.95).move_to(LEFT * 4.1)
            self.cue(
                0,
                self.headline("The recipe becomes a machine."),
                ReplacementTransform(self.bridge, self.config_file),
                FadeIn(self.node),
                self.subline("The YAML describes the setup. The OS image is already built."),
                duration=1,
            )
            self.cue(
                2.7,
                self.headline("A Dockerfile-like recipe for the OS.", size=39),
                self.subline("Think Dockerfile, at the OS layer."),
                duration=0.8,
            )
            self.file_tag = badge("readable YAML", width=2.8).move_to(LEFT * 4.1 + DOWN * 1.7)
            self.cue(5, FadeIn(self.file_tag), duration=0.7)
            self.cue(8, Circumscribe(self.config_file, color=TEAL, buff=0.1), duration=1)
            self.cue(
                10,
                self.headline("How does the YAML become a node?"),
                Circumscribe(self.node[0], color=TEAL, buff=0.1),
                self.subline("Prepare the configuration. Apply it on first boot."),
                duration=1,
            )
        elif beat == 1:
            self.repo = VGroup(
                repo_icon().scale(0.62),
                label("Git", 21, MUTED).move_to(RIGHT * 0.72),
            ).move_to(LEFT * 4.1 + UP * 1.88)
            self.iac = label("your infrastructure as code", 27, MUTED, width=5.1).move_to(
                RIGHT * 2.5 + UP * 1.1
            )
            self.variables = label("template + values", 32, TEAL, width=4.8).move_to(RIGHT * 2.5)
            self.template_path = arrow_between(
                self.config_file.get_right(),
                self.variables.get_left() + LEFT * 0.15,
            )
            self.cue(
                0,
                self.headline("Declare it once. Template it."),
                self.subline("Your infrastructure as code can render the template."),
                FadeOut(self.node),
                FadeOut(self.file_tag),
                duration=0.8,
            )
            self.cue(2.3, Create(self.repo[0]), FadeIn(self.repo[1]), duration=0.9)
            self.cue(4.2, FadeIn(self.iac), duration=0.7)
            self.cue(5.1, Create(self.template_path), duration=0.6)
            self.cue(6, FadeIn(self.variables), duration=0.7)
            self.cue(
                8.3,
                Circumscribe(self.config_file, color=TEAL, buff=0.12),
                self.headline("Desired setup lives in the repo."),
                self.subline("A reviewed configuration you can use again."),
                duration=1,
            )
            self.cue(
                12.5,
                Circumscribe(self.config_file, color=TEAL, buff=0.1),
                self.subline("One reviewed recipe. Ready for the next node."),
                duration=0.8,
            )
        elif beat == 2:
            self.cue(
                0,
                self.headline("Two jobs. One configuration."),
                self.subline("Butane prepares it. Ignition applies it."),
                FadeOut(self.iac),
                FadeOut(self.variables),
                FadeOut(self.template_path),
                FadeOut(self.repo),
                FadeIn(self.node),
                duration=0.8,
            )
            self.file_tag = badge("BUTANE", width=2.8).move_to(LEFT * 4.1 + DOWN * 1.7)
            self.cue(0.9, FadeIn(self.file_tag), duration=0.6)
            self.boot_path = arrow_between(
                self.config_file.get_right(),
                self.node.get_left(),
            )
            self.boot_config = badge("boot config / JSON", AMBER, width=2.9).move_to(LEFT * 0.9)
            self.cue(2.2, Create(self.boot_path), FadeIn(self.boot_config), duration=0.8)
            self.ignition = badge("IGNITION", AMBER, width=3.2).move_to(RIGHT * 3.3 + UP * 1.9)
            self.cue(5.5, FadeIn(self.ignition), duration=0.7)
            self.cue(
                8,
                self.boot_config.animate.scale(0.35).move_to(
                    self.node.get_left() + LEFT * 0.7 + DOWN * 0.2
                ),
                duration=1,
            )
            self.cue(
                9.3,
                FadeOut(self.boot_config),
                Circumscribe(self.node[1], color=AMBER, buff=0.08),
                duration=0.7,
            )
            self.cue(
                11,
                Circumscribe(self.node[1], color=TEAL, buff=0.08),
                self.subline("Ignition reads the config and creates the requested setup."),
                duration=0.7,
            )
            self.cue(
                18.5,
                self.node[2].animate.set_opacity(1),
                LaggedStart(
                    *[Circumscribe(app, color=TEAL, buff=0.08) for app in self.node[2]],
                    lag_ratio=0.5,
                ),
                self.subline("Then systemd starts hello-world."),
                duration=1.6,
            )
            self.cue(20.3, self.headline("First boot turns the config into a node."), duration=0.8)
        else:
            self.cue(
                0,
                self.headline("Change the recipe. Choose the rollout."),
                self.subline("The same idea as changing a Dockerfile."),
                FadeOut(self.boot_path),
                FadeOut(self.ignition),
                FadeOut(self.file_tag),
                duration=0.8,
            )
            self.cue(
                2.2,
                Transform(
                    self.config_file,
                    document("config.bu v2").scale(0.85).move_to(self.config_file),
                ),
                duration=0.7,
            )
            centered_node = self.node.copy().move_to(UP * 0.45)
            replacement = machine().scale(0.95).move_to(UP * 0.45)
            replacement[1][1].become(
                label("settings from config v2", 17, MUTED, width=3.7).move_to(replacement[1][1])
            )
            persistent_data = badge("PERSISTENT DATA", WHITE, width=3.8).move_to(DOWN * 1.75)
            storage_path = Line(
                centered_node.get_bottom(),
                persistent_data.get_top(),
                color=WHITE,
                stroke_width=2,
            )
            self.cue(
                4.2,
                FadeOut(self.config_file),
                Transform(self.node, centered_node),
                self.subline("You choose when and how."),
                duration=0.8,
            )
            self.cue(
                7,
                GrowFromCenter(persistent_data),
                Create(storage_path),
                self.subline("Persistent data lives on separate partitions or volumes."),
                duration=1,
            )
            self.cue(
                9.2,
                FadeOut(storage_path),
                self.headline("Recreate the node."),
                duration=0.5,
            )
            self.cue(
                10.5,
                Succession(
                    FadeOut(self.node, shift=UP * 0.25),
                    FadeIn(replacement, shift=UP * 0.25),
                ),
                duration=1.2,
            )
            self.node = replacement
            self.cue(12, Create(storage_path), duration=0.7)
            self.cue(
                13.3,
                self.headline("Replace the OS. Preserve the data."),
                self.subline("Preserve or reattach the storage across reprovisioning."),
                duration=0.8,
            )
            self.cue(
                17,
                self.headline("The OS is replaceable. The workload matters.", size=39),
                self.subline("Your applications and their data are the point."),
                duration=0.8,
            )

    def direct_config(self, beat):
        def highlight(lines):
            return SurroundingRectangle(
                VGroup(*lines),
                buff=0.02,
                color=TEAL,
                corner_radius=0.04,
                stroke_width=2,
            )

        if beat == 0:
            self.code = config_diagram(0, focus="service")
            self.code.remove(self.code[-1])
            self.cue(
                0,
                Succession(FadeOut(self.bridge), FadeIn(self.code)),
                self.headline("This is a Butane configuration."),
                self.subline("Readable YAML. A declared setup for a prebuilt OS."),
                duration=1.1,
            )
            self.focus = highlight(self.code[1][:2])
            self.cue(4.5, Create(self.focus), duration=0.7)
            self.cue(
                7.5,
                FadeOut(self.focus),
                self.headline("Describe the setup your node needs."),
                self.subline("Users, files, networking, storage, services."),
                duration=0.8,
            )
        elif beat == 1:
            self.focus = highlight(self.code[1][2:5])
            self.cue(
                0,
                self.headline("Start with hello-world."),
                self.subline("Declare a systemd service."),
                duration=0.8,
            )
            self.cue(3.2, Create(self.focus), duration=0.7)
            self.cue(
                8,
                Transform(self.focus, highlight(self.code[1][5:6])),
                self.subline("enabled: true puts the service into the boot sequence."),
                duration=0.8,
            )
        else:
            self.cue(
                0,
                self.headline("Tell systemd what to run."),
                self.subline("A normal systemd unit inside the YAML."),
                Transform(self.focus, highlight(self.code[1][6:7])),
                duration=0.8,
            )
            self.cue(
                3.5,
                Transform(self.focus, highlight(self.code[1][8:])),
                duration=0.7,
            )
            self.cue(
                5.7,
                Transform(self.focus, highlight(self.code[1][9:])),
                self.headline("Run the hello-world container at boot."),
                duration=0.8,
            )
            self.cue(
                9,
                self.subline("Excerpt: full unit includes dependencies and boot target.", AMBER),
                duration=0.7,
            )

    def direct_demo(self, beat):
        if beat == 0:
            board = demo(0)
            board[0].stretch_to_fit_height(5.5)
            board[1].shift(UP * 0.65)
            title = label("LOCAL VM BOOT LOG / CONDENSED REPLAY", 20, MUTED).move_to(UP * 2.45)
            self.terminal = VGroup(board[0], board[1], title)
            self.cue(
                0,
                ReplacementTransform(self.bridge, self.terminal),
                duration=0.8,
            )
            rows = boot_rows((BUILD / "capture" / "boot.log").read_text(), width=62)
            spacing = (self.chapter["segments"][beat]["duration"] - 3.5) / len(rows)
            visible = []
            for index, text in enumerate(rows):
                row = label(text, 25, WHITE, width=11.7, mono=True)
                animations = []
                if len(visible) == 8:
                    animations.append(FadeOut(visible.pop(0)))
                    animations.extend(line.animate.shift(UP * 0.5) for line in visible)
                row.move_to(LEFT * 5.85 + UP * (1.8 - len(visible) * 0.5), aligned_edge=LEFT)
                animations.append(FadeIn(row, shift=UP * 0.06))
                self.cue(1.6 + index * spacing, *animations, duration=0.25)
                visible.append(row)
            self.body = VGroup(*visible)
            return
        result_beat = beat - 1
        board = demo(result_beat)
        if result_beat == 0:
            previous_terminal = self.terminal
            self.terminal = VGroup(board[0], board[1], board[2])
            self.cue(
                0,
                FadeOut(self.body),
                FadeOut(previous_terminal),
                FadeIn(self.terminal),
                self.headline("Let's inspect what started."),
                self.subline("Captured commands from the same local VM."),
                duration=0.7,
            )
        else:
            self.cue(
                0,
                FadeOut(self.body),
                self.headline(
                    [
                        "",
                        "The hostname was already there.",
                        "The container ran during boot.",
                        "The base refuses a write.",
                    ][result_beat]
                ),
                self.subline(
                    [
                        "",
                        "Ignition prepared this during first boot.",
                        "Genuine captured service output.",
                        "The protected base stays read-only.",
                    ][result_beat]
                ),
                duration=0.5,
            )
        self.body = board[3]
        for index, (command, output) in enumerate(self.body):
            self.cue(
                1.1 + index * 2.6,
                AddTextLetterByLetter(command),
                duration=1.2,
            )
            self.cue(
                2.5 + index * 2.6,
                LaggedStart(*[FadeIn(line, shift=UP * 0.05) for line in output], lag_ratio=0.2),
                duration=0.5,
            )
        if result_beat == 1:
            self.cue(6, self.subline("Ignition set this before the login prompt."), duration=0.7)
        elif result_beat == 2:
            self.cue(
                7.6, self.subline("The enabled service did its job, before SSH."), duration=0.7
            )
        elif result_beat == 3:
            self.cue(
                5.5,
                self.subline("Containers run without editing the protected base."),
                duration=0.8,
            )

    def direct_updates(self, beat):
        if beat == 0:
            self.diagram = UpdateDiagram()
            self.play(
                ReplacementTransform(self.bridge, self.diagram.slots),
                self.headline("Two slots. One running OS."),
                FadeIn(self.diagram.steps),
                FadeIn(self.diagram.pointer),
                FadeIn(self.diagram.data),
                FadeIn(self.diagram.caption),
                run_time=0.6,
            )
            self.play(
                Circumscribe(self.diagram.pointer, color=TEAL, buff=0.08),
                run_time=0.7,
            )
        else:
            self.diagram.play_beat(self, beat)
        self.add(self.diagram)

    def direct_extensions(self, beat):
        if beat == 0:
            self.base = stack_row("Flatcar base", "read-only image", -1.05, TEAL, width=9.6)
            self.overlay = stack_row(
                "System extension",
                "a compatible filesystem image",
                0.7,
                AMBER,
                width=9.6,
            )
            self.cue(
                0,
                ReplacementTransform(self.bridge, self.base),
                self.headline("Your stack. How do you add host tools?", size=40),
                duration=0.9,
            )
            self.cue(
                6.5,
                FadeIn(self.overlay, shift=LEFT * 1),
                self.headline("Add a compatible system extension.", size=40),
                duration=1.1,
            )
            self.cue(
                8.5,
                self.subline("Add an image, not a pile of hand-installed packages."),
                duration=0.8,
            )
        elif beat == 1:
            self.cue(
                0,
                self.headline("One visible tree. Two source images."),
                self.subline("systemd-sysext merges the view, not the underlying image."),
                self.overlay.animate.shift(DOWN * 0.6),
                duration=1,
            )
            self.view = SurroundingRectangle(
                VGroup(self.base, self.overlay),
                color=WHITE,
                buff=0.18,
                corner_radius=0.18,
                stroke_width=2,
            )
            self.cue(3, Create(self.view), duration=0.8)
            self.usr = badge("VISIBLE /usr", WHITE, width=3).move_to(UP * 1.55)
            self.cue(4.5, FadeIn(self.usr), duration=0.7)
            self.cue(
                7.5,
                Circumscribe(self.base, color=TEAL, buff=0.08),
                self.subline("The base underneath is unchanged."),
                duration=0.9,
            )
        else:
            self.cue(
                0,
                self.headline("For example: Kubernetes host tools."),
                self.subline("Compatibility and versions still need an explicit policy.", AMBER),
                duration=0.8,
            )
            tools = VGroup(
                *[
                    badge(text, AMBER, 2.6).move_to(RIGHT * ((i - 1) * 3) + UP * 0.2)
                    for i, text in enumerate(["kubelet", "kubeadm", "kubectl"])
                ]
            )
            self.cue(
                2.5,
                FadeOut(self.overlay[1]),
                FadeOut(self.overlay[2]),
                LaggedStart(*[GrowFromCenter(tool) for tool in tools], lag_ratio=0.5),
                duration=1.6,
            )
            self.cue(7, Circumscribe(tools, color=AMBER, buff=0.12), duration=1.1)

    def direct_workflow(self, beat):
        if beat == 0:
            self.host = machine().scale(1.18).move_to(RIGHT * 3.5)
            self.image = slab().scale(0.6).move_to(LEFT * 4.6 + DOWN * 0.9)
            self.doc = document().scale(0.55).move_to(LEFT * 4.6 + UP * 1.1)
            self.cue(
                0,
                ReplacementTransform(self.bridge, self.host),
                self.headline("A machine you can explain."),
                duration=0.9,
            )
            self.cue(2.2, FadeIn(self.image), FadeIn(self.doc), duration=0.8)
            paths = VGroup(
                arrow_between(LEFT * 3.2 + DOWN * 0.9, RIGHT * 0.9 + DOWN * 0.9),
                arrow_between(LEFT * 3.8 + UP * 1.1, RIGHT * 0.9 + UP * 0.1),
            )
            self.cue(4, Create(paths[0]), duration=0.8)
            self.cue(6, Create(paths[1]), duration=0.8)
            self.cue(
                8.2,
                self.subline("A versioned OS. A reviewed first-boot configuration."),
                duration=0.8,
            )
            self.paths = paths
        elif beat == 1:
            self.cue(
                0,
                self.headline("Keep the lifecycles separate."),
                FadeOut(self.paths),
                FadeOut(self.doc),
                FadeOut(self.image),
                self.host.animate.move_to(LEFT * 2.75),
                self.subline("The OS, host tools and apps are different artifacts."),
                duration=1,
            )
            self.owners = VGroup(
                *[
                    badge(text, colour, 4.6).move_to(RIGHT * 3.45 + UP * (1.05 - i * 1.05))
                    for i, (text, colour) in enumerate(
                        [
                            ("CONTAINERS: application releases", WHITE),
                            ("EXTENSIONS: compatible host tools", AMBER),
                            ("BASE OS: image updates", TEAL),
                        ]
                    )
                ]
            )
            self.cue(2.5, FadeIn(self.owners[0], shift=RIGHT * 0.3), duration=0.7)
            self.cue(4.6, FadeIn(self.owners[1], shift=RIGHT * 0.3), duration=0.7)
            self.cue(6.8, FadeIn(self.owners[2], shift=RIGHT * 0.3), duration=0.7)
        else:
            nodes = VGroup(*[machine().scale(0.98).move_to(RIGHT * x) for x in (-3.25, 3.25)])
            self.cue(
                0,
                self.headline("Remember those two servers?"),
                FadeOut(self.owners),
                ReplacementTransform(self.host, nodes[0]),
                self.subline("A known image. A reviewed recipe."),
                duration=1,
            )
            self.cue(2.5, GrowFromEdge(nodes[1], DOWN), duration=1)
            self.cue(
                4.4,
                *[Circumscribe(node[0], color=TEAL, buff=0.08) for node in nodes],
                duration=1,
            )
            new = [slab("BASE OS", "v2").scale(0.98).move_to(node[0]) for node in nodes]
            self.cue(
                6.5,
                self.headline("Replace the foundation. Preserve the data.", color=TEAL),
                LaggedStart(
                    *[
                        ReplacementTransform(node[0], target)
                        for node, target in zip(nodes, new, strict=True)
                    ],
                    lag_ratio=0.6,
                ),
                self.subline("Reproduce. Replace. Roll forward."),
                duration=2,
            )

    def direct_closing(self, beat):
        if beat == 0:
            self.local = machine().scale(1.3)
            self.cue(
                0,
                ReplacementTransform(self.bridge, self.local),
                self.headline("Start small. Start local."),
                self.subline("No cloud account. No Kubernetes cluster."),
                duration=0.9,
            )
            self.config_doc = document().scale(0.55).move_to(LEFT * 4.5 + UP * 0.2)
            self.cue(3, FadeIn(self.config_doc, shift=RIGHT * 0.4), duration=0.8)
            path = arrow_between(self.config_doc.get_right(), self.local.get_left())
            self.cue(5, Create(path), duration=0.7)
            self.cue(8, FadeOut(path), FadeOut(self.config_doc), duration=0.7)
        elif beat == 1:
            self.cue(
                0,
                self.local.animate.scale(0.72).move_to(LEFT * 3.5),
                self.headline("Boot. Inspect. Run."),
                self.subline("Documentation + demos are linked in the description."),
                duration=1,
            )
            self.url = label("flatcar.org", 64, TEAL, bold=True).move_to(RIGHT * 2.65)
            self.cue(3, AddTextLetterByLetter(self.url), duration=1.2)
            self.cue(6.7, Circumscribe(self.url, color=TEAL, buff=0.2), duration=1)
        else:
            self.cue(
                0,
                FadeOut(self.local),
                FadeOut(self.title),
                self.url.animate.move_to(DOWN * 1.5).scale(0.7),
                self.subline("A versioned foundation. Built to run containers."),
                duration=1,
            )
            mark = words("Operating System\nas Code", y=0.8, size=65, color=WHITE)
            self.cue(2.5, FadeIn(mark, shift=UP * 0.25), duration=1)
            self.cue(
                6,
                self.subline("Your introduction to Flatcar Container Linux."),
                duration=0.8,
            )


class Chapter01(DirectedChapter):
    chapter_index = 0


class Chapter02(DirectedChapter):
    chapter_index = 1


class Chapter03(DirectedChapter):
    chapter_index = 2


class Chapter04(DirectedChapter):
    chapter_index = 3


class Chapter05(DirectedChapter):
    chapter_index = 4


class Chapter06(DirectedChapter):
    chapter_index = 5


class Chapter07(DirectedChapter):
    chapter_index = 6


class Chapter08(DirectedChapter):
    chapter_index = 7


class Chapter09(DirectedChapter):
    chapter_index = 8


class Chapter10(DirectedChapter):
    chapter_index = 9
