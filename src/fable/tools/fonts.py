"""Which fonts this machine has, and which characters each font can draw.

Manim draws ``Text`` with Pango. When a font has no glyph for a character,
Pango takes the glyph from another font or draws an empty box. Both look
wrong on screen. The art director asks here before a font goes into the look
bible: :func:`missing_glyphs` names the characters that a family cannot draw.

Pillow reads the fonts. It is imported inside the functions; without it the
functions return ``None`` or an empty result and do not raise.
"""

from __future__ import annotations

import difflib
import functools
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
from pathlib import Path
from typing import Any

from fable.runtime import ToolDef

FONT_SUFFIXES = (".ttf", ".otf", ".ttc")
_CACHE_NAME = "fable_fonts_cache_v1.json"
_REGULAR = frozenset({"regular", "book", "roman", "normal", "plain"})
_STYLED = frozenset({
    "bold", "italic", "oblique", "thin", "light", "black", "heavy", "condensed", "narrow",
    "semibold", "demibold", "demi", "extrabold", "ultrabold", "extralight", "ultralight",
    "medium", "slanted", "semicondensed", "extracondensed", "semilight", "caps", "inclined",
    "expanded", "compressed", "outline", "display", "hairline", "semi", "extra", "ultra",
})
# Families that are worth a look first when the listed ones do not fit.
_WELL_KNOWN = (
    "DejaVu Sans Mono", "Cascadia Mono", "Cascadia Code", "Consolas", "JuliaMono",
    "Noto Sans Mono", "Fira Code", "Lucida Console", "Courier New", "Menlo",
    "Segoe UI Symbol", "Cambria Math", "Segoe UI", "DejaVu Sans", "Noto Sans Math",
    "STIX Two Math", "Lucida Sans Unicode", "Arial Unicode MS", "Arial", "Helvetica Neue",
)

#: One face: (file, face index in the file, rank; a lower rank is closer to Regular).
Face = tuple[Path, int, int]

_LOCK = threading.RLock()
_FACES: dict[str, Face] | None = None     # family name -> face, as found
_BY_FOLD: dict[str, str] = {}             # casefolded family name -> family name


def clear_cache() -> None:
    """Forget the fonts found so far (the next call looks again)."""
    global _FACES
    with _LOCK:
        _FACES = None
        _BY_FOLD.clear()
        _missing_cached.cache_clear()


def _style_rank(style: str) -> int:
    words = style.lower().replace("-", " ").split()
    styled = sum(1 for word in words if word in _STYLED)
    if styled:
        return 2 + styled
    return 0 if any(word in _REGULAR for word in words) else 1


def _better(new: Face, old: Face) -> bool:
    def key(face: Face) -> tuple[int, int, int, int, str]:
        path, index, rank = face
        suffix = path.suffix.lower()
        order = FONT_SUFFIXES.index(suffix) if suffix in FONT_SUFFIXES else len(FONT_SUFFIXES)
        return (rank, index >> 16, order, len(path.name), str(path))
    return key(new) < key(old)


def _add(faces: dict[str, Face], family: str, face: Face) -> None:
    family = " ".join(family.split())
    if family and (family not in faces or _better(face, faces[family])):
        faces[family] = face


# --------------------------------------------------------------------- #
# finding the fonts                                                      #
# --------------------------------------------------------------------- #

