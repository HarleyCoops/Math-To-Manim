"""The font probe of the Fable pipeline: which fonts exist and which glyphs they have.

The tests use the fonts of this machine. They skip, with the reason, when the
machine has no fonts, no Pillow or no DejaVu Sans Mono.
"""

from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

import pytest

from fable.tools import fonts

PIL = pytest.importorskip("PIL", reason="Pillow is not installed")

MONO = "DejaVu Sans Mono"
#: A private-use code point that DejaVu Sans Mono (and most fonts) do not map.
PRIVATE = ""


@pytest.fixture(autouse=True)
def fresh_cache(tmp_path, monkeypatch):
    """Each test looks for fonts again and keeps its cache file in its own folder."""
    monkeypatch.setattr(fonts, "_cache_file", lambda: tmp_path / "font-cache.json")
    fonts.clear_cache()
    yield
    fonts.clear_cache()


@pytest.fixture
def mono() -> Path:
    found = fonts.available_fonts()
    if not found:
        pytest.skip("no fonts were found on this machine")
    if MONO not in found:
        pytest.skip(f"{MONO} is not installed on this machine")
    return found[MONO]


@pytest.fixture
def no_fonttools(monkeypatch):
    """Make ``import fontTools`` fail, as on the render PC."""
    monkeypatch.setitem(sys.modules, "fontTools", None)
    monkeypatch.setitem(sys.modules, "fontTools.ttLib", None)
    fonts.clear_cache()


# --------------------------------------------------------------------- #
# available_fonts                                                        #
# --------------------------------------------------------------------- #

def test_available_fonts_maps_families_to_files(mono):
    found = fonts.available_fonts()
    assert len(found) >= 1
    assert all(isinstance(name, str) and name for name in found)
    assert all(path.suffix.lower() in fonts.FONT_SUFFIXES for path in found.values())
    assert mono.is_file()
    # The Regular style is preferred to Bold and Oblique.
    assert "bold" not in mono.name.lower() and "oblique" not in mono.name.lower()
    assert fonts.find_family("dejavu  sans MONO") == MONO
    assert fonts.find_family("No Such Family 123") is None


def test_available_fonts_is_cached_for_the_process(mono, monkeypatch):
    def no_second_look(*args, **kwargs):
        raise AssertionError("the fonts were looked up twice")

    monkeypatch.setattr(fonts, "_from_fontconfig", no_second_look)
    monkeypatch.setattr(fonts, "_scan_folders", no_second_look)
    assert fonts.available_fonts()[MONO] == mono
    copy = fonts.available_fonts()
    copy.clear()                                   # the caller gets its own dict
    assert MONO in fonts.available_fonts()


def test_style_rank_prefers_regular():
    rank = fonts._style_rank
    assert rank("Regular") == rank("Book") == 0
    assert rank("Regular") < rank("") < rank("Bold") < rank("Bold Italic")
    assert rank("8 Regular") == 0 and rank("Condensed Thin") > rank("Thin")


# --------------------------------------------------------------------- #
# the folder scan (the Windows path) and its cache file                  #
# --------------------------------------------------------------------- #

@pytest.fixture
def font_folder(mono, tmp_path, monkeypatch):
    """A folder with copies of a few font files, used in place of the system folders."""
    folder = tmp_path / "Fonts"
    folder.mkdir()
    for path in sorted(mono.parent.glob("DejaVuSansMono*.ttf")):
        shutil.copy(path, folder / path.name)
    (folder / "broken.ttf").write_bytes(b"this is not a font")
    (folder / "readme.txt").write_text("not a font", encoding="utf-8")
    monkeypatch.setattr(fonts, "font_folders", lambda: [folder, tmp_path / "missing"])
    monkeypatch.setattr(fonts, "_from_fontconfig", lambda: None)
    fonts.clear_cache()
    return folder


def test_the_folder_scan_reads_family_names_with_pillow(font_folder):
    found = fonts.available_fonts()
    assert set(found) == {MONO}
    assert found[MONO] == font_folder / "DejaVuSansMono.ttf"      # Regular, not Bold
    assert fonts.missing_glyphs(MONO, f"ℕ∀ö{PRIVATE}") == [PRIVATE]


