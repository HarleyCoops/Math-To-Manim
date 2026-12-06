from manim import *


class EulerSphereJourney(ThreeDScene):
    def construct(self):
        self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES)
        title = Tex(r"e^{i\pi}+1=0")
        self.add_fixed_in_frame_mobjects(title)
        self.play(Write(title))
        self.wait(0.5)
