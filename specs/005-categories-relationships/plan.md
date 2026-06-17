# Implementation Plan: Categories, Relationships, and Artifact Records

**Branch**: `005-categories-relationships` | **Date**: 2026-06-16 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/005-categories-relationships/spec.md`

## Summary

Add three additive corpus facets and surface them in the interactive
explorer:

1. **`categories: []`** — a multi-valued, fixed-enum field on every
   record kind that answers "what kind of thing is this?" (specification
   / tooling / best-practices / framework / service / data-source /
   education / governance). Mutually exclusive from the SDLC and persona
   axes — orthogonal facet, not a replacement.
2. **`relationships: []`** — typed directed edges embedded in records,
   verbs `{implements, produces, consumes, extends, superseded-by}`,
   each carrying `status`, optional `note`, and required `sources` (per
   Principle V).
3. **New record kind `artifact`** under `data/artifacts/*.yml` with its
   own JSON Schema. Artifacts are first-class corpus citizens for output
   formats that flow between projects (SLSA Provenance, SBOM, in-toto
   attestation, VEX, SARIF, OSV record). Backward compatible.

The interactive explorer gains a **category-filter chip row** alongside
the persona switcher (OR / any-of semantics per Q1) and renders artifacts
with declared `sdlc_stages` + `personas` as cell entries visually
distinguished by an "artifact" badge (per Q2). A dedicated `#artifact/<id>`
hash-route namespace serves unplaced artifacts (per Q3). Record detail
dialogs gain an **outgoing** and **incoming** relationships section
sourced from a precomputed reverse-edge index in `data.json`.

A new derived generator emits **`docs/generated/gaps.md`** listing four
structural gap categories (specs without tooling, artifacts without
producers, artifacts without consumers, tools with no modelled flow)
inferred from the relationship graph. The determinism gate extends
unchanged to cover the new outputs.

Implementation continues feature 003's choice of **vanilla
HTML/CSS/JavaScript + a small Python generator pipeline** — no
framework, no bundler, no new runtime dependencies.

## Technical Context

**Language/Version**:

- Python 3.11+ for generators + lint (same toolchain as features 001–003).
- JavaScript (ES2022, modern browsers — no transpilation) for the site
  runtime extension.
- HTML5, CSS (no preprocessor).

**Primary Dependencies**:

- `Jinja2`, `PyYAML`, `check-jsonschema` — all already pinned in
  `requirements-dev.txt`. No new dependencies.
- **No frontend framework, no bundler.** Feature 003's rejection of
  React/Vue/Svelte/Lit stands. The site continues to load only its own
  files plus the bundled `data.json`.

**Storage**: Files in the git repository. New:

- `data/artifacts/*.yml` (new directory; ≥5 records seeded per SC-002).
- `schemas/artifact.schema.json` (new runtime schema).
- `docs/generated/gaps.md` (new output).
- Existing files modified: `data/projects/*.yml` and
  `data/working-groups/*.yml` may gain optional `categories` and
  `relationships`; `schemas/{common,project,working-group}.schema.json`
  get the additive field definitions; `scripts/generators/site.py`,
  `scripts/templates/site/*` for explorer changes; `scripts/lint_corpus.py`
  for new invariants.

**Testing**: Continues the feature 001–003 pattern — the determinism
gate is the test. `make verify-generated` regenerates everything
(including `gaps.md` and the updated `data.json`) and asserts byte
equality against the committed tree. Lint gains four new invariants
(target resolution, no self-edges, no duplicate (kind, target) pairs,
no `superseded-by` cycles; `extends` cycles warn).

**Target Platform**: Same as feature 003 — modern desktop and mobile
browsers; served as static files from any HTTP server or `file://`.

**Project Type**: Data corpus + generation tooling + static site.
Extends features 001–003.

**Performance Goals**:

- `make generate` (whole pipeline) remains under 1 second on a developer
  laptop (SC-007). Current baseline ~0.14s; the new generators add
  ≤50 ms in total.
- Site DOMContentLoaded remains under 2 seconds on localhost. The new
  category filter and relationship rendering operate on already-loaded
  data — no extra network or fetches.
- Category-filter chip toggles update the matrix in under 200 ms.

**Constraints**:

- **Determinism**: same data → byte-identical generated files (FR-015).
  Relationship arrays in `data.json` sorted by `(kind, target)`; the
  precomputed incoming-relationship index sorted by `(kind, source_id)`;
  `gaps.md` sections sorted by record id.
- **No network at generation time** (Constitution Principle V).
- **Backward compatibility (SC-001)**: all 37 existing records validate
  unmodified after the schema diff lands.
- **Sourced relationships (Principle V)**: schema requires `sources`
  on every relationship (`minItems: 1`). Lint enforces this for both
  outgoing edges and category claims (`categories` itself is unsourced
  free-text within the enum; the *placement* of the record under a
  category does not require its own citation, mirroring how SDLC and
  persona placement work today).
- **a11y baseline**: category chip row uses `role="group"` +
  `aria-labelledby` mirroring the persona switcher's existing pattern;
  each chip is a `<button>` with `aria-pressed`. Relationship lists are
  semantic `<ul>` with descriptive link text.

**Scale/Scope**:

- 37 existing records + ≥5 new artifact records = ≥42 records at launch.
- ≥10 confirmed relationships at launch (SC-003), plus ~30–60 needs-review
  ones to populate the SLSA/in-toto/SBOM neighbourhood.
- 8 category enum values.
- 5 relationship verbs.
- `gaps.md` ≈ 100–300 lines.
- `data.json` grows by ~25% (relationships + incoming index + artifact
  records). Still well under 200 KB.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Machine-Readable Source of Truth | ✅ Pass | Categories, relationships, and artifact records all live in YAML under `data/`. `gaps.md` is **derived** from the relationship graph in code, never curated — preserves "no facts in templates". The site renders only what `data.json` carries. |
| II. Two-Axis Classification (NON-NEGOTIABLE) | ✅ Pass (with narrowing) | The two existing axes are untouched. Artifact records that declare `sdlc_stages` + `personas` participate in the matrix on the same terms as projects/WGs (FR-022a). The anchored-placement invariant from feature 003 (its FR-007) generalises automatically. `categories` is a third, orthogonal *facet* — not a third axis. **Narrowing of "catalogued OSSF effort"**: Principle II's "every catalogued OSSF effort MUST be classified along both axes" is read here to apply to *records that participate in the matrix* (projects, working groups, and artifact records that declare placement). Artifacts that omit placement are output **formats** — their classification flows transitively from the placed records that produce or consume them, via the FR-016 incoming-relationship index. This is a curator-side interpretation rather than a principle change; it preserves the constitution's text and intent without requiring an amendment, and it is recorded here so reviewers can quote it. If a future reviewer disputes the narrowing, the path forward is either a constitution PATCH (v1.1.1) making the exemption explicit or migrating relationship-only artifacts to mandatory placement under clarify Q2 Option C. |
| III. Schema-Validated, Versioned Data | ✅ Pass | All schema changes are additive. Title strings on the three runtime schemas bump from `(v1.1)` to `(v1.2)`. A new schema `schemas/artifact.schema.json (v1.2)` is added. Migration note (Phase 1 contracts): existing records remain valid unmodified. CI gate continues to validate every YAML against the matching schema. |
| IV. Audience-Driven Output Generation | ✅ Pass | `gaps.md` declares audiences `tac`, `governing-board`, `community` (FR-026) — the TAC backlog and the community-discovery use case both consume it, while end-users do not need the curator-side gap view. The site continues to declare all four audiences. No per-audience duplicate outputs. |
| V. Reproducible Generation & Attributable Sources | ✅ Pass | Every relationship carries `sources` (FR-004, schema-enforced). Artifact records carry `sources` (FR-011). Generation remains deterministic (sorted JSON, sorted Markdown sections, no clocks, no randomness, no network). The verify-generated gate covers all new outputs. |

No principle violations. Complexity Tracking section omitted.

## Project Structure

### Documentation (this feature)

```text
specs/005-categories-relationships/
├── plan.md                 # This file (/speckit-plan)
├── spec.md                 # Feature spec (/speckit-specify + /speckit-clarify)
├── research.md             # Phase 0 output
├── data-model.md           # Phase 1 output
├── quickstart.md           # Phase 1 output
├── contracts/              # Phase 1 output
│   ├── schemas-amendment.md             # The schema diff (project + WG + new artifact)
│   ├── artifact.schema.json             # Reference copy of the new artifact schema
│   ├── site-data.amendment.md           # Additions to data.json shape
│   └── gaps-md.contract.md              # Output shape for the gap report
├── checklists/
│   └── requirements.md     # From /speckit-specify
└── tasks.md                # Phase 2 output (/speckit-tasks)
```

### Source Code (repository root) — additions in **bold**

```text
data/
├── projects/                   # existing; records MAY gain categories + relationships
├── working-groups/             # existing; same
├── exclusions/                 # existing, unchanged
├── threat-mappings/            # existing, unchanged
└── **artifacts/**              # NEW: data/artifacts/*.yml (≥5 records at launch)

schemas/
├── common.schema.json          # existing; ADD $defs.category, $defs.relationship, $defs.relationship_kind
├── project.schema.json         # existing; ADD optional categories + relationships properties; title (v1.2)
├── working-group.schema.json   # existing; ADD same; title (v1.2)
├── **artifact.schema.json**    # NEW: full schema for the artifact record kind; title (v1.2)
├── exclusion.schema.json       # existing, unchanged
└── threat-mapping.schema.json  # existing, unchanged

scripts/
├── validate.sh                 # existing; ADD validation of data/artifacts/*.yml against artifact.schema.json
├── lint_corpus.py              # existing; ADD relationship + artifact invariants and counts in OK line
├── fetch_source_doc.py         # existing, unchanged
├── generate.py                 # existing; ADD gaps target to dispatch + 'all' target
├── generators/
│   ├── __init__.py             # existing, unchanged
│   ├── overview.py             # existing, unchanged
│   ├── tac_summary.py          # existing, unchanged
│   ├── slsa_threats.py         # existing, unchanged
│   ├── pillars.py              # existing, unchanged
│   ├── site.py                 # MODIFY: include categories, relationships (outgoing + incoming index), artifact records in data.json
│   └── **gaps.py**             # NEW: emits docs/generated/gaps.md from the relationship graph
└── templates/
    ├── overview.md.j2          # existing, unchanged
    ├── tac_summary.md.j2       # existing, unchanged
    ├── slsa_threats.svg.j2     # existing, unchanged
    ├── pillar.svg.j2           # existing, unchanged
    ├── **gaps.md.j2**          # NEW: Jinja2 template for the gap report
    └── site/                   # existing
        ├── index.html.j2       # MODIFY: add category chip row inside the existing <nav>
        ├── no-js.html.j2       # MODIFY: link to gaps.md and to category index sections
        ├── style.css           # MODIFY: chip-row styling, "artifact" badge, outgoing/incoming relationship lists
        └── script.js           # MODIFY: route parsing for #artifact/<id>; category filter state + OR logic; relationship list rendering; empty-filter result message

docs/
├── quickstart.md               # existing; ADD a brief "Edit categories and relationships" subsection
└── generated/
    ├── overview.md             # existing, unchanged content (regenerates byte-stable)
    ├── tac_summary.md          # existing, unchanged content
    ├── slsa_threats.svg        # existing, unchanged content
    ├── pillars/                # existing, unchanged content
    ├── **gaps.md**             # NEW: structural gap report
    └── site/                   # existing; MODIFIED contents (data.json grows; index.html + script.js + style.css updated)
```

**Structure Decision**: The feature lives across three coordinated
slices. (a) **Schema + data**: new `schemas/artifact.schema.json`, two
new `$defs` in `schemas/common.schema.json`, additive properties on the
two existing runtime schemas, new `data/artifacts/` directory. (b)
**Lint + generators**: `scripts/lint_corpus.py` gains four invariants
and two counts; `scripts/generators/site.py` extends the
`data.json` payload; `scripts/generators/gaps.py` is new. (c)
**Site templates**: minimal additions to `index.html.j2` (chip row),
`script.js` (route + filter + relationship rendering), `style.css`
(chip + badge + list styles). No new top-level directories besides
`data/artifacts/` and `docs/generated/gaps.md`.

## Complexity Tracking

> Constitution Check passes without violations; this section is
> intentionally empty.
