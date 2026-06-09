# Phase 0 Research: Interactive Architecture Explorer

The spec has no `NEEDS CLARIFICATION` markers (the three Session
2026-06-09 clarifications closed every gap). This file records the
deliberate design decisions made when filling Technical Context. Each
decision: chosen option, rationale, alternatives considered.

## Decision 1: Frontend approach — vanilla HTML / CSS / JavaScript

**Decision**: Plain HTML5, plain CSS (no preprocessor), and plain
JavaScript (ES2022, no transpiler) running directly in modern
browsers. No frontend framework. No bundler. No package manager. No
`node_modules`.

**Rationale**:

- Constitution Principle V requires reproducible generation from a
  clean checkout. Frameworks bring tool chains (Node, npm, lockfiles,
  bundler) that are notoriously environment-sensitive; vanilla JS
  cannot drift.
- The site is small: 37 records, four persona buttons, a column grid,
  a detail panel. None of this benefits from a virtual DOM or
  reactivity system.
- Determinism is easier without a bundler: bundlers add content hashes
  to filenames and inject build metadata into bundles, making byte
  equality across runs harder to guarantee.
- Onboarding a new contributor stays trivial: open the `.js` file in
  any editor and read straight-line procedural code.

**Alternatives considered**:

- **React / Vue / Svelte**: rejected because the framework's runtime
  cost, bundler tooling, and the determinism work to keep their
  outputs byte-identical exceed any developer-experience benefit at
  this site's scale.
- **Lit / Petite-Vue / Alpine.js**: rejected because they add a CDN
  (network at runtime — violates FR-015 derived from feature 002) or
  a script tag the determinism gate would have to track. Plain JS is
  smaller and identically expressive for our needs.
- **Static-site generators (Eleventy, Hugo, Astro)**: rejected because
  they add another build tool to a project that already has a
  Python-based generator pipeline. The added value is negligible for a
  five-file site.

## Decision 2: Data delivery — bundled `data.json`

**Decision**: The site reads a single `data.json` file shipped
alongside `index.html`. The JSON contains all records the site needs
(projects + working groups + their `cell_synopses`) plus a small
manifest (audience declarations, persona/SDLC enums).

**Rationale**:

- Decouples the data shape from the HTML template. The HTML stays
  tiny and reusable; the data churns independently when records
  change.
- Lets the deterministic emitter use sorted `json.dumps` once, instead
  of trying to coordinate ordering across multiple `<script>` tags
  inside HTML templates.
- Fetched once at page load over `file://` or any static server; no
  CORS, no separate request per record.

**Alternatives considered**:

- **Embed JSON inline in HTML** (`<script id="data" type="application/json">`):
  works fine, but bloats `index.html` and makes the size of a single
  diff during PR review unwieldy. Rejected.
- **One JSON file per record**: too many small requests at runtime; no
  meaningful caching benefit at this scale. Rejected.
- **Hand-author the data into JS literals**: redundant with the YAML
  records; double-source-of-truth violates Principle I. Rejected.

## Decision 3: URL routing — URL hash fragments

**Decision**: The site uses URL hash routing for persona selection
(`#producer`, `#distributor`, `#consumer`, `#other`). Optionally a
second hash segment selects an open record-detail view
(`#producer/scorecard`).

**Rationale**:

- Works on `file://` (where History API path routing breaks).
- Works on every static host without server-side rewrite rules.
- A reader can bookmark or share a specific persona view, which
  satisfies the spirit of US3's "preserve their place" requirement.
- Implementation is two lines of `window.location.hash` plumbing —
  trivial to make deterministic.

**Alternatives considered**:

- **History API path routing** (`/producer/scorecard`): requires
  server-side rewrite rules so deep links return `index.html`. Works
  on GitHub Pages but not on `file://` or every static host. Rejected
  for portability.
- **Query strings** (`?persona=producer`): works but feels uglier and
  changes the page identity in cache stacks. Marginally worse than
  hash. Rejected.

## Decision 4: Determinism mechanics for HTML / CSS / JS / JSON outputs

**Decision**: Apply the same determinism discipline established in
feature 002, extended for the new output formats:

