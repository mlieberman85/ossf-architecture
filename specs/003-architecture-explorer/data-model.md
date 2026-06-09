# Phase 1 Data Model: Interactive Architecture Explorer

This document describes the new `cell_synopses` sub-structure added to
the project and working-group records, the runtime shape of the
bundled `data.json`, and the in-memory entities the generator
materialises. The on-disk schema additions are normative (validated by
JSON Schema); the runtime/in-memory entities are descriptive.

Field-name conventions: `snake_case` everywhere, including JSON keys —
keeps the on-disk YAML and runtime JSON identical and makes the JS
side trivial.

## On-disk additions: `cell_synopses` (validated by schema)

Added as an optional array to both:

- `schemas/project.schema.json` → records under `data/projects/*.yml`
- `schemas/working-group.schema.json` → records under `data/working-groups/*.yml`

The element type is shared via a new `$defs/cell_synopsis` in
`schemas/common.schema.json`. The runtime contract for the array is in
`contracts/cell-synopses-amendment.md`.

### `cell_synopsis` (object) — the element type

| Field | Type | Required | Notes |
|---|---|---|---|
| `sdlc_stage` | string (enum) | yes | One of `producer`, `source`, `build`, `distribution`, `consumer`, `dependencies`. MUST match a value present in the parent record's `sdlc_stages[*].value` array. |
| `persona` | string (enum) | yes | One of `software-producer`, `software-distributor`, `software-consumer`, `other`. MUST match a value present in the parent record's `personas[*].value` array. |
| `synopsis` | string | yes | The per-cell explanation. Max 500 chars. Plain text; the site renders verbatim as paragraph text. |
| `status` | string (enum) | yes | `confirmed` or `needs-review`. |
| `note` | string | required iff `status: needs-review` | Inference rationale. Max 500 chars. |
| `sources` | array of `source_citation` | optional | Per-synopsis citations; re-uses the existing `common.schema.json#/$defs/source_citation` type. |

### Cross-record invariants (enforced by `scripts/lint_corpus.py`)

1. **Anchored placement (FR-007)**: for every entry, `sdlc_stage` MUST
   be in `record.sdlc_stages[*].value` and `persona` MUST be in
   `record.personas[*].value`. A synopsis pointing at a cell the
   record doesn't inhabit would never render and is rejected.
2. **No duplicates within a record**: two entries with the same
   `(sdlc_stage, persona)` pair are rejected. Curators consolidate
   into a single entry.
3. **Note required for needs-review**: defence-in-depth check that
   mirrors the schema's `allOf` rule, in case the schema is bypassed.

### Example

```yaml
id: slsa
name: SLSA
upstream_status: graduated
summary: A security framework with a checklist of standards and controls to prevent tampering and improve integrity of software artifacts across any supply chain.
sdlc_stages:
  - value: build
    status: confirmed
    sources:
      - url: https://slsa.dev/
        description: SLSA's central concern is build integrity and provenance.
  - value: source
    status: confirmed
    sources:
      - url: https://slsa.dev/spec/v1.2/source-requirements
        description: SLSA v1.2 introduces a Source Track with explicit source-stage requirements.
personas:
  - value: software-producer
    status: confirmed
  - value: software-consumer
    status: confirmed
cell_synopses:
  - sdlc_stage: build
    persona: software-producer
    synopsis: >-
      Generates build provenance (intoto attestations) that producers attach to
      their build outputs, so downstream consumers can detect tampering between
      the build and the artefact they install.
    status: confirmed
    sources:
      - url: https://slsa.dev/spec/v1.2/levels
        description: Build levels L1-L3 mandate provenance generation by progressively
          hardened build platforms.
  - sdlc_stage: source
    persona: software-producer
    synopsis: >-
      Via the v1.2 Source Track, addresses tampering of code between the
      developer's workstation and the build — i.e., attacks on the source forge
      itself (force-pushed commits, replaced tags, post-review modification).
    status: confirmed
    sources:
      - url: https://slsa.dev/spec/v1.2/source-requirements
        description: Source Track levels 1-4 codify protections against source-forge
          tampering, complementing build-side provenance.
```

## Runtime contract: `docs/generated/site/data.json`

Emitted by the generator from the loaded corpus. Documented in
`contracts/site-data.schema.json`. The site reads this single file at
page load.

| Top-level key | Type | Notes |
|---|---|---|
| `manifest` | object | Generated-by, schema version, audience declarations |
| `personas` | array of objects | The four canonical persona-axis values, with display names. **The display names (Producer / Distributor / Consumer / Other) are hardcoded as constants in `scripts/generators/site.py`; they have no source in `data/`. Renaming a label is a generator edit, not a data edit.** |
| `sdlc_stages` | array of strings | The six canonical SDLC values in canonical order |
| `records` | array of `RecordRuntime` | All projects + working groups in one merged list |

### `RecordRuntime` (object) — the runtime shape of one record

| Field | Type | Notes |
|---|---|---|
| `id` | string | The record's stable `id` |
| `name` | string | Display name |
| `aliases` | array of strings | Possibly empty |
| `kind` | string | `project` or `working-group` |
| `upstream_status` | string (project only) | `sandbox` / `incubating` / `graduated` / `archived` / `unknown` |
| `type` | string (working-group only) | `working-group` / `committee` / `sig` / `other` |
| `summary` | string | Record-level summary |
| `sdlc_stages` | array of objects | Same shape as on-disk classified values (value, status, optional note + sources) |
| `personas` | array of objects | Same |
| `stewarded_by` | string (project only) | A working-group `id` or `unknown` |
| `stewarded_by_status` | string (project only) | `confirmed` or `needs-review` |
| `sources` | array of objects | Record-level source citations |
| `cell_synopses` | array of objects | Per-cell synopses (may be empty) |

The site sorts the records by `id` at runtime so its own iteration is
deterministic regardless of JSON-key ordering quirks.

## In-memory entities (generator-side, not persisted)

### `SiteBundle`

The complete payload the site emits. Produced by the site generator
from the loaded corpus.

| Field | Notes |
|---|---|
| `index_html` | Rendered Jinja2 output for `index.html` |
| `no_js_html` | Rendered Jinja2 output for `no-js.html` |
| `style_css` | Bytes of the static CSS file copied verbatim |
| `script_js` | Bytes of the static JS file copied verbatim |
| `data_json` | `json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False)` of the runtime shape above |

### `PersonaView` (runtime; JS-side)

A computed view derived in the browser from the persona selection.

| Field | Notes |
|---|---|
| `persona` | The currently selected persona-axis value |
| `columns` | Six entries, one per SDLC stage, each carrying its records (records whose `personas` includes the selected persona AND whose `sdlc_stages` includes the column's stage) |

`PersonaView` is rebuilt cheaply on every persona switch (37 records ×
6 stages = 222 cell membership checks; sub-millisecond on any modern
browser).

## What this data layer deliberately does *not* model

- **HTML output for the existing Markdown documents** (`overview.md`,
  `tac_summary.md`). They remain Markdown; the site links to them.
- **Per-pillar HTML views** generated server-side. The Session
  2026-06-09 clarification routes JavaScript-disabled readers to the
  feature-002 pillar SVGs instead.
- **Search**. Out of scope for v1 (spec Assumptions).
- **Saved/named views or user preferences**. Out of scope.
- **A separate `data/cell-synopses/` record type**. Deferred behind
  the per-record `cell_synopses` field; the data lives with the
  record it describes.
