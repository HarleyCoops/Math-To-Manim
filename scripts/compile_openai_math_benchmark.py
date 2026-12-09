"""Deterministic benchmark compiler for the pinned `openai/math` repository.

Parses:
  - `overview.tex` (17 mathematical disciplines, 376 result families)
  - `CONTENTS.md` (736 manuscripts with full abstracts and preprint PDF links)
  - `lean/formalization.yaml` (Lean 4 formalization catalogue, declarations, files)

Produces frozen, family-grouped, zero-leakage JSONL splits for Prime Intellect
Model Factory (`verifiers.v1`):
  - `families_all.jsonl` (all 376 synthesis tasks, stratified train/val/test)
  - `core_60_synthesis.jsonl` (curated 40 train / 10 val / 10 test core across all 17 disciplines)
  - `repair_tasks.jsonl` (openai/math-grounded visual-improvement repair tasks)
  - `benchmark_manifest.json` (provenance, SHA-256 digests, split & discipline stats)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import urllib.request
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

OPENAI_MATH_REPO = "openai/math"
OPENAI_MATH_COMMIT = "231fff3d84657fd4e36282e32c099d048bbe6b68"
BENCHMARK_SCHEMA_VERSION = "m2m.openai_math_benchmark.v1"

# Curated high-impact families (including reasoning-summary & showcase families)
# guaranteed inclusion in the 60-family core benchmark if present in overview.tex.
PRIORITY_FAMILIES: tuple[str, ...] = (
    "001",  # Milne's rationality conjecture
    "002",  # Full BSD formula in Selmer coranks 0 and 1
    "007",  # Ordinary two-point correlations of multiplicative functions
    "017",  # Irrationality exponent of pi
    "079",  # Local smoothing for Euclidean wave equation
    "087",  # Symmetric and general Mahler conjectures
    "102",  # Ordinary NP-hardness at basic SDP threshold
    "159",  # Quasipolynomial bounds for arithmetic progressions
    "197",  # Kaplansky's direct-finiteness conjecture in char 2
    "221",  # Mezard-Parisi formula for diluted spin glasses
    "271",  # Spontaneous magnetization in quantum Heisenberg ferromagnet
    "287",  # Isomorphism of free group factors
    "362",  # 3D relativistic Vlasov-Maxwell system
)

_LATEX_INLINE_RE = re.compile(r"\$([^$]{2,140})\$")
_MD_MATH_RE = re.compile(r"\$`([^`]{2,140})`\$")
_HREF_RE = re.compile(r"\\href\{([^}]+)\}\{([^}]+)\}")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_text(text: str) -> str:
    return _sha256_bytes(text.encode("utf-8"))


def _canonical_json_line(obj: dict[str, Any]) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _fetch_raw(path: str, *, commit: str = OPENAI_MATH_COMMIT) -> str:
    url = f"https://raw.githubusercontent.com/{OPENAI_MATH_REPO}/{commit}/{path}"
    req = urllib.request.Request(url, headers={"User-Agent": "math-to-manim-model-factory/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _read_brace_group(text: str, pos: int) -> tuple[str, int]:
    """Read a balanced `{...}` LaTeX argument starting at `pos`."""
    n = len(text)
    while pos < n and text[pos].isspace():
        pos += 1
    if pos >= n or text[pos] != "{":
        raise ValueError(f"expected '{{' at offset {pos}")
    depth = 0
    start = pos + 1
    i = pos
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start:i], i + 1
        i += 1
    raise ValueError(f"unterminated brace group starting at offset {pos}")


def _clean_latex_prose(text: str) -> str:
    s = text.replace("--", "–").replace("~", " ").replace("\\&", "&")
    s = re.sub(r"\\emph\{([^}]+)\}", r"\1", s)
    s = re.sub(r"\\textbf\{([^}]+)\}", r"\1", s)
    s = re.sub(r"\\texttt\{([^}]+)\}", r"\1", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _extract_formulas(text: str, *, max_items: int = 5) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for rx in (_MD_MATH_RE, _LATEX_INLINE_RE):
        for m in rx.finditer(text):
            expr = m.group(1).strip()
            # Keep meaningful mathematical expressions (not trivial single letters)
            if len(expr) < 3 or expr.isalpha():
                continue
            norm = re.sub(r"\s+", " ", expr)
            if norm not in seen:
                seen.add(norm)
                found.append(norm)
            if len(found) >= max_items:
                return found
    return found


def _extract_key_terms(title: str, summary: str, discipline: str) -> list[str]:
    stop = {
        "the", "and", "for", "with", "that", "from", "over", "into", "this", "every",
        "proves", "prove", "shows", "show", "gives", "give", "using", "under", "whose",
        "result", "results", "theorem", "conjecture", "formula", "problem", "paper",
        "together", "including", "every", "some", "single", "without", "between",
    }
    raw_words = re.findall(r"[A-Za-z][A-Za-z0-9\-']{3,}", f"{title} {summary}")
    terms: list[str] = []
    seen: set[str] = set()
    for w in raw_words:
        wl = w.lower().strip("'-")
        if len(wl) < 4 or wl in stop or wl in seen:
            continue
        seen.add(wl)
        terms.append(wl)
        if len(terms) >= 8:
            break
    if not terms:
        terms.append(discipline.lower())
    return terms


def parse_overview_tex(overview_tex: str) -> list[dict[str, Any]]:
    r"""Parse all `\cataloguesection` disciplines and `\resultentry` families."""
    token_re = re.compile(r"\\(cataloguesection|resultentry)(?=\s*\{)")
    current_discipline = "Uncategorized"
    families: list[dict[str, Any]] = []

    pos = 0
    while True:
        m = token_re.search(overview_tex, pos)
        if not m:
            break
        kind = m.group(1)
        cursor = m.end()
        if kind == "cataloguesection":
            disc_name, cursor = _read_brace_group(overview_tex, cursor)
            _, cursor = _read_brace_group(overview_tex, cursor)
            current_discipline = _clean_latex_prose(disc_name)
        else:
            fam_id, cursor = _read_brace_group(overview_tex, cursor)
            title, cursor = _read_brace_group(overview_tex, cursor)
            summary, cursor = _read_brace_group(overview_tex, cursor)
            links_raw, cursor = _read_brace_group(overview_tex, cursor)

            manuscripts: list[dict[str, str]] = []
            for hm in _HREF_RE.finditer(links_raw):
                href, label = hm.group(1).strip(), _clean_latex_prose(hm.group(2))
                preprint_rel = ""
                if "/preprints/" in href:
                    preprint_rel = "preprints/" + href.split("/preprints/", 1)[1]
                manuscripts.append({"title": label, "url": href, "preprint_path": preprint_rel})

            families.append(
                {
                    "family_id": fam_id.strip().zfill(3),
                    "discipline": current_discipline,
                    "title": _clean_latex_prose(title),
                    "summary": _clean_latex_prose(summary),
                    "manuscripts": manuscripts,
                }
            )
        pos = cursor

    return families


def parse_contents_md(contents_md: str) -> dict[str, dict[str, Any]]:
    """Parse `CONTENTS.md` for full manuscript abstracts keyed by family_id & preprint path."""
    # Split on `**NNN. ...` headers inside table cells
    fam_re = re.compile(r"\*\*(\d{3})\.\s+([^*]+?)\*\*")
    paper_re = re.compile(r"&emsp;\[([^\]]+)\]\((preprints/[^)]+)\)\s*\n\s*\n([^\n<]+)")

    abstracts_by_path: dict[str, str] = {}
    for pm in paper_re.finditer(contents_md):
        rel_path = pm.group(2).strip()
        abstract = re.sub(r"<[^>]+>", "", pm.group(3)).strip()
        abstract = re.sub(r"\s+", " ", abstract)
        abstracts_by_path[rel_path] = abstract

    family_blocks: dict[str, dict[str, Any]] = {}
    matches = list(fam_re.finditer(contents_md))
    for i, fm in enumerate(matches):
        fid = fm.group(1).zfill(3)
        start = fm.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(contents_md)
        chunk = contents_md[start:end]
        papers = []
        for pm in paper_re.finditer(chunk):
            rel = pm.group(2).strip()
            papers.append(
                {
                    "title": pm.group(1).strip(),
                    "preprint_path": rel,
                    "abstract": abstracts_by_path.get(rel, ""),
                }
            )
        family_blocks[fid] = {"papers": papers}

    return {"families": family_blocks, "by_path": abstracts_by_path}


def parse_formalization_yaml(yaml_text: str) -> dict[str, dict[str, Any]]:
    """Parse `lean/formalization.yaml` without requiring PyYAML.

    Extracts:
      - `formalized_paths`: set of `preprints/...` paths listed under `sources:`
      - `declarations`: list of `{declaration, file, comparator_config}` entries
    """
    formalized_paths: set[str] = set()
    for m in re.finditer(r"^\s*id:\s*\.\./(preprints/\S+)\s*$", yaml_text, flags=re.MULTILINE):
        formalized_paths.add(m.group(1).strip())

    # Also match directory slug (`preprints/<FolderName>`) so sibling PDFs in the same preprint folder match
    formalized_dirs: set[str] = {
        "/".join(p.split("/")[:2]) for p in formalized_paths if len(p.split("/")) >= 2
    }

    declarations: list[dict[str, str]] = []
    block_re = re.compile(
        r"comparator_config:\s*(\S+)\s*\n\s*declaration:\s*(\S+)\s*\n\s*file:\s*(\S+)",
        flags=re.MULTILINE,
    )
    for bm in block_re.finditer(yaml_text):
        declarations.append(
            {
                "comparator_config": bm.group(1).strip(),
                "declaration": bm.group(2).strip(),
                "file": bm.group(3).strip(),
            }
        )

    return {
        "formalized_paths": sorted(formalized_paths),
        "formalized_dirs": sorted(formalized_dirs),
        "declarations": declarations,
    }


def _slugify(text: str, max_len: int = 36) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return (s[:max_len].strip("_")) or "math_family"


def _camel_scene_name(family_id: str, title: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", title)[:4]
    camel = "".join(w.capitalize() for w in words if w)
    return f"OpenAIMathF{family_id}{camel}Scene"


def _assign_stratified_splits(records: list[dict[str, Any]]) -> None:
    """Assign deterministic zero-leakage train/val/test splits stratified by discipline & Lean status."""
    buckets: dict[tuple[str, bool], list[dict[str, Any]]] = defaultdict(list)
    for rec in records:
        buckets[(rec["discipline"], bool(rec["lean_formalized"]))].append(rec)

    # Sort deterministically by hash of family_id inside each stratum, then allocate ~70/15/15
    for key in sorted(buckets.keys()):
        group = sorted(
            buckets[key],
            key=lambda r: hashlib.sha256(f"split-v1:{r['family_id']}".encode()).hexdigest(),
        )
        n = len(group)
        if n == 1:
            group[0]["split"] = "train"
        elif n == 2:
            group[0]["split"] = "train"
            group[1]["split"] = "test"
        else:
            n_test = max(1, round(n * 0.15))
            n_val = max(1, round(n * 0.15))
            n_train = max(1, n - n_test - n_val)
            for idx, rec in enumerate(group):
                if idx < n_train:
                    rec["split"] = "train"
                elif idx < n_train + n_val:
                    rec["split"] = "val"
                else:
                    rec["split"] = "test"


def _select_core_60(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Select exactly 60 stratified families: 40 train / 10 val / 10 test across all 17 disciplines."""
    targets = {"train": 40, "val": 10, "test": 10}
    by_id = {r["family_id"]: r for r in records}
    selected: dict[str, dict[str, Any]] = {}
    counts = {"train": 0, "val": 0, "test": 0}
    disc_counts: dict[str, int] = defaultdict(int)

    def _try_add(rec: dict[str, Any]) -> bool:
        fid = rec["family_id"]
        sp = rec["split"]
        if fid in selected or counts[sp] >= targets[sp]:
            return False
        selected[fid] = rec
        counts[sp] += 1
        disc_counts[rec["discipline"]] += 1
        return True

    # 1. Include priority landmark families first
    for fid in PRIORITY_FAMILIES:
        if fid in by_id:
            _try_add(by_id[fid])

    # 2. Ensure every single one of the 17 disciplines has at least 2 representatives (preferring Lean-formalized)
    disciplines = sorted({r["discipline"] for r in records})
    for disc in disciplines:
        candidates = sorted(
            [r for r in records if r["discipline"] == disc],
            key=lambda r: (0 if r["lean_formalized"] else 1, r["family_id"]),
        )
        for cand in candidates:
            if disc_counts[disc] >= 2:
                break
            _try_add(cand)

    # 3. Round-robin across disciplines to fill remaining train/val/test quotas cleanly
    for sp in ("test", "val", "train"):
        while counts[sp] < targets[sp]:
            progressed = False
            for disc in sorted(disciplines, key=lambda d: (disc_counts[d], d)):
                if counts[sp] >= targets[sp]:
                    break
                cands = sorted(
                    [r for r in records if r["discipline"] == disc and r["split"] == sp and r["family_id"] not in selected],
                    key=lambda r: (0 if r["lean_formalized"] else 1, -len(r["required_formulas"]), r["family_id"]),
                )
                if cands and _try_add(cands[0]):
                    progressed = True
            if not progressed:
                # Fallback if any split bucket had fewer than target in remaining strata
                for rec in records:
                    if rec["split"] == sp and rec["family_id"] not in selected:
                        if _try_add(rec):
                            break
                else:
                    break

    return sorted(selected.values(), key=lambda r: (r["split"], r["family_id"]))


