# Implementation Plan: Audience-Driven Document and Diagram Generation

**Branch**: `002-audience-doc-generation` | **Date**: 2026-06-08 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-audience-doc-generation/spec.md`

## Summary

Add a generation layer on top of the feature-001 data corpus that emits
four audience-targeted artefacts: an end-user/community Markdown overview,
a TAC/Governing-Board Markdown summary (coverage + review debt), a single
SLSA-v1.2-aligned threats SVG (overlaying OSSF coverage onto the canonical
SLSA threat set), and four pillar SVGs (Secure Production / Distribution /
Consumption / Stewardship — a strict transpose of the persona axis).
Introduce one new data type — `data/threat-mappings/<id>.yml` — to encode
the SLSA→OSSF mitigation mapping; the rest of the corpus is read-only
input.

The generator is a single Python entry point. Output formats are Markdown
and raw SVG produced by hand-authored Jinja2 templates — no graph-layout
binaries, no fetching, no randomness, no timestamps. CI regenerates the
corpus and `git diff --exit-code`s it against the committed outputs;
non-byte-identical regen blocks merge.

## Technical Context

**Language/Version**: Python 3.11+ (the same toolchain feature 001 uses).
No new language runtime introduced.

**Primary Dependencies**:

- `Jinja2` (templating; emits both Markdown and SVG from the same engine)
- Existing: `check-jsonschema`, `PyYAML`
- No SVG generation library; SVG is produced by Jinja2 templates writing
  raw `<svg>` XML, so layout is deterministic by construction
- No Mermaid / PlantUML / Graphviz — those add binary dependencies and
  their rendering is harder to make byte-stable

**Storage**: Files in the git repository. New: `data/threat-mappings/`,
`docs/generated/`. Existing data dirs remain read-only inputs to the
generator.

**Testing**: The CI gate now has two phases. Phase 1 is the existing
`make validate` (schema + lint). Phase 2 is `make verify-generated`,
which regenerates all outputs into the working tree and runs
`git diff --exit-code -- docs/generated/`, exiting non-zero on any
difference. Determinism is the test.

**Target Platform**: Linux / macOS developer workstations and
GitHub-hosted CI. Generation runs identically on both.

**Project Type**: Data corpus + generation tooling. Extends the
feature-001 layout; not a service or library.

**Performance Goals**: Full `make generate` completes in under 30 seconds
on a developer laptop on the current corpus (25 projects + 12 working
groups + ~10 threat mappings + 7 generated outputs). Schema validation
remains sub-second.

**Constraints**:

- Generation MUST be byte-deterministic (FR-001 / SC-003): no
  `datetime.now()` in templates, no `set` iteration without sort, no
  random ids.
- Generation MUST work offline from a clean checkout (FR-015): the SLSA
  threats taxonomy is mirrored into `data/threat-mappings/`, not fetched.
- Generator MUST NOT touch files outside `docs/generated/` (FR-007).
- Every fact in any output MUST be traceable to `data/` (FR-006):
  enforced by construction (templates render only string-typed values
  pulled from loaded records); no separate lint in v1.
- Markdown and SVG only in v1 (HTML, raster exports, animations
  deferred).

**Scale/Scope**: ~10 threat-mapping records added to data; 7 generated
output files (1 overview MD, 1 TAC summary MD, 1 SLSA threats SVG, 4
pillar SVGs); ~6 Jinja2 templates; one Python entry point with four
generator submodules.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Machine-Readable Source of Truth | ✅ Pass | Threat mappings are YAML records under `data/threat-mappings/`, same pattern as existing record types. Generated outputs are downstream artefacts, not facts. |
| II. Two-Axis Classification (NON-NEGOTIABLE) | ✅ Pass | Existing project/WG records keep their axes; threat mappings introduce a *third* axis (SLSA threat code) that augments, not replaces, the two architectural axes. No project or WG record is touched. |
| III. Schema-Validated, Versioned Data | ✅ Pass | New `schemas/threat-mapping.schema.json` validates the new record type; CI runs the existing `make validate` plus the new `make verify-generated`. |
| IV. Audience-Driven Output Generation | ✅ Pass | This feature IS Principle IV. Outputs declare their canonical audience(s); no per-audience symmetric duplication (overview shared by end-user+community; TAC summary shared by tac+governing-board; diagrams shared by all four). |
| V. Reproducible Generation & Attributable Sources | ✅ Pass | Single `make generate` entry point; deterministic by construction; CI verifies byte-equality; threat mappings cite SLSA spec URLs as sources. |

No principle violations. Complexity Tracking section omitted.

## Project Structure

### Documentation (this feature)

```text
specs/002-audience-doc-generation/
├── plan.md                 # This file (/speckit-plan)
├── spec.md                 # Feature spec (/speckit-specify + /speckit-clarify)
├── research.md             # Phase 0 output
├── data-model.md           # Phase 1 output
├── quickstart.md           # Phase 1 output
├── contracts/              # Phase 1 output (new JSON Schema)
│   └── threat-mapping.schema.json
├── checklists/
│   └── requirements.md     # From /speckit-specify
└── tasks.md                # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root) — additions in **bold**

```text
data/
├── projects/               # (existing, unchanged)
├── working-groups/         # (existing, unchanged)
├── exclusions/             # (existing, unchanged)
└── **threat-mappings/**    # NEW: one record per SLSA v1.2 threat (~10)
    └── <threat-id>.yml

schemas/
├── common.schema.json      # (existing; small additions for shared defs)
├── project.schema.json     # (existing, unchanged)
├── working-group.schema.json
├── exclusion.schema.json
└── **threat-mapping.schema.json**   # NEW

scripts/
├── validate.sh             # (existing; updated to schema-check threat-mappings)
├── lint_corpus.py          # (existing; adds threat-mapping count + referential-integrity checks)
├── fetch_source_doc.py     # (existing, unchanged)
├── **generate.py**         # NEW: single CLI entry point (--target overview|tac|threats|pillars|all)
├── **generators/**         # NEW: per-output modules
│   ├── __init__.py
│   ├── overview.py
│   ├── tac_summary.py
│   ├── slsa_threats.py
│   └── pillars.py
└── **templates/**          # NEW: Jinja2 templates
    ├── overview.md.j2
    ├── tac_summary.md.j2
    ├── slsa_threats.svg.j2
    └── pillar.svg.j2       # parameterised by pillar id

docs/
├── quickstart.md           # (existing, human-authored, untouched)
└── **generated/**          # NEW: committed regenerable outputs
    ├── overview.md
    ├── tac_summary.md
    ├── slsa_threats.svg
    └── pillars/
        ├── secure-production.svg
        ├── secure-distribution.svg
        ├── secure-consumption.svg
        └── stewardship.svg

Makefile                    # Add `generate` and `verify-generated` targets
.github/workflows/validate.yml  # Append the verify-generated step
```

**Structure Decision**: Generator code lives under `scripts/`
alongside the existing validation toolchain — one tool tree, one
dependency surface. Templates are co-located with their generator
modules under `scripts/templates/` to make per-output read-paths
obvious. Committed generated outputs go under `docs/generated/` so they
are visible in PR diffs (reviewers can see what changed without running
the generator); `docs/quickstart.md` and other human-authored docs sit
beside but untouched. The new `data/threat-mappings/` directory mirrors
the existing per-record-file convention used by `data/projects/` and
`data/working-groups/`.

## Complexity Tracking

> Constitution Check passes without violations; this section is
> intentionally empty.
