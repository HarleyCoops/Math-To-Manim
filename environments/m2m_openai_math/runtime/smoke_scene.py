from manim import *


class M2MBuildSmokeScene(ThreeDScene):
    def construct(self):
        self.camera.background_color = "#0b0e14"
        self.set_camera_orientation(phi=62 * DEGREES, theta=-45 * DEGREES)
        title = Text("Prime Model Factory Build Smoke", font_size=28, color="#faf9f5").to_edge(UP, buff=0.4)
        formula = MathTex(r"Y(X) = -8\sqrt{2}\,\pi", color="#38bdf8").scale(0.9).move_to(UP * 2.1)
        self.add_fixed_in_frame_mobjects(title, formula)
        torus = Torus(major_radius=1.1, minor_radius=0.18).set_color("#38bdf8")
        self.play(Write(title), Create(torus), run_time=0.8)
        self.play(FadeOut(title), Write(formula), run_time=0.8)
        self.move_camera(phi=56 * DEGREES, theta=-15 * DEGREES, run_time=0.8)
        self.wait(0.4)
