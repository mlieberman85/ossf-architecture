# Implementation Plan: Interactive Architecture Explorer

**Branch**: `003-architecture-explorer` | **Date**: 2026-06-09 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/003-architecture-explorer/spec.md`

## Summary

Add a static, single-page interactive site under `docs/generated/site/`
that lets a reader switch between the four canonical personas
(Producer, Distributor, Consumer, Other), see the records relevant to
the selected persona arranged by SDLC stage, view a per-cell synopsis
explaining how each initiative addresses *that specific (stage, persona)
intersection*, and drill into a record-level detail view with sources.

Implementation is **vanilla HTML/CSS/JavaScript** — no framework, no
bundler, no build step at runtime. The generator (added to the existing
`make generate` pipeline) emits static files plus a single `data.json`
bundled alongside the HTML. Persona switching, cell-synopsis display,
and the record-detail panel are all in-page interactions implemented in
a small amount of plain JavaScript using URL-hash routing.

A new schema field — `cell_synopses` — is added to the project and
working-group schemas. Each entry anchors to a (stage, persona) cell the
record actually inhabits; lint rejects mismatches. v1 launches with
≥50% of cells curated (per the Session 2026-06-09 clarification) and a
documented fallback for the rest.

A separate **minimal-stub HTML page** serves readers without
JavaScript, pointing them at the already-generated feature-002 pillar
SVGs and Markdown outputs — no per-persona static HTML is generated.

## Technical Context

**Language/Version**:

- Python 3.11+ for the generator (same toolchain as features 001 and 002).
- JavaScript (ES2022, modern browsers — no transpilation) for the site
  runtime.
- HTML5, CSS (modern features used directly; no preprocessor).

**Primary Dependencies**:

- `Jinja2` (templating; already in `requirements-dev.txt` from feature 002)
- Existing: `check-jsonschema`, `PyYAML`
- **No frontend framework** (React/Vue/Svelte/Lit are explicitly rejected
  in research.md). No bundler. No transpiler. No CSS preprocessor.
- No new runtime JS dependencies. The site loads only its own files plus
  the bundled `data.json`.

**Storage**: Files in the git repository. New:
`docs/generated/site/` (the built site). New record sub-arrays on
existing files: `cell_synopses` on `data/projects/*.yml` and
`data/working-groups/*.yml`.

**Testing**: Continues feature 002's pattern — the determinism gate IS
the test. `make verify-generated` regenerates the site alongside the
existing Markdown and SVG outputs and asserts byte equality against the
committed tree. The lint adds new invariants for `cell_synopses`
referential integrity (FR-007).

**Target Platform**: Modern desktop and mobile browsers (Chromium,
Firefox, Safari current major versions). Served as static files from
any HTTP server or `file://`.

**Project Type**: Data corpus + generation tooling + static site.
Extends the feature-001 and feature-002 layout.

**Performance Goals**:

- `make generate` (the whole pipeline) completes in under 30 seconds
  (SC-004) on a developer laptop on the current corpus.
- Site DOMContentLoaded under 2 seconds (SC-009) on localhost.
- Persona switch updates the column population in under 1 second (SC-001).

**Constraints**:

- Determinism: same data → byte-identical generated files (FR-011).
- No network at generation time (Constitution Principle V; inherited
  from feature 002 FR-015).
- Generator writes only under `docs/generated/site/`; existing
  generators are untouched.
- HTML is explicitly allowed by this feature (feature 002's "Markdown
  + SVG only" was scope-for-that-feature; constitution does not forbid
  HTML).
- JavaScript-disabled readers MUST land on a minimal stub (FR-016,
  clarified to point at the existing pillar SVGs rather than generate
  per-persona static HTML).
- Basic a11y baseline (FR-017): semantic HTML, keyboard navigability,
  ARIA labels on the persona switcher and cell-entry buttons, visible
  focus.

**Scale/Scope**:

- 37 records (25 projects + 12 working groups) → ~100–200 curated cell
  synopses at v1 launch (≥50% of (record × stage × persona) cells).
- Generated site: ~5 files (`index.html`, `no-js.html`, `style.css`,
  `script.js`, `data.json`) totalling under 200 KB before any data
  growth.
- Single Python generator module + ~5 templates / static files.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Machine-Readable Source of Truth | ✅ Pass | `cell_synopses` lives in YAML records under `data/projects/` and `data/working-groups/`; the site renders only what's in `data.json`, which is itself derived from `data/`. No facts in templates. |
| II. Two-Axis Classification (NON-NEGOTIABLE) | ✅ Pass | Each `cell_synopses` entry anchors to a (sdlc_stage, persona) pair the record already inhabits; lint rejects mismatches (FR-007). The site IS the two-axis view, made interactive. |
| III. Schema-Validated, Versioned Data | ✅ Pass | `cell_synopses` is added by amending `schemas/project.schema.json` and `schemas/working-group.schema.json` with a shared sub-definition in `schemas/common.schema.json`. Existing CI gate covers the new field. Title strings on the runtime schemas bump from `(v1)` to `(v1.1)` to mark the additive expansion. |
| IV. Audience-Driven Output Generation | ✅ Pass | The site declares its audiences (all four canonical: end-user, community, tac, governing-board) in `index.html` `<meta>` tags. One UI serves all four audiences — the persona switcher IS the audience-routing mechanism (an end-user picks Consumer; a TAC member can sweep all four). No per-audience duplicate pages. |
| V. Reproducible Generation & Attributable Sources | ✅ Pass | Site is generated by `make generate`; deterministic by construction (sorted JSON, no clocks, no randomness); CI verifies byte-equality via `make verify-generated`; `data.json` carries source citations end-to-end from the records. No network at build or runtime. |

No principle violations. Complexity Tracking section omitted.

## Project Structure

### Documentation (this feature)

```text
specs/003-architecture-explorer/
├── plan.md                 # This file (/speckit-plan)
├── spec.md                 # Feature spec (/speckit-specify + /speckit-clarify)
├── research.md             # Phase 0 output
├── data-model.md           # Phase 1 output
├── quickstart.md           # Phase 1 output
├── contracts/              # Phase 1 output
│   ├── cell-synopses-amendment.md   # The schema additions (project + WG)
│   └── site-data.schema.json        # Shape of the bundled data.json
├── checklists/
│   └── requirements.md     # From /speckit-specify
└── tasks.md                # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root) — additions in **bold**

```text
data/
├── projects/               # existing; each record GAINS optional cell_synopses
├── working-groups/         # existing; same
├── exclusions/             # existing, unchanged
└── threat-mappings/        # existing, unchanged

schemas/
├── common.schema.json      # existing; ADD a new $defs entry for cell_synopsis
├── project.schema.json     # existing; ADD optional cell_synopses array property
├── working-group.schema.json   # existing; same
├── exclusion.schema.json   # existing, unchanged
└── threat-mapping.schema.json  # existing, unchanged

scripts/
├── validate.sh             # existing, unchanged (already validates the amended schemas)
├── lint_corpus.py          # existing; ADD cell_synopses referential-integrity check (FR-007)
├── fetch_source_doc.py     # existing, unchanged
├── generate.py             # existing; site target added to dispatch
├── generators/
│   ├── __init__.py         # existing, unchanged
│   ├── overview.py         # existing, unchanged
│   ├── tac_summary.py      # existing, unchanged
│   ├── slsa_threats.py     # existing, unchanged
│   ├── pillars.py          # existing, unchanged
│   └── **site.py**         # NEW: emits site files into docs/generated/site/
└── templates/
    ├── overview.md.j2      # existing, unchanged
    ├── tac_summary.md.j2   # existing, unchanged
    ├── slsa_threats.svg.j2 # existing, unchanged
    ├── pillar.svg.j2       # existing, unchanged
    └── **site/**           # NEW: site templates and static assets
        ├── index.html.j2       # main interactive entry, templated
        ├── no-js.html.j2       # minimal-stub fallback (FR-016), templated
        ├── style.css           # static; copied verbatim
        └── script.js           # static; copied verbatim (reads data.json)

docs/
├── quickstart.md           # existing; ADD a brief "Open the explorer" subsection
└── generated/
    ├── overview.md         # existing, unchanged
    ├── tac_summary.md      # existing, unchanged
    ├── slsa_threats.svg    # existing, unchanged
    ├── pillars/            # existing, unchanged
    └── **site/**           # NEW: built site
        ├── index.html
        ├── no-js.html
        ├── style.css
        ├── script.js
        └── data.json
```

**Structure Decision**: The site lives entirely under
`docs/generated/site/` (parallel to the existing Markdown and SVG
outputs). The generator module sits beside the existing per-output
generators with no shared runtime; it just imports the loader. Templates
and static assets are co-located under `scripts/templates/site/` —
Jinja2 for the two HTML files, plain files for CSS and JS, JSON emitted
from Python directly for byte-stable sorted output. The minimal-stub
`no-js.html` does not generate per-persona content (per the Session
2026-06-09 clarification); it points readers at the four pillar SVGs
from feature 002 and the existing Markdown outputs.

## Complexity Tracking

> Constitution Check passes without violations; this section is
> intentionally empty.