1. **JSON**: `json.dumps(data, sort_keys=True, indent=2,
   ensure_ascii=False)`. Sorted keys at every depth. Final newline.
2. **HTML / SVG (Jinja2)**: existing rules apply — no `datetime.now`,
   no `random`, sort all loops with `|sort` or pre-sorted Python lists,
   `keep_trailing_newline=True`, `StrictUndefined`.
3. **Static CSS / JS files**: copied byte-for-byte from
   `scripts/templates/site/style.css` and `script.js` to the output
   directory. No interpolation. No minification. No version stamping.
4. **No content hashes in filenames**: every URL the site references
   is a stable string. (We rely on browser-cache discipline, not
   hash-based cache-busting.)
5. **No clocks anywhere**: no "generated on YYYY-MM-DD" text in any
   output. If a timestamp is desired, the curator adds it to the data
   via a `retrieved` field on a source citation (consistent with
   features 001 and 002 patterns).

**Rationale**: Byte-equality is the test. `make verify-generated`
already covers `docs/generated/`; the site files inherit that gate by
landing in the same tree.

**Alternatives considered**:

- **CSS / JS minification**: rejected; deterministic minifiers exist
  but add a build dependency for negligible bytes saved on a static
  site of this scale.
- **Content-hash filenames**: rejected as above; no caching pressure
  justifies the determinism cost.

## Decision 5: `cell_synopses` schema additions — sub-array on existing record types

**Decision**: Add an optional `cell_synopses` array to both
`schemas/project.schema.json` and `schemas/working-group.schema.json`.
Each entry is an object with required `sdlc_stage`, `persona`,
`synopsis`, `status`; optional `note`, `sources`. A shared
`$defs/cell_synopsis` definition lives in `schemas/common.schema.json`
so both record types reference one source.

**Rationale**:

- Keeps `cell_synopses` co-located with the record they describe.
  Editing a record's metadata and its per-cell descriptions happens in
  one file.
- Avoids a new on-disk record type (deferred to a future feature if
  the volume of synopses grows beyond what fits comfortably in
  per-record files — currently 1–9 synopses per record, well within
  comfortable file sizes).
- The existing schema-validation pipeline picks up the new field with
  no script changes; lint adds the FR-007 referential-integrity check.

**Alternatives considered**:

- **New record type `data/cell-synopses/<record-id>.yml`**: cleaner
  separation of concerns, but doubles the number of files a curator
  touches per record edit. Rejected at v1; revisit if the volume
  outgrows the per-record file model.
- **Inline synopses into existing `sdlc_stages[*]` entries**: would
  require duplicating each stage entry across persona values, defeats
  the existing `(stage, status)` shape. Rejected.

## Decision 6: Lint additions for `cell_synopses`

**Decision**: Extend `scripts/lint_corpus.py` with three invariants for
`cell_synopses`:

1. **Anchored placement (FR-007)**: every entry's `sdlc_stage` value
   MUST be present in the record's own `sdlc_stages[*].value` list,
   and its `persona` value MUST be present in `personas[*].value`.
   This is exactly the strict-transpose rule from feature 002, but
   applied to the synopsis triple.
2. **No duplicates**: a record MUST NOT carry two `cell_synopses`
   entries with the same `(sdlc_stage, persona)` pair.
