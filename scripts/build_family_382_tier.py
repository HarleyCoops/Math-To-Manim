"""Build the `family_382` synthesis tier of `m2m-openai-math` from openai/math at 0a7d702.

Family 382 ("Arithmetic tensor geometry, periods and transcendence", added 12 December 2026)
is newer than the pinned 376-family curriculum. This script makes one synthesis task for each
of its 8 manuscripts. Every task carries the family summary and the full abstract of its
manuscript, copied from CONTENTS.md. The other tiers are not changed.

Lean status comes from `lean/docs/382.md` (the scope note), not from `lean/formalization.yaml`:
the yaml lists every family-382 folder, but the scope note says that the Comparator statements do
not cover the general tensor bounds, the adelic comparison, the monodromy theorem or the
Mumford-Tate conjecture.

Usage: python scripts/build_family_382_tier.py --openai-math PATH_TO_CLONE_AT_0a7d702
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compile_openai_math_benchmark as cob  # noqa: E402

COMMIT = "0a7d702ba75db81ba09de7600adeefcd637588c1"
OUT = Path("environments/m2m_openai_math/m2m_openai_math/data/family_382_synthesis.jsonl")

# folder stem -> (split, Lean status from lean/docs/382.md)
LEAN_YES = ("Comparator statements for this result exist in openai/math (lean/docs/382.md). "
            "The manuscript itself is an unrefereed preprint by an internal OpenAI model; say what Lean "
            "states, never that the film or the reader verified it.")
LEAN_NO = ("Unrefereed preprint by an internal OpenAI model. The Lean scope note lean/docs/382.md says the "
           "Comparator statements do not cover this paper's main result; never claim it is Lean-verified.")
PLAN = {
    "Arithmetic-tensor-geometry": ("train", False),
    "Adelic-comparison-for-tensors-and-Hodge-filtrations": ("train", False),
    "Monodromy-and-algebraic-relations-among-periods": ("train", False),
    "Schanuels-conjecture": ("train", True),
    "The-p-adic-Schanuel-conjecture": ("train", True),
    "The-conjectures-of-Leopoldt-and-Gross-Kuzmin": ("train", True),
    "The-Mumford-Tate-conjecture-for-abelian-varieties": ("val", False),
    "Algebraic-independence-of-odd-zeta-values": ("val", True),
}

# Hand-picked from each abstract and introduction: the formulas and terms a faithful scene must show.
# The automatic extractor finds no formulas here, because CONTENTS.md writes the abstracts in HTML.
CURATED = {
    "Arithmetic-tensor-geometry": (["3n/2 - o(n)", "\\log_2"],
        ["tensor", "half the perimeter", "convex hull", "shared index", "wire"]),
    "Adelic-comparison-for-tensors-and-Hodge-filtrations": (["\\lambda"],
        ["product formula", "tensor", "place", "hodge filtration", "height"]),
    "Monodromy-and-algebraic-relations-among-periods": (["\\overline{\\mathbb{Q}}"],
        ["period", "monodromy", "transcendence degree", "elliptic curve", "algebraic relation"]),
    "Schanuels-conjecture": (["e^{z_1}", "\\log\\pi", "\\pi^e"],
        ["schanuel", "algebraically independent", "linearly independent", "exponential", "transcendence degree"]),
    "The-p-adic-Schanuel-conjecture": (["\\exp_p", "\\mathbb{C}_p"],
        ["p-adic", "schanuel", "exponential", "convergence", "algebraically independent"]),
    "The-conjectures-of-Leopoldt-and-Gross-Kuzmin": (["\\log_p"],
        ["leopoldt", "gross", "p-adic logarithm", "regulator", "algebraically independent"]),
    "The-Mumford-Tate-conjecture-for-abelian-varieties": (["H^1"],
        ["mumford", "tate", "abelian variet", "period", "transcendence degree"]),
    "Algebraic-independence-of-odd-zeta-values": (["\\zeta(3)", "\\zeta(5)", "1 - t^2 - t^3"],
        ["zeta", "algebraically independent", "multiple zeta", "zagier", "basis"]),
}


def full_abstracts(contents_md: str) -> dict[str, str]:
    """Map preprint folder -> full abstract text from the CONTENTS.md table cells."""
    out: dict[str, str] = {}
    pat = re.compile(r"\[[^\]]+\]\((preprints/([^/]+)-December-11-2026)/paper\.pdf\)\s*\n\s*\n(.+?)\n\s*\n</td>", re.S)
    for m in pat.finditer(contents_md):
        text = re.sub(r"<[^>]+>", "", m.group(3))
        out[m.group(2)] = html.unescape(" ".join(text.split()))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--openai-math", required=True, type=Path)
    args = ap.parse_args()
    root = args.openai_math
    families = cob.parse_overview_tex((root / "overview.tex").read_text(encoding="utf-8"))
    fam = next(f for f in families if f["family_id"] == "382")
    abstracts = full_abstracts((root / "CONTENTS.md").read_text(encoding="utf-8"))
    rows = []
    for ms in fam["manuscripts"]:
        stem = ms["preprint_path"].split("/")[1].replace("-December-11-2026", "")
        split, lean = PLAN[stem]
        abstract = abstracts[stem]
        slug = cob._slugify(ms["title"], max_len=40)
        rows.append({
            "schema_version": cob.BENCHMARK_SCHEMA_VERSION,
            "task_id": f"openai_math.synthesis.f382.{slug}",
            "task_mode": "synthesis",
            "family_id": "382",
            "slug": f"f382_{slug}",
            "discipline": fam["discipline"],
            "title": f"{fam['title']}: {ms['title']}",
            "summary": fam["summary"],
            "primary_abstract": abstract,
            "manuscript_count": 1,
            "manuscripts": [{"title": ms["title"], "preprint_path": ms["preprint_path"],
                             "abstract": abstract, "lean_formalized": lean}],
            "lean_formalized": lean,
            "lean_preprint_paths": [ms["preprint_path"]] if lean else [],
            "lean_epistemic_status": LEAN_YES if lean else LEAN_NO,
            "required_concepts": CURATED[stem][1],
            "required_formulas": CURATED[stem][0],
            "recommended_scene_class": cob._camel_scene_name("382", ms["title"]),
            "source_repo": cob.OPENAI_MATH_REPO,
            "source_commit": COMMIT,
            "split": split,
        })
    OUT.write_text("\n".join(cob._canonical_json_line(r) for r in rows) + "\n", encoding="utf-8", newline="\n")
    for r in rows:
        print(r["split"], r["lean_formalized"], r["task_id"], len(r["primary_abstract"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
