from manim import *

class OpenAIMathF324LipschitzEquivalenceWithoutLinearScene(ThreeDScene):
    def construct(self):
        # Set up 3D camera for immersive view
        self.set_camera_orientation(phi=75 * DEGREES, theta=30 * DEGREES, zoom=0.8)
        self.begin_ambient_camera_rotation(rate=0.1)

        # Title and subtitle
        title = Text("Lipschitz Equivalence Without Linear Isomorphism", font_size=36, weight=BOLD)
        subtitle = Text("Separable Real Banach Spaces", font_size=28, color=BLUE)
        subtitle.next_to(title, DOWN, buff=0.4)
        self.add_fixed_in_frame_mobjects(title, subtitle)
        self.wait(1.5)

        # Clear screen for act 1
        self.play(FadeOut(title), FadeOut(subtitle))

        # Act 1: Bi-Lipschitz Equivalence
        # Create two abstract 3D manifolds representing Banach spaces
        space_A = Surface(
            lambda u, v: np.array([
                2 * u * np.cos(v),
                2 * u * np.sin(v),
                0.3 * u**2 * np.sin(2*v)
            ]),
            u_range=[0.1, 1.5],
            v_range=[0, 2*PI],
            resolution=(15, 32),
            fill_opacity=0.6,
            color=BLUE_E
        ).set_style(fill_opacity=0.5, stroke_width=0.5)

        space_B = Surface(
            lambda u, v: np.array([
                2.2 * u * np.cos(v),
                2.2 * u * np.sin(v),
                0.25 * u**2 * np.sin(2*v) + 0.1 * np.sin(4*v)
            ]),
            u_range=[0.1, 1.5],
            v_range=[0, 2*PI],
            resolution=(15, 32),
            fill_opacity=0.6,
            color=GREEN_E
        ).set_style(fill_opacity=0.5, stroke_width=0.5)

        # Label spaces
        label_A = MathTex(r"X", font_size=32).move_to(space_A.get_center() + 1.5 * UP)
        label_B = MathTex(r"Y", font_size=32).move_to(space_B.get_center() + 1.5 * UP)

        # Add bi-Lipschitz map arrows
        arrow = Arrow(
            start=space_A.get_center() + 0.5 * RIGHT,
            end=space_B.get_center() + 0.5 * LEFT,
            buff=0.2,
            color=YELLOW,
            stroke_width=4
        )
        arrow_label = MathTex(r"f: X \\to Y", font_size=28).next_to(arrow, UP, buff=0.2)

        # Add Lipschitz condition text
        lipschitz_text = MathTex(r"\exists L > 0 \\ \text{s.t.} \\ \|f(x) - f(y)\|_Y \\ \leq L \|x - y\|_X", font_size=28)
        lipschitz_text.to_corner(UR, buff=1.0)

        # Animate act 1
        self.play(Create(space_A), Create(space_B), Write(label_A), Write(label_B), run_time=2)
        self.play(Create(arrow), Write(arrow_label), Write(lipschitz_text), run_time=1.5)
        self.wait(2)

        # Act 2: Non-Linear Isomorphism
        self.play(FadeOut(arrow), FadeOut(arrow_label), FadeOut(lipschitz_text))

        # Distort linear subspaces to show non-linearity
        # Draw a line segment in space_A (linear subspace)
        line_A = Line(
            start=space_A.get_center() + 0.5 * LEFT,
            end=space_A.get_center() + 0.5 * RIGHT,
            color=RED
        )
        line_A_label = MathTex(r"\text{Linear subspace in } X", font_size=24).next_to(line_A, DOWN, buff=0.3)

        # Map it via f (non-linear distortion)
        def map_line(u, v):
            x = 2 * u * np.cos(v)
            y = 2 * u * np.sin(v)
            z = 0.3 * u**2 * np.sin(2*v)
            # Apply non-linear warp
            return np.array([
                x + 0.1 * np.sin(2 * np.arctan2(y, x)),
                y + 0.1 * np.cos(2 * np.arctan2(y, x)),
                z
            ])

        warped_line = ParametricFunction(
            lambda t: np.array([
                2 * (0.5 + 0.5 * t) * np.cos(PI * t),
                2 * (0.5 + 0.5 * t) * np.sin(PI * t),
                0.3 * (0.5 + 0.5 * t)**2 * np.sin(2 * PI * t)
            ]) + np.array([
                0.1 * np.sin(2 * PI * t),
                0.1 * np.cos(2 * PI * t),
                0
            ]),
            t_range=[0, 1],
            color=RED
        )

        # Show warped line in space_B
        self.play(
            Create(line_A),
            Write(line_A_label),
            run_time=1.2
        )
        self.wait(0.5)
        self.play(
            ReplacementTransform(line_A, warped_line),
            line_A_label.animate.shift(1.5 * UP),
            run_time=2
        )
        self.wait(1)

        # Add non-isomorphism label
        non_iso_text = MathTex(r"\text{No linear isomorphism } T: X \\to Y", font_size=30, color=RED)
        non_iso_text.to_corner(UR, buff=1.0)
        self.play(Write(non_iso_text))

        # Final summary
        self.wait(2.5)
        self.play(
            FadeOut(space_A), FadeOut(space_B),
            FadeOut(line_A_label), FadeOut(non_iso_text),
            FadeOut(warped_line)
        )

        # Final statement
        final = Text("Bi-Lipschitz equivalent ≠ Linearly isomorphic", font_size=32, weight=BOLD, color=WHITE)
        final.to_edge(UP)
        self.add_fixed_in_frame_mobjects(final)
        self.wait(3)

        # End
        self.play(FadeOut(final))
        self.wait(0.5)