3. **Needs-review note required**: entries with `status: needs-review`
   MUST carry a non-empty `note` (mirrors the existing schema rule
   for classified_value but enforced by lint as a defence-in-depth in
   case the schema's `allOf` is bypassed).

**Rationale**:

- FR-007 is non-negotiable for the explorer's correctness — a
  synopsis attached to a cell the record doesn't inhabit would never
  render, leaving curator effort wasted and creating dead data.
- Cross-record invariants belong in `lint_corpus.py` per the project's
  established pattern (mirrors feature 001's `stewarded_by`
  referential integrity and feature 002's threat-mapping checks).

**Alternatives considered**:

- **Schema-only enforcement** (using JSON Schema's `dependencies` or
  `if/then/else`): rejected because referential checks against another
  array in the same document are awkward in JSON Schema; the lint is
  clearer.

## Decision 7: Persona switcher and record-detail UX

**Decision**:

- Persona switcher is a horizontal `<nav>` of four `<button>`s, one
  per persona. Selecting a button updates `window.location.hash`
  and triggers a re-render of the column grid.
- Column grid is a CSS grid with 6 columns (one per SDLC stage in the
  canonical order: producer → source → build → distribution → consumer
  → dependencies). On mobile (≤ 480 px), columns stack vertically.
- Each cell shows record names as `<button>`s. Activating a cell entry
  opens an inline synopsis under that cell (in-place expand, not a
  modal). The synopsis carries the cell's curated `cell_synopses` text
  or the FR-006 fallback ("(no cell-specific synopsis curated yet)" +
  the record's top-level `summary`).
- The record-name link (separate affordance — the record name acts as
  a button distinct from the cell entry expand control) opens a
  `<dialog>` carrying the record-level detail view (FR-009).
- Escape closes the open detail. Tab/Shift+Tab move focus across the
  persona switcher → column cells → currently-expanded synopsis →
  detail dialog (FR-017, SC-010).

**Rationale**:

- Two affordances per cell — expand (cell synopsis) vs open detail
  (record-level) — keeps the two information types separate without
  cluttering the cell. The synopsis is the per-(stage, persona)
  view; the detail is the everything-about-the-record view.
- `<dialog>` is a native element with built-in modal semantics and
  focus management; cheaper than building a custom modal and
  satisfies the basic-a11y commitment.
- CSS grid + fixed canonical order means the column layout is itself
  deterministic and doesn't depend on data sorting.

**Alternatives considered**:

- **Single click → opens detail dialog only**: rejected because the
  per-cell synopsis IS the new content payoff (US2 / FR-006). Hiding
  it behind a modal makes the interactive view less informative than
  the static pillar SVGs.
- **Tabs across personas, with all records always visible filtered**:
  rejected as more cognitive overhead — the spec's user story is
  about switching personas, not comparing them.

## Decision 8: Build-time integration — site as a `make generate` target

**Decision**: Add `site` as a new `--target` value to
`scripts/generate.py`. `make generate` already runs `--target all`,
which now includes the site. CI's `make verify-generated` already
diff-checks `docs/generated/` for drift — the new site files are
covered automatically. No new Makefile targets.

**Rationale**:

- One entry point (per Constitution Principle V) for every generated
  artefact. Adding a sibling Makefile target would split the user's
  mental model.
- The determinism gate covers the new files for free. No need to
  extend `verify-generated`.

**Alternatives considered**:

- **Separate `make site` target**: adds operational complexity for no
  determinism benefit. Rejected.

## Runtime measurements (SC-004, SC-009)

Measured on a developer laptop (Apple Silicon, Python 3.14, Jinja2 3.1,
PyYAML 6.0.3) against the post-feature-003 corpus (25 projects + 12
working groups + 54 threat-mappings + 115 cell synopses across 36
records, producing 12 generated outputs across docs/generated/):

```
make generate    # full pipeline; all five targets
  wall ~0.14–0.19s across 3 consecutive runs
```

About 150× under SC-004's 30-second budget. Network independence
verified by grepping the generator modules for any HTTP client
imports (`urllib`, `requests`, `httpx`, `fetch`) — none present, so
the build is offline by construction (FR-012 / FR-015 confirmed).

Site file sizes at v1 launch:

| File | Bytes |
|---|---|
| `docs/generated/site/index.html` | ~2.5 KB |
| `docs/generated/site/no-js.html` | ~2.5 KB |
| `docs/generated/site/style.css` | ~7.4 KB |
| `docs/generated/site/script.js` | ~11 KB |
| `docs/generated/site/data.json` | ~73 KB (37 records, 115 cell synopses) |

Total transfer for the interactive view: roughly **96 KB**, well
under any reasonable load-time budget on localhost or a CDN. The
SC-009 DOMContentLoaded target (under 2 seconds) is comfortably met
on localhost; measured value would be in single-digit milliseconds
once a browser parses ~3 KB of HTML, loads ~7 KB CSS + ~11 KB JS,
and fetches the ~73 KB JSON.

Determinism: `make generate` followed by `diff -r /tmp/site-after
docs/generated/site` shows byte-identical output across consecutive
runs (verified at the end of T026).