def test_the_folder_scan_is_kept_in_a_cache_file(font_folder, monkeypatch, tmp_path):
    first = fonts.available_fonts()
    cache = json.loads((tmp_path / "font-cache.json").read_text(encoding="utf-8"))
    assert MONO in cache["fonts"]
    count = len(list(font_folder.glob("*.ttf")))
    assert cache["key"][0][:2] == [str(font_folder), count]

    from PIL import ImageFont

    def no_open(*args, **kwargs):
        raise AssertionError("a font file was opened although the cache is valid")

    fonts.clear_cache()
    monkeypatch.setattr(ImageFont, "truetype", no_open)
    assert fonts.available_fonts() == first


def test_a_changed_folder_is_scanned_again(font_folder, mono):
    assert set(fonts.available_fonts()) == {MONO}
    sans = mono.parent / "DejaVuSans.ttf"
    if not sans.is_file():
        pytest.skip("DejaVuSans.ttf is not next to DejaVuSansMono.ttf")
    shutil.copy(sans, font_folder / "DejaVuSans.ttf")
    fonts.clear_cache()
    assert set(fonts.available_fonts()) == {MONO, "DejaVu Sans"}


def test_a_broken_cache_file_is_ignored(font_folder, tmp_path):
    (tmp_path / "font-cache.json").write_text("{not json", encoding="utf-8")
    assert set(fonts.available_fonts()) == {MONO}


def test_a_collection_file_gives_every_family(tmp_path, monkeypatch):
    collections = sorted(Path("/usr/share/fonts").rglob("*.ttc")) if sys.platform.startswith(
        "linux") else []
    if not collections:
        pytest.skip("no .ttc font collection on this machine")
    folder = tmp_path / "Fonts"
    folder.mkdir()
    shutil.copy(collections[0], folder / collections[0].name)
    monkeypatch.setattr(fonts, "font_folders", lambda: [folder])
    monkeypatch.setattr(fonts, "_from_fontconfig", lambda: None)
    fonts.clear_cache()
    faces = fonts._faces()
    assert len(faces) >= 2, "a collection holds several families"
    assert len({index for _path, index, _rank in faces.values()}) >= 2


def test_scanning_the_system_folders_is_fast(mono, monkeypatch):
    monkeypatch.setattr(fonts, "_from_fontconfig", lambda: None)
    fonts.clear_cache()
    started = time.perf_counter()
    found = fonts.available_fonts()
    cold = time.perf_counter() - started
    assert MONO in found
    fonts.clear_cache()
    started = time.perf_counter()
    assert fonts.available_fonts() == found
    warm = time.perf_counter() - started
    assert cold < 20.0 and warm < 2.0, (cold, warm)


def test_without_pillow_the_folder_scan_finds_nothing(font_folder, monkeypatch):
    monkeypatch.setitem(sys.modules, "PIL", None)
    assert fonts.available_fonts() == {}
    assert fonts.missing_glyphs(MONO, "abc") is None
    assert "No fonts were found" in fonts.font_report([MONO], "abc")


# --------------------------------------------------------------------- #
# missing_glyphs: both ways                                              #
# --------------------------------------------------------------------- #

def check_glyphs() -> None:
    text = f"ℕ ∀ ö\n{PRIVATE} ∀ℕ abc \U000f0000"
    assert fonts.missing_glyphs(MONO, text) == [PRIVATE, "\U000f0000"]
    assert fonts.missing_glyphs(MONO, "ℕ∀ö λ ⊢ → ≤ ε") == []
    assert fonts.missing_glyphs(MONO, "") == []
    assert fonts.missing_glyphs(MONO, " \t\n​") == []          # white space is skipped
    assert fonts.missing_glyphs("dejavu sans mono", PRIVATE) == [PRIVATE]
    assert fonts.missing_glyphs("No Such Family 123", "abc") is None


def test_missing_glyphs_with_the_character_map(mono, monkeypatch):
    pytest.importorskip("fontTools", reason="fontTools is not installed")

    def no_mask(*args, **kwargs):
        raise AssertionError("Pillow was used although fontTools is here")

    monkeypatch.setattr(fonts, "_missing_by_mask", no_mask)
    check_glyphs()


def test_missing_glyphs_with_the_pillow_mask(mono, no_fonttools):
    with pytest.raises(ImportError):
        import fontTools.ttLib  # noqa: F401
    assert fonts._missing_by_cmap(str(mono), 0, "abc") is None
    check_glyphs()