def _from_fontconfig() -> dict[str, Face] | None:
    """The fonts that ``fc-list`` reports; ``None`` when it is absent or fails."""
    binary = shutil.which("fc-list")
    if binary is None:
        return None
    try:
        done = subprocess.run(
            [binary, "--format", "%{family}\t%{style}\t%{index}\t%{file}\n"],
            capture_output=True, encoding="utf-8", errors="replace", timeout=60,
            stdin=subprocess.DEVNULL, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if done.returncode != 0:
        return None
    faces: dict[str, Face] = {}
    for line in (done.stdout or "").splitlines():
        parts = line.split("\t")
        if len(parts) != 4:
            continue
        families, styles, raw_index, file_name = parts
        path = Path(file_name)
        if path.suffix.lower() not in FONT_SUFFIXES:
            continue  # Pango (Manim's Text) does not draw Type 1 or bitmap fonts
        try:
            index = int(raw_index)
        except ValueError:
            index = 0
        names = [name.strip() for name in families.split(",") if name.strip()]
        style_names = [style.strip() for style in styles.split(",")] or [""]
        for position, family in enumerate(names):
            # fc-list pairs "Family Thin" with "Regular" when the lists have one length.
            style = (style_names[position] if len(style_names) == len(names)
                     else style_names[0])
            _add(faces, family, (path, index, _style_rank(style)))
    return faces


def font_folders() -> list[Path]:
    """The folders where this system keeps its fonts."""
    home = Path.home()
    if sys.platform == "win32":
        windows = Path(os.environ.get("WINDIR") or os.environ.get("SystemRoot") or r"C:\Windows")
        local = os.environ.get("LOCALAPPDATA")
        folders = [windows / "Fonts"]
        if local:
            folders.append(Path(local) / "Microsoft" / "Windows" / "Fonts")
        return folders
    if sys.platform == "darwin":
        return [Path("/System/Library/Fonts"), Path("/Library/Fonts"), home / "Library" / "Fonts"]
    return [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), home / ".fonts",
            home / ".local" / "share" / "fonts"]


def _cache_file() -> Path:
    return Path(tempfile.gettempdir()) / _CACHE_NAME


def _font_files(folders: list[Path]) -> tuple[list[Path], list[list[Any]]]:
    """The font files below ``folders`` and the key of that state (count, newest mtime)."""
    files: list[Path] = []
    key: list[list[Any]] = []
    for folder in folders:
        found: list[Path] = []
        newest = 0
        try:
            for root, _dirs, names in os.walk(folder):
                for name in names:
                    if not name.lower().endswith(FONT_SUFFIXES):
                        continue
                    path = Path(root) / name
                    try:
                        newest = max(newest, path.stat().st_mtime_ns)
                    except OSError:
                        continue
                    found.append(path)
        except OSError:
            continue
        files.extend(sorted(found))
        key.append([str(folder), len(found), newest])
    return files, key


def _read_cache(key: list[list[Any]]) -> dict[str, Face] | None:
    try:
        data = json.loads(_cache_file().read_text(encoding="utf-8"))
        if data.get("key") != key:
            return None
        return {family: (Path(item[0]), int(item[1]), int(item[2]))
                for family, item in data["fonts"].items()}
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        return None


def _write_cache(key: list[list[Any]], faces: dict[str, Face]) -> None:
    try:
        target = _cache_file()
        temporary = target.with_name(f"{target.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        payload = {"key": key, "fonts": {family: [str(path), index, rank]
                                         for family, (path, index, rank) in faces.items()}}
        temporary.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        os.replace(temporary, target)
    except OSError:
        pass  # the cache only saves time


def _scan_folders(folders: list[Path]) -> dict[str, Face]:
    """Read the family name of every font file below ``folders`` with Pillow.

    The result is kept in a JSON file in the temp folder. The file is used
    again while the count of font files and their newest change time stay the
    same, so a few hundred fonts are opened only once.
    """
    files, key = _font_files(folders)
    cached = _read_cache(key)
    if cached is not None:
        return cached
    try:
        from PIL import ImageFont
    except ImportError:
        return {}
    faces: dict[str, Face] = {}
    for path in files:
        count = 32 if path.suffix.lower() == ".ttc" else 1
        for index in range(count):
            try:
                family, style = ImageFont.truetype(str(path), 12, index=index).getname()
            except Exception:  # noqa: BLE001 - a broken font, or past the last face
                break
            if family:
                _add(faces, str(family), (path, index, _style_rank(str(style or ""))))
    if faces:
        _write_cache(key, faces)
    return faces


