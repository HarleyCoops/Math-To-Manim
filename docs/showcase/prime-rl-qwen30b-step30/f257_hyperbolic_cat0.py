from manim import *

class OpenAIMathF257AHyperbolicGroupWithScene(ThreeDScene):
    def construct(self):
        # Set camera orientation
        self.set_camera_orientation(phi=75 * DEGREES, theta=30 * DEGREES, zoom=0.8)

        # Title
        title = MathTex(r"\text{A Hyperbolic Group with No Geometric } \operatorname{CAT}(0) \text{ Action}", font_size=42)
        title.to_edge(UP, buff=0.5)
        self.add_fixed_in_frame_mobjects(title)

        # Act 1: Hyperbolic vs CAT(0) — Visual contrast
        self.play(Write(title), run_time=1.5)

        # Hyperbolic plane (Poincaré disk model)
        hyperbolic_disk = Circle(radius=3, color=BLUE, fill_opacity=0.1)
        hyperbolic_grid = self.create_hyperbolic_grid(radius=3, num_lines=12)
        hyperbolic_text = MathTex(r"\text{Hyperbolic } (\kappa < 0)", color=BLUE).to_corner(UL, buff=1)
        self.add_fixed_in_frame_mobjects(hyperbolic_text)

        # CAT(0) space: flat plane with geodesic triangles
        cat0_plane = Square(side_length=6, color=GREEN, fill_opacity=0.1).shift(3 * RIGHT)
        cat0_grid = self.create_grid_lines(6, 6)
        cat0_text = MathTex(r"\operatorname{CAT}(0)", color=GREEN).to_corner(UR, buff=1)
        self.add_fixed_in_frame_mobjects(cat0_text)

        # Animate hyperbolic and CAT(0) spaces
        self.play(Create(hyperbolic_disk), Create(hyperbolic_grid), Write(hyperbolic_text), run_time=2)
        self.play(Create(cat0_plane), Create(cat0_grid), Write(cat0_text), run_time=2)

        # Highlight the key difference: curvature
        curvature_label = MathTex(r"\kappa < 0", r"\quad \text{vs} \quad", r"\kappa \leq 0").to_edge(DOWN, buff=0.8)
        self.play(Write(curvature_label), run_time=1.5)

        # Act 2: Construct the counterexample group
        self.wait(1)
        self.play(FadeOut(hyperbolic_disk, hyperbolic_grid, hyperbolic_text, cat0_plane, cat0_grid, cat0_text, curvature_label), run_time=1.5)

        # Introduce group presentation
        group_presentation = MathTex(
            r"G = \langle a, b \mid a^2 = b^3 = (ab)^7 = 1 \rangle",
            font_size=36
        ).to_edge(UP, buff=0.8)
        self.add_fixed_in_frame_mobjects(group_presentation)

        # Finite classifying space: represent as a finite simplicial complex
        complex = self.create_finite_complex()
        complex.shift(3 * LEFT)
        self.play(Create(complex), run_time=2)

        # Label: finite classifying space
        finite_space = MathTex(r"\text{Finite } K(G,1)", font_size=30).next_to(complex, DOWN, buff=0.5)
        self.add_fixed_in_frame_mobjects(finite_space)

        # Now show failure to act geometrically
        failure_text = MathTex(
            r"\text{No proper cocompact isometric action on any } \operatorname{CAT}(0) \text{ space}",
            font_size=30
        ).to_edge(DOWN, buff=0.8)
        self.add_fixed_in_frame_mobjects(failure_text)

        # Animate a "failed action" — e.g., a group element trying to act but distorting
        self.play(
            FadeOut(group_presentation, complex, finite_space),
            run_time=1
        )
        self.play(Write(failure_text), run_time=2)

        # Final reveal: the answer is NO
        answer = MathTex(r"\text{Answer: } \boxed{\text{No}}", font_size=48, color=RED).to_edge(UP, buff=0.8)
        self.add_fixed_in_frame_mobjects(answer)

        # Highlight CAT(0) symbol
        cat0_symbol = MathTex(r"\operatorname{CAT}(0)", font_size=36).next_to(answer, DOWN, buff=0.4)
        self.play(Write(cat0_symbol), run_time=1.5)

        # Hold final frame
        self.wait(3)

    def create_hyperbolic_grid(self, radius, num_lines):
        """Create a Poincaré disk grid with radial and circular lines."""
        lines = VGroup()
        for i in range(num_lines):
            angle = i * (2 * PI / num_lines)
            line = Line(
                start=np.array([0, 0, 0]),
                end=np.array([radius * np.cos(angle), radius * np.sin(angle), 0]),
                color=BLUE_D
            ).set_opacity(0.5)
            lines.add(line)
        for r in np.linspace(0.1, radius, 10):
            circle = Circle(radius=r, color=BLUE_D).set_opacity(0.5)
            lines.add(circle)
        return lines

    def create_grid_lines(self, width, height):
        """Create a flat grid for CAT(0) space."""
        lines = VGroup()
        for x in np.linspace(-width/2, width/2, 10):
            line = Line(
                start=np.array([x, -height/2, 0]),
                end=np.array([x, height/2, 0]),
                color=GREEN_D
            ).set_opacity(0.5)
            lines.add(line)
        for y in np.linspace(-height/2, height/2, 10):
            line = Line(
                start=np.array([-width/2, y, 0]),
                end=np.array([width/2, y, 0]),
                color=GREEN_D
            ).set_opacity(0.5)
            lines.add(line)
        return lines

    def create_finite_complex(self):
        """Represent a finite simplicial complex (e.g., a triangulated torus or similar)."""
        # Simple tetrahedron as a model for finite K(G,1)
        vertices = [
            np.array([0, 0, 0]),
            np.array([1, 0, 0]),
            np.array([0.5, 0.866, 0]),
            np.array([0.5, 0.2887, 0.8165])
        ]
        faces = [
            [0, 1, 2],
            [0, 1, 3],
            [0, 2, 3],
            [1, 2, 3]
        ]
        complex = VGroup()
        for face in faces:
            triangle = Polygon(*[vertices[i] for i in face], color=RED, fill_opacity=0.2, stroke_width=2)
            complex.add(triangle)
        return complex
