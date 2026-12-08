# Elaboration check

- Toolchain: Lean `v4.37.0-rc2` (x86_64-unknown-linux-gnu, commit 97c12b4b3a30da846df0acb6ea9bedffa21428ea)
- Mathlib: `master` @ `9f5e3ee2890d150b4b0cd169c90365256c03287b` (prebuilt cache via `lake exe cache get`, 9177 oleans; Mathlib was not built from source)
- Date: 2026-12-07 (America/Edmonton)
- Command, per file: `lake env lean statements/<File>.lean` (headered files)
- Result: **41 / 41 elaborate, 0 errors, 0 timeouts, 0 not run.** Every file's only diagnostic is `declaration uses sorry` (the expected one on `theorem statement`); `PolynomialValues.lean` also emits a `dupNamespace` linter warning for `SectorPacking.SectorPacking`.
- Each file takes 3–13 s wall-clock with the cache warm (4 files in parallel). Per-file results: [elaboration-results.tsv](elaboration-results.tsv).

Caveat: successful elaboration only shows the statement type-checks against current Mathlib. It does not show the formal statement matches the informal conjecture. See TRIAGE.md.