_REPAIR_DEFECTS: tuple[dict[str, Any], ...] = (
    {
        "mutation_id": "hud_unfixed_3d",
        "defect_family": "missing_fixed_in_frame",
        "description": "2D title and theorem MathTex rotate with the 3D camera instead of staying pinned via add_fixed_in_frame_mobjects.",
    },
    {
        "mutation_id": "off_frame_title",
        "defect_family": "off_frame_placement",
        "description": "Header title is shifted outside the safe 16:9 viewport margin (x=8.4).",
    },
    {
        "mutation_id": "formula_overlap",
        "defect_family": "text_formula_crowding",
        "description": "Title and main theorem formula collide at y=0.05 without clearing or vertical separation.",
    },
    {
        "mutation_id": "tiny_illegible_tex",
        "defect_family": "below_readability_threshold",
        "description": "Formula font_size=12 and scale=0.25 fall below readable threshold.",
    },
    {
        "mutation_id": "temporal_stacking",
        "defect_family": "temporal_stacking",
        "description": "Act 1 title and Act 2 theorem text stack simultaneously without FadeOut transition.",
    },
    {
        "mutation_id": "static_camera_no_zoom",
        "defect_family": "absent_or_weak_zoom",
        "description": "3D scene never uses move_camera or orientation transition to highlight the geometric focal object.",
    },
)


