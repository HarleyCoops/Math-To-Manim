"""Which installed font draws the Lean symbols as real glyphs (not hex boxes)?"""
import manimpango
from manim import Text

fonts = set(manimpango.list_fonts())
need = "ℕℝ∏∈∀≤→ε"
for font in ["Cascadia Mono", "Consolas", "Courier New", "Lucida Console", "Lucida Sans Unicode",
             "Cambria Math", "Segoe UI Symbol", "Segoe UI", "Arial Unicode MS", "DejaVu Sans Mono",
             "STIX Two Math", "Latin Modern Math", "MS Gothic", "Yu Gothic"]:
    if font not in fonts:
        print(f"{font:22s} not installed")
        continue
    row = []
    for ch in need:
        try:
            t = Text(ch, font=font, font_size=24)
            row.append(f"{ch}:{len(t.submobjects)}:{t.width / max(t.height, 1e-6):.2f}")
        except Exception as exc:  # noqa: BLE001
            row.append(f"{ch}:ERR")
    print(f"{font:22s} " + " ".join(row))