def test_both_ways_agree_on_fonts_of_this_machine(mono):
    pytest.importorskip("fontTools", reason="fontTools is not installed")
    text = f"Aaöé ℕℤℚℝ ∀∃∈∉ ⊢λ→≤≥≠∞ ∑∏√ αβγ {PRIVATE} 中 я"
    chars = "".join(fonts._probe_chars(text))
    compared = 0
    for family in (MONO, "DejaVu Sans", "Liberation Mono", "Liberation Sans", "DejaVu Serif"):
        name = fonts.find_family(family)
        if name is None:
            continue
        path, index, _rank = fonts._faces()[name]
        by_cmap = fonts._missing_by_cmap(str(path), index, chars)
        by_mask = fonts._missing_by_mask(str(path), index, chars)
        assert by_cmap is not None and by_mask is not None
        assert by_mask == by_cmap, family
        compared += 1
    assert compared >= 1


def test_a_font_without_the_math_letters_reports_them(mono, no_fonttools):
    name = fonts.find_family("Liberation Mono")
    if name is None:
        pytest.skip("Liberation Mono is not installed on this machine")
    assert fonts.missing_glyphs(name, "x ≤ ℕ, ∀ö") == ["ℕ", "∀"]


def test_a_font_that_cannot_be_read_gives_none(mono, no_fonttools, tmp_path, monkeypatch):
    broken = tmp_path / "broken.ttf"
    broken.write_bytes(b"not a font")
    monkeypatch.setattr(fonts, "_FACES", {"Broken Sans": (broken, 0, 0)})
    monkeypatch.setattr(fonts, "_BY_FOLD", {"broken sans": "Broken Sans"})
    assert fonts.missing_glyphs("Broken Sans", "abc") is None
    assert "could not be read" in fonts.font_report(["Broken Sans"], "abc")


def test_without_pillow_and_fonttools_the_answer_is_none(mono, no_fonttools, monkeypatch):
    monkeypatch.setitem(sys.modules, "PIL", None)
    assert fonts.missing_glyphs(MONO, "abc") is None
    assert fonts.pick_font([MONO], "abc") is None


# --------------------------------------------------------------------- #
# pick_font, font_report, the tool                                       #
# --------------------------------------------------------------------- #

def test_pick_font_takes_the_first_family_with_every_glyph(mono):
    assert fonts.pick_font(["No Such Family 123", "dejavu sans mono"], "ℕ ∀ ö") == MONO
    assert fonts.pick_font([MONO], f"ℕ{PRIVATE}") is None
    assert fonts.pick_font([], "abc") is None
    liberation = fonts.find_family("Liberation Mono")
    if liberation is not None:
        assert fonts.pick_font([liberation, MONO], "ℕ ∀") == MONO
        assert fonts.pick_font([liberation, MONO], "plain") == liberation


def test_font_report_names_what_is_missing(mono):
    report = fonts.font_report(["No Such Family 123", "DejaVu Sans Mno", MONO], f"ℕ ∀ {PRIVATE}")
    lines = report.splitlines()
    assert lines[0] == "3 different characters to draw."
    assert lines[1].startswith("No Such Family 123: NOT INSTALLED")
    assert MONO in lines[2] and "Close names" in lines[2]         # the misspelt name
    assert lines[3] == f"{MONO}: MISSING 1: {PRIVATE} (U+E000)."
    assert lines[4] == "No family of your list has every character."

    good = fonts.font_report([MONO], "ℕ ∀ ö").splitlines()
    assert good[1] == f"{MONO}: OK, it has every character."
    assert good[-1] == f'Use "{MONO}".'


def test_font_report_proposes_families_that_fit(mono):
    liberation = fonts.find_family("Liberation Mono")
    if liberation is None:
        pytest.skip("Liberation Mono is not installed on this machine")
    report = fonts.font_report([liberation], "ℕ ∀")
    assert "MISSING 2: ℕ (U+2115), ∀ (U+2200)." in report
    assert "Families here that have all of them:" in report and MONO in report


def test_the_font_tool(mono):
    tool = fonts.fonts_tool()
    assert tool.name == "font_probe"
    assert set(tool.schema["properties"]) == {"families", "text"}
    assert tool.schema["properties"]["families"]["type"] == "array"
    assert tool.handler({"families": [MONO], "text": "ℕ"}).endswith(f'Use "{MONO}".')
    assert tool.handler({"families": MONO, "text": "ℕ"}).endswith(f'Use "{MONO}".')
    assert "'families'" in tool.handler({"text": "ℕ"})
    assert "NOT INSTALLED" in tool.handler({"families": ["No Such Family 123"], "text": ""})