def _faces() -> dict[str, Face]:
    global _FACES
    with _LOCK:
        if _FACES is None:
            found: dict[str, Face] | None = None
            if sys.platform != "win32":
                # Not on Windows: an fc-list there (MiKTeX has one) also lists TeX fonts,
                # which Pango cannot use.
                found = _from_fontconfig()
            if not found:
                found = _scan_folders(font_folders())
            _FACES = dict(sorted(found.items(), key=lambda item: item[0].casefold()))
            _BY_FOLD.clear()
            for family in _FACES:
                _BY_FOLD.setdefault(family.casefold(), family)
        return _FACES


def available_fonts() -> dict[str, Path]:
    """Family name -> a font file of that family (the Regular style when there is one).

    Windows: the files in ``C:\\Windows\\Fonts`` and the user's font folder,
    with the family name that Pillow reads. Other systems: ``fc-list`` when it
    exists, else the usual font folders. Only ``.ttf``, ``.otf`` and ``.ttc``
    files count. The result is cached for the process.
    """
    return {family: face[0] for family, face in _faces().items()}


def find_family(family: str) -> str | None:
    """The name of ``family`` as this system spells it (case is ignored), or ``None``."""
    faces = _faces()
    wanted = " ".join(str(family).split())
    if wanted in faces:
        return wanted
    return _BY_FOLD.get(wanted.casefold())


# --------------------------------------------------------------------- #
# glyphs                                                                 #
# --------------------------------------------------------------------- #

def _probe_chars(text: str) -> list[str]:
    """The characters of ``text`` to look for: unique, in order, no space or control."""
    seen: dict[str, None] = {}
    for char in str(text)[:4000]:
        if char.isspace() or unicodedata.category(char) in {"Cc", "Cf"}:
            continue
        seen.setdefault(char)
    return list(seen)


def _missing_by_cmap(path: str, index: int, chars: str) -> list[str] | None:
    """Look in the font's character map. ``None`` when fontTools cannot do it."""
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return None
    try:
        options: dict[str, Any] = {"lazy": True}
        if path.lower().endswith(".ttc"):
            options["fontNumber"] = index & 0xFFFF
        font = TTFont(path, **options)
        try:
            cmap = font.getBestCmap()
        finally:
            font.close()
    except Exception:  # noqa: BLE001 - an unusual font: let Pillow try
        return None
    if not cmap:
        return None
    return [char for char in chars if ord(char) not in cmap]


def _missing_by_mask(path: str, index: int, chars: str) -> list[str] | None:
    """Draw each character with Pillow and compare it with the ``.notdef`` glyph.

    A font draws its ``.notdef`` glyph (an empty box in most fonts) for a
    character that it does not have. Three code points that no font maps give
    that glyph. ``None`` when Pillow is absent or cannot open the font.
    """
    try:
        from PIL import ImageFont
    except ImportError:
        return None
    try:
        options: dict[str, Any] = {"index": index}
        if hasattr(ImageFont, "Layout"):
            options["layout_engine"] = ImageFont.Layout.BASIC
        font = ImageFont.truetype(path, 48, **options)

        def drawn(char: str) -> tuple[tuple[int, int], bytes]:
            mask = font.getmask(char)
            return (mask.size, bytes(mask))

        probes = [drawn(char) for char in ("\U0010ffff", "\U000effff", "\u0378")]
        notdef = max(probes, key=probes.count)
        return [char for char in chars if drawn(char) == notdef]
    except Exception:  # noqa: BLE001 - a font that Pillow cannot draw
        return None


@functools.lru_cache(maxsize=512)
def _missing_cached(path: str, index: int, chars: str) -> tuple[str, ...] | None:
    missing = _missing_by_cmap(path, index, chars)
    if missing is None:
        missing = _missing_by_mask(path, index, chars)
    return None if missing is None else tuple(missing)


