"""Positive control: the same candidate group, with the correct conclusion."""
from manim import *


class OpenAIMathF257AHyperbolicGroupWithScene(ThreeDScene):
    def construct(self):
        self.camera.background_color = "#101726"
        self.set_camera_orientation(phi=0, theta=-90 * DEGREES)

        title = Text("Is this a CAT(0) counterexample?", font_size=43).to_edge(UP)
        group = Text("The (2,3,7) triangle group", font_size=40, color=BLUE_B)
        rels = MathTex(r"\langle a,b\mid a^2=b^3=(ab)^7=1\rangle").next_to(group, DOWN)
        self.add_fixed_in_frame_mobjects(title, group, rels)
        self.play(Write(title), FadeIn(group), Write(rels), run_time=2)
        self.wait(2)
        self.play(FadeOut(group), FadeOut(rels))

        quotient = Text("Two compact triangles form a fundamental domain", font_size=33)
        action = Text("It acts properly and cocompactly by isometries", font_size=35, color=BLUE_B)
        plane = Text("The hyperbolic plane is CAT(0)", font_size=36, color=TEAL_B)
        step = VGroup(quotient, action, plane).arrange(DOWN, buff=0.55)
        self.add_fixed_in_frame_mobjects(*step)
        self.play(Write(quotient))
        self.wait(1)
        self.play(Write(action))
        self.wait(1)
        self.play(Write(plane))
        self.wait(2)
        self.play(FadeOut(step))

        bottom = Text("This group is not a counterexample", font_size=43, color=GREEN_B)
        scope = Text("That does not settle the general question", font_size=29).next_to(bottom, DOWN)
        self.add_fixed_in_frame_mobjects(bottom, scope)
        self.play(Write(bottom), FadeIn(scope), run_time=2)
        self.wait(2)
