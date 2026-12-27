"""A zigzag can go downhill at every step. This is a quadratic, not model data.

    python -m manim -qm gradient_descent.py GradientDescent

For the GIF, run this from the directory containing GradientDescent.mp4:
    ffmpeg -i GradientDescent.mp4 -vf 'fps=15,scale=960:-2:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=none:diff_mode=rectangle' -loop 0 gradient-descent.gif

Beads are iterates. Chords connect them for visibility; they are not samples
of the loss between updates. The bowl uses horizontal coordinates (y, x/3)
so equal-loss ellipses are circular in the scaled plane. Take the gradient
in the original coordinates, BEFORE this display transform.
"""

import numpy as np
from manim import (
    DEGREES, LEFT, PI, Create, Dot, FadeOut, Line, MathTex,
    ParametricFunction, Text, ThreeDScene, VGroup, VMobject, linear,
)

INK, PAPER, TEAL, GOLD = "#090F17", "#FAF9F5", "#52D6CF", "#FFBF68"
RATE = 0.20
STEPS = 12


def loss(x, y):
    return (x * x + 9 * y * y) / 2


def descent():
    x, y = 3.0, 1.0
    yield x, y
    for _ in range(STEPS):
        x, y = x - RATE * x, y - RATE * 9 * y
        yield x, y


def surface(x, y):
    return np.array([2.16 + 2.78*y, 2.78*x/3, 1.77*loss(x, y)/4.5 - 2.9])


def bowl():
    mesh = VGroup()
    for angle in np.linspace(0, 2*PI, 48, endpoint=False):
        ray = [surface(3*r*np.sin(angle), r*np.cos(angle)) for r in np.linspace(0, 1.6, 70)]
        mesh.add(VMobject().set_points_as_corners(ray).set_stroke(TEAL, 0.9, 0.27))
    for i in range(1, 33):
        r = i / 20
        wire = ParametricFunction(
            lambda t: surface(3*r*np.sin(t), r*np.cos(t)), t_range=(0, 2*PI, 0.05),
        )
        width, opacity = (1.8, 0.8) if i % 4 == 0 else (0.95, 0.38)
        mesh.add(wire.set_stroke(TEAL, width, opacity))
    return mesh


def label(text, size, left, height, color=PAPER, font="DejaVu Sans Mono"):
    item = Text(text, font=font, font_size=size, color=color)
    return item.move_to([left, height, 0], aligned_edge=LEFT)


def bead(point, radius):
    return VGroup(*[
        Dot(point, radius=radius*scale, fill_opacity=alpha, color=color)
        for scale, alpha, color in [(3, 0.08, GOLD), (1.8, 0.24, GOLD), (1, 1, GOLD), (0.54, 1, PAPER)]
    ])


class GradientDescent(ThreeDScene):
    def construct(self):
        self.camera.background_color = INK
        self.set_camera_orientation(phi=60*DEGREES, theta=-90*DEGREES, focal_distance=1e6)
        # Before the first frame Cairo still has the default projection matrix.
        self.camera.reset_rotation_matrix()
        self.add(bowl())
        title = label("Gradient descent", 39, -6.55, 2.73, font="P052")
        formula = MathTex(r"L(x,y)=\tfrac{1}{2}(x^2+9y^2)", font_size=34, color=PAPER)
        formula.move_to([-6.52, 1.81, 0], aligned_edge=LEFT)
        self.add_fixed_in_frame_mobjects(
            title, formula,
            label("STEP", 19, -6.47, 0.58, TEAL), label("LOSS", 19, -4.62, 0.58, TEAL),
            Line([-6.42, -2.65, 0], [-2.84, -2.65, 0], color=TEAL, stroke_width=1.2, stroke_opacity=0.5),
        )
        # Project the actual 3D mesh points to draw constant-size markers in front of the wires.
        points = list(descent())
        projected = self.camera.project_points(np.array([surface(x, y) for x, y in points]))
        projected[:, 2] = 0
        graph = np.array([[-6.42 + 3.58*k/STEPS, -2.65 + 1.49*loss(x, y)/9, 0]
                          for k, (x, y) in enumerate(points)])
        marks = VGroup()
        for k, (x, y) in enumerate(points):
            if k:
                track = VGroup(*[
                    Line(path[k-1], path[k], color=color, stroke_width=width)
                    for path, color, width in [(projected, INK, 7), (projected, GOLD, 3.6), (graph, GOLD, 2.5)]
                ])
                self.add_fixed_in_frame_mobjects(track)
                self.play(
                    Create(track, lag_ratio=0),
                    active[2].animate.move_to(projected[k]),
                    active[3].animate.move_to(graph[k]),
                    rate_func=linear, run_time=0.4 if k < 6 else 0.2,
                    subcaption=f"Step {k}: loss {loss(x, y):.3f}",
                )
                self.remove(active)
                marks.add(track)
            active = VGroup(label(f"{k:02d}", 35, -6.47, -0.06),
                            label(f"{loss(x, y):.3f}", 35, -4.62, -0.06, GOLD),
                            bead(projected[k], 0.115), bead(graph[k], 0.074))
            dots = VGroup(Dot(projected[k], radius=0.058, color=GOLD), Dot(graph[k], radius=0.035, color=GOLD))
            marks.add(dots)
            self.add_fixed_in_frame_mobjects(dots, active)
            self.wait(0.8 if k == 0 else 0.2)
        self.wait(1.4)
        self.play(FadeOut(VGroup(marks, active)), run_time=0.4, subcaption="Reset")