def _render_baseline_repair_scene(
    *,
    scene_class: str,
    title: str,
    formula: str,
    lean_note: str,
    mutation_id: str,
) -> tuple[dict[str, Any], str]:
    """Generate a real Manim ThreeDScene baseline with one known injected visual defect."""
    safe_title = title.replace("\\", "").replace("'", "")[:56]
    safe_formula = formula.replace("'", "") if formula else r"f(x) = \sum_{n=1}^{\infty} a_n x^n"
    safe_note = lean_note.replace("'", "")[:68]

    spec: dict[str, Any] = {
        "schema_version": "m2m.openai_math_scene_spec.v1",
        "scene_class": scene_class,
        "duration_seconds": 8.0,
        "palette": {"background": "#0b0e14", "accent": "#38bdf8", "highlight": "#f97316", "ink": "#faf9f5"},
        "objects": [
            {"id": "title", "kind": "text", "text": safe_title, "x": 0.0, "y": 3.1, "font_size": 30, "fixed_in_frame": True},
            {"id": "formula", "kind": "math", "text": safe_formula, "x": 0.0, "y": 2.2, "font_size": 34, "scale": 0.9, "fixed_in_frame": True},
            {"id": "lean_badge", "kind": "text", "text": safe_note, "x": 0.0, "y": -3.2, "font_size": 20, "fixed_in_frame": True},
            {"id": "focus_surface", "kind": "surface", "radius": 1.15, "x": 0.0, "y": -0.2},
        ],
        "staging": {"clear_title_before_formula": True, "fixed_in_frame_hud": True},
        "camera": {"phi_deg": 62.0, "theta_deg": -45.0, "move_to_theta_deg": -15.0},
    }

    title_pos = "UP * 3.1"
    formula_pos = "UP * 2.2"
    title_fs = 30
    formula_scale = 0.9
    use_fixed = True
    clear_before_act2 = True
    use_move_camera = True

    if mutation_id == "hud_unfixed_3d":
        use_fixed = False
        spec["staging"]["fixed_in_frame_hud"] = False
        spec["objects"][0]["fixed_in_frame"] = False
        spec["objects"][1]["fixed_in_frame"] = False
    elif mutation_id == "off_frame_title":
        title_pos = "RIGHT * 8.4 + UP * 3.1"
        spec["objects"][0]["x"] = 8.4
    elif mutation_id == "formula_overlap":
        title_pos = "UP * 0.05"
        formula_pos = "ORIGIN"
        spec["objects"][0]["y"] = 0.05
        spec["objects"][1]["y"] = 0.0
    elif mutation_id == "tiny_illegible_tex":
        title_fs = 12
        formula_scale = 0.25
        spec["objects"][0]["font_size"] = 12
        spec["objects"][1]["scale"] = 0.25
    elif mutation_id == "temporal_stacking":
        clear_before_act2 = False
        spec["staging"]["clear_title_before_formula"] = False
    elif mutation_id == "static_camera_no_zoom":
        use_move_camera = False
        spec["camera"]["move_to_theta_deg"] = -45.0

    fixed_line = "        self.add_fixed_in_frame_mobjects(title, formula, badge)\n" if use_fixed else ""
    clear_line = "        self.play(FadeOut(title), run_time=0.5)\n" if clear_before_act2 else ""
    cam_line = (
        "        self.move_camera(phi=56 * DEGREES, theta=-15 * DEGREES, run_time=1.8)\n"
        if use_move_camera
        else "        self.wait(1.8)\n"
    )

    code = (
        "from manim import *\n\n"
        f"class {scene_class}(ThreeDScene):\n"
        "    def construct(self):\n"
        "        self.camera.background_color = '#0b0e14'\n"
        "        self.set_camera_orientation(phi=62 * DEGREES, theta=-45 * DEGREES)\n"
        f"        title = Text('{safe_title}', font_size={title_fs}, color='#faf9f5').move_to({title_pos})\n"
        f"        formula = MathTex(r'{safe_formula}', color='#38bdf8').scale({formula_scale}).move_to({formula_pos})\n"
        f"        badge = Text('{safe_note}', font_size=20, color='#94a3b8').to_edge(DOWN, buff=0.3)\n"
        f"{fixed_line}"
        "        surface = Torus(major_radius=1.15, minor_radius=0.18).set_color('#38bdf8')\n"
        "        accent = Sphere(radius=0.32).set_color('#f97316').shift(RIGHT * 1.15)\n"
        "        self.play(Write(title), run_time=1.0)\n"
        f"{clear_line}"
        "        self.play(Write(formula), FadeIn(badge), Create(surface), FadeIn(accent), run_time=1.6)\n"
        f"{cam_line}"
        "        self.wait(1.0)\n"
    )
    return spec, code