def missing_glyphs(family: str, text: str) -> list[str] | None:
    """The characters of ``text`` that the font ``family`` has no glyph for.

    The characters are unique and in the order of ``text``; white space is
    skipped. ``[]`` means that the font draws all of them. ``None`` means that
    the question has no answer here: the family is not installed, or neither
    fontTools nor Pillow can read the font. The font's character map is used
    when ``fontTools`` is importable; else Pillow draws each character and the
    result is compared with the font's ``.notdef`` glyph.
    """
    name = find_family(family)
    if name is None:
        return None
    chars = _probe_chars(text)
    path, index, _rank = _faces()[name]
    result = _missing_cached(str(path), index, "".join(chars))
    return None if result is None else list(result)


def pick_font(candidates: list[str], text: str) -> str | None:
    """The first family of ``candidates`` that has a glyph for every character of ``text``.

    The name comes back as this system spells it. ``None`` when no family fits.
    """
    for family in candidates:
        if missing_glyphs(family, text) == []:
            return find_family(family)
    return None


def _show(char: str) -> str:
    return f"{char} (U+{ord(char):04X})"


def _others_that_fit(text: str, skip: set[str], *, limit: int = 6,
                     budget: float = 2.5) -> list[str]:
    """Installed families that draw all of ``text`` (well-known ones first)."""
    faces = _faces()
    order = [name for name in (find_family(family) for family in _WELL_KNOWN) if name]
    order += [family for family in faces if family not in order]
    started = time.perf_counter()
    fit: list[str] = []
    for family in order:
        if family in skip:
            continue
        if time.perf_counter() - started > budget or len(fit) >= limit:
            break
        if missing_glyphs(family, text) == []:
            fit.append(family)
    return fit


def font_report(families: list[str], text: str) -> str:
    """A short text for an agent: what each family lacks, and which family to use."""
    chars = _probe_chars(text)
    lines = [f"{len(chars)} different characters to draw."]
    complete: list[str] = []
    asked: set[str] = set()
    known = list(_faces())
    for family in families:
        name = find_family(family)
        if name is None:
            near = difflib.get_close_matches(str(family), known, n=3, cutoff=0.6)
            hint = f" Close names here: {', '.join(near)}." if near else ""
            lines.append(f"{family}: NOT INSTALLED on this machine.{hint}")
            continue
        asked.add(name)
        missing = missing_glyphs(name, text)
        if missing is None:
            lines.append(f"{name}: installed, but the font could not be read (is Pillow "
                         "installed?). Not checked.")
        elif missing:
            shown = ", ".join(_show(char) for char in missing[:20])
            more = f" and {len(missing) - 20} more" if len(missing) > 20 else ""
            lines.append(f"{name}: MISSING {len(missing)}: {shown}{more}.")
        else:
            complete.append(name)
            lines.append(f"{name}: OK, it has every character.")
    if complete:
        lines.append(f'Use "{complete[0]}".')
    else:
        lines.append("No family of your list has every character.")
        others = _others_that_fit(text, asked) if chars else []
        if others:
            lines.append("Families here that have all of them: " + ", ".join(others) + ".")
        elif known:
            lines.append("No installed family was found that has all of them: use other "
                         "characters, or write these with MathTex.")
        else:
            lines.append("No fonts were found on this machine (is Pillow installed?).")
    return "\n".join(lines)


def fonts_tool() -> ToolDef:
    """The tool ``font_probe``: :func:`font_report` for an agent."""

    def handler(args: dict[str, Any]) -> str:
        families = args.get("families") or []
        if isinstance(families, str):
            families = [families]
        families = [str(family) for family in families if str(family).strip()][:12]
        text = str(args.get("text") or "")
        if not families:
            return "Give the font families to check in 'families' (a list of names)."
        return font_report(families, text)

    return ToolDef(
        name="font_probe",
        description=("Check font families on this machine. For each family: is it installed, "
                     "and which characters of 'text' does it have no glyph for. Put every "
                     "special character that the film shows with Text into 'text'."),
        schema={"type": "object",
                "properties": {
                    "families": {"type": "array", "items": {"type": "string"},
                                 "description": "font family names, best first"},
                    "text": {"type": "string",
                             "description": "the characters that the font must draw"}},
                "required": ["families", "text"]},
        handler=handler)