def build_repair_tasks(core_families: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Build 36 openai/math visual-improvement repair tasks (24 train / 6 val / 6 test)."""
    repair_rows: list[dict[str, Any]] = []
    per_split_limit = {"train": 4, "val": 1, "test": 1}
    picked_per_split: dict[str, int] = defaultdict(int)

    for fam in core_families:
        sp = fam["split"]
        if picked_per_split[sp] >= per_split_limit[sp]:
            continue
        picked_per_split[sp] += 1
        primary_formula = (fam["required_formulas"] or [r"\sum_{k=1}^{n} a_k"])[0]
        lean_note = (
            "Lean 4 main result formalized (axioms/scope per openai/math)"
            if fam["lean_formalized"]
            else "Unformalized openai/math preprint (peer review pending)"
        )
        for defect in _REPAIR_DEFECTS:
            mut_id = defect["mutation_id"]
            scene_cls = fam["recommended_scene_class"]
            spec, code = _render_baseline_repair_scene(
                scene_class=scene_cls,
                title=fam["title"],
                formula=primary_formula,
                lean_note=lean_note,
                mutation_id=mut_id,
            )
            repair_rows.append(
                {
                    "schema_version": BENCHMARK_SCHEMA_VERSION,
                    "task_id": f"openai_math.repair.f{fam['family_id']}.{mut_id}",
                    "task_mode": "repair",
                    "family_id": fam["family_id"],
                    "discipline": fam["discipline"],
                    "split": sp,
                    "title": fam["title"],
                    "summary": fam["summary"],
                    "lean_formalized": fam["lean_formalized"],
                    "required_concepts": fam["required_concepts"],
                    "required_formulas": [primary_formula],
                    "scene_class": scene_cls,
                    "defect_family": defect["defect_family"],
                    "mutation_id": mut_id,
                    "defect_description": defect["description"],
                    "baseline_scene_spec": spec,
                    "baseline_code": code,
                    "source_commit": fam["source_commit"],
                }
            )
    return repair_rows


def compile_benchmark(
    output_dir: Path,
    *,
    commit: str = OPENAI_MATH_COMMIT,
    overview_tex: str | None = None,
    contents_md: str | None = None,
    formalization_yaml: str | None = None,
) -> dict[str, Any]:
    """Compile all 376 `openai/math` families + 60-family core + repair tasks into `output_dir`."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    ov_text = overview_tex if overview_tex is not None else _fetch_raw("overview.tex", commit=commit)
    ct_text = contents_md if contents_md is not None else _fetch_raw("CONTENTS.md", commit=commit)
    fy_text = formalization_yaml if formalization_yaml is not None else _fetch_raw("lean/formalization.yaml", commit=commit)

    raw_families = parse_overview_tex(ov_text)
    contents = parse_contents_md(ct_text)
    lean_cat = parse_formalization_yaml(fy_text)

    formalized_paths = set(lean_cat["formalized_paths"])
    formalized_dirs = set(lean_cat["formalized_dirs"])

    compiled: list[dict[str, Any]] = []
    for fam in raw_families:
        fid = fam["family_id"]
        c_block = contents["families"].get(fid, {})
        c_papers = c_block.get("papers") or []
        by_path = contents["by_path"]

        enriched_manuscripts: list[dict[str, Any]] = []
        lean_matched_paths: list[str] = []
        seen_paths: set[str] = set()

        for ms in fam["manuscripts"]:
            rel = ms.get("preprint_path", "")
            if rel in seen_paths:
                continue
            seen_paths.add(rel)
            folder = "/".join(rel.split("/")[:2]) if "/" in rel else ""
            is_lean = (rel in formalized_paths) or (folder in formalized_dirs)
            if is_lean:
                lean_matched_paths.append(rel)
            enriched_manuscripts.append(
                {
                    "title": ms["title"],
                    "preprint_path": rel,
                    "abstract": by_path.get(rel, ""),
                    "lean_formalized": is_lean,
                }
            )

        for cp in c_papers:
            rel = cp["preprint_path"]
            if rel not in seen_paths:
                seen_paths.add(rel)
                folder = "/".join(rel.split("/")[:2]) if "/" in rel else ""
                is_lean = (rel in formalized_paths) or (folder in formalized_dirs)
                if is_lean:
                    lean_matched_paths.append(rel)
                enriched_manuscripts.append(
                    {
                        "title": cp["title"],
                        "preprint_path": rel,
                        "abstract": cp["abstract"],
                        "lean_formalized": is_lean,
                    }
                )

        primary_abstract = next((m["abstract"] for m in enriched_manuscripts if m.get("abstract")), "")
        combined_text = f"{fam['title']}\n{fam['summary']}\n{primary_abstract}"
        formulas = _extract_formulas(combined_text, max_items=5)
        concepts = _extract_key_terms(fam["title"], fam["summary"], fam["discipline"])
        lean_flag = bool(lean_matched_paths)
        scene_cls = _camel_scene_name(fid, fam["title"])

        compiled.append(
            {
                "schema_version": BENCHMARK_SCHEMA_VERSION,
                "task_id": f"openai_math.synthesis.f{fid}",
                "task_mode": "synthesis",
                "family_id": fid,
                "slug": f"f{fid}_{_slugify(fam['title'])}",
                "discipline": fam["discipline"],
                "title": fam["title"],
                "summary": fam["summary"],
                "primary_abstract": primary_abstract,
                "manuscript_count": len(enriched_manuscripts),
                "manuscripts": enriched_manuscripts[:3],
                "lean_formalized": lean_flag,
                "lean_preprint_paths": lean_matched_paths,
                "lean_epistemic_status": (
                    "Main result has an accompanying Lean 4 formalization in openai/math (state verification scope honestly; do not extrapolate beyond formalized hypotheses)."
                    if lean_flag
                    else "Unformalized preprint in openai/math without a Lean 4 certificate (explicitly label as unformalized raw research preprint, never claim Lean-verified)."
                ),
                "required_concepts": concepts,
                "required_formulas": formulas,
                "recommended_scene_class": scene_cls,
                "source_repo": OPENAI_MATH_REPO,
                "source_commit": commit,
            }
        )

    _assign_stratified_splits(compiled)
    core_60 = _select_core_60(compiled)
    repair_tasks = build_repair_tasks(core_60)

    all_path = output_dir / "families_all.jsonl"
    core_path = output_dir / "core_60_synthesis.jsonl"
    repair_path = output_dir / "repair_tasks.jsonl"
    manifest_path = output_dir / "benchmark_manifest.json"

    all_bytes = ("\n".join(_canonical_json_line(r) for r in compiled) + "\n").encode("utf-8")
    core_bytes = ("\n".join(_canonical_json_line(r) for r in core_60) + "\n").encode("utf-8")
    repair_bytes = ("\n".join(_canonical_json_line(r) for r in repair_tasks) + "\n").encode("utf-8")

    all_path.write_bytes(all_bytes)
    core_path.write_bytes(core_bytes)
    repair_path.write_bytes(repair_bytes)

    def _split_counts(rows: list[dict[str, Any]]) -> dict[str, int]:
        return {sp: sum(1 for r in rows if r["split"] == sp) for sp in ("train", "val", "test")}

    disc_counts = defaultdict(int)
    for r in compiled:
        disc_counts[r["discipline"]] += 1

    manifest = {
        "schema_version": BENCHMARK_SCHEMA_VERSION,
        "source_repo": OPENAI_MATH_REPO,
        "source_commit": commit,
        "source_sha256": {
            "overview.tex": _sha256_text(ov_text),
            "CONTENTS.md": _sha256_text(ct_text),
            "lean/formalization.yaml": _sha256_text(fy_text),
        },
        "total_families": len(compiled),
        "total_lean_formalized_families": sum(1 for r in compiled if r["lean_formalized"]),
        "total_lean_declarations_catalogued": len(lean_cat["declarations"]),
        "disciplines": dict(sorted(disc_counts.items())),
        "splits": {
            "families_all": _split_counts(compiled),
            "core_60_synthesis": _split_counts(core_60),
            "repair_tasks": _split_counts(repair_tasks),
        },
        "artifacts": {
            "families_all.jsonl": {"count": len(compiled), "sha256": _sha256_bytes(all_bytes)},
            "core_60_synthesis.jsonl": {"count": len(core_60), "sha256": _sha256_bytes(core_bytes)},
            "repair_tasks.jsonl": {"count": len(repair_tasks), "sha256": _sha256_bytes(repair_bytes)},
        },
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile pinned openai/math into Model Factory benchmark JSONL splits")
    parser.add_argument(
        "--output",
        default="environments/m2m_openai_math/m2m_openai_math/data",
        help="Destination directory for compiled JSONL & manifest",
    )
    parser.add_argument("--commit", default=OPENAI_MATH_COMMIT, help="Pinned commit SHA of openai/math")
    args = parser.parse_args()
    manifest = compile_benchmark(Path(args.output), commit=args.commit)
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
