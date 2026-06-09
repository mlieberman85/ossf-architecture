# Feature Specification: Interactive Architecture Explorer

**Feature Branch**: `003-architecture-explorer`

**Created**: 2026-06-09

**Status**: Draft

**Input**: User description: "I would like to make this a bit more interactive,
so the diagrams are a good start but I would like it so I could have a site
where I could switch between Producer, Distributor, Consumer, etc. Also
ideally, it should have a synopsis about the initiative or group. Also how
that group aligns to that specific box for that specific persona. e.g., SLSA
for build for producer would be around generating provenance to identify
tampering of builds. SLSA for source for producer (via the new source track)
would be focused on ensuring that code wasn't tampered with between the
developer's workstation and until it gets build (e.g., it tries to address
code being tampered with on the source forge)."

## Clarifications

### Session 2026-06-09

- Q: What v1 launch target for `cell_synopses` coverage? → A: **≥50%
  of (record × stage × persona) cells curated** at launch. The
  remainder rely on the FR-006 fallback (record-level `summary` plus a
  visible "(no cell-specific synopsis curated yet)" indicator).
  Curation continues iteratively after launch.
- Q: How thorough should the JavaScript-disabled fallback be? → A:
  **Minimal stub** — a single page that says "Enable JavaScript for
  the interactive view" and links to the already-generated static
  artefacts (the four pillar SVGs from feature 002, plus
  `docs/generated/overview.md` and `docs/generated/tac_summary.md`).
  No per-persona static HTML is generated; the four pillar SVGs
  already serve as the static per-persona view.
- Q: What accessibility commitment does the site make in v1? → A:
  **Basic a11y baseline**: semantic HTML elements; keyboard
  navigability for the persona switcher, the column cells, and the
  record-detail open/close action; descriptive ARIA labels on the
  persona switcher and on cell-entry buttons; visible focus
  indicators. WCAG 2.1 AA conformance (colour-contrast audit,
  focus-trap discipline, reduced-motion handling, screen-reader-
  tested copy) is intentionally deferred to a follow-up feature.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Switch between personas to see the architecture from each viewpoint (Priority: P1)

An OSSF newcomer, a community contributor, a TAC member, or a Governing Board
member opens the architecture explorer in a browser. The site presents the
six SDLC stages as columns. The reader picks a persona — Producer,
Distributor, Consumer, or Other (governance) — and the columns immediately
re-populate to show only the records relevant to that persona, organised by
SDLC stage. Switching to a different persona changes the picture without a
page reload.

**Why this priority**: This is the central interactive affordance the user
asked for and the entry point for everything else. Without persona switching,
the site reduces to a static list and offers no advantage over the existing
pillar SVGs.

**Independent Test**: Open the site in a browser. Verify the persona switcher
shows all four canonical personas. Click each persona in turn. Confirm that
each click changes the record list in the columns and that the new list
contains exactly the records whose `personas` array includes that persona-
axis value (matching the strict-transpose rule from constitution v1.1.0).

**Acceptance Scenarios**:

1. **Given** the corpus contains 25 project records and 12 working-group
   records, **When** the reader first loads the site, **Then** a default
   persona is selected (Producer) and the six SDLC columns are populated
   with the records that carry `software-producer` in their `personas`
   array.
2. **Given** Producer is the active persona, **When** the reader clicks
   "Distributor", **Then** the columns re-populate within one second to
   show only records whose `personas` includes `software-distributor`,
   without a full page reload.
3. **Given** a record carries multiple personas (e.g., Sigstore carries
   `software-producer`, `software-distributor`, `software-consumer`),
   **When** the reader switches between those personas, **Then** the
   record appears under each in turn.
4. **Given** the Other persona is selected, **When** the reader views the
   columns, **Then** the records shown are exactly those with `other` in
   `personas` (TAC, Governing Board, BEAR, Gemara, Global Cyber Policy,
   etc., per the strict-transpose rule).

---

### User Story 2 - See a per-cell synopsis explaining how each initiative fits its (stage, persona) box (Priority: P1)

A reader wants more than a record name in a column cell — they want to know
*how* this specific initiative addresses *this specific (SDLC stage, persona)*
intersection. For example: SLSA at `build` for `software-producer` is about
generating provenance to identify build tampering; SLSA at `source` for
`software-producer` (the new Source Track) addresses tampering between the
developer's workstation and the build (i.e., on the source forge). The
reader clicks or hovers a record's cell entry, and a short synopsis appears
explaining the initiative's role in that exact context.

**Why this priority**: This is the new content payoff the user requested.
Without per-cell synopses, the site is structurally interactive but offers no
more semantic detail than the existing pillar SVGs. The synopses are also
new data that didn't exist in features 001 and 002.

**Independent Test**: Pick any record + (stage, persona) combination that
has a curated cell synopsis. Click or hover the record's cell entry. Verify
the displayed synopsis matches the data file's `cell_synopses` entry for that
exact (record, sdlc_stage, persona) triple. Repeat for a record that has
multiple cell synopses across different (stage, persona) combinations
(e.g., SLSA across build/source/distribution); confirm each location shows
its own synopsis.

**Acceptance Scenarios**:

1. **Given** SLSA's record carries a `cell_synopses` entry for (`build`,
   `software-producer`) with text about provenance generation, **When** the
   reader selects Producer and views the `build` column, **Then** clicking
   the SLSA cell entry displays that synopsis text verbatim.
2. **Given** SLSA's record carries a separate `cell_synopses` entry for
   (`source`, `software-producer`) describing the Source Track, **When**
   the reader selects Producer and views the `source` column, **Then**
   clicking the SLSA entry there displays the source-track synopsis, not
   the build synopsis.
3. **Given** a cell synopsis is flagged `status: needs-review`, **When**
   the reader views it, **Then** the displayed synopsis carries a visible
   needs-review indicator and the curator's inference note (per FR-012
   from feature 002).
4. **Given** a record appears in a cell but has no curated `cell_synopses`
   entry for that specific (stage, persona) combination, **When** the
   reader clicks the record's cell entry, **Then** the site falls back to
   the record's top-level `summary` field plus a visible "(no
   cell-specific synopsis curated yet)" indicator rather than displaying
   nothing.

---

### User Story 3 - See a record-level summary and follow source citations (Priority: P2)

A reader who finds an interesting record in any cell wants the bigger
picture: a one-paragraph summary of the project or working group, its
upstream status, its stewarding working group (if a project), the full set
of its SDLC and persona placements, and links to authoritative upstream
sources. They click a record's name (rather than its cell entry) and a
side panel or detail view opens with this information.

**Why this priority**: This is the connective tissue between the
persona-switched view and the underlying data. It lets a reader pivot from
"I see SLSA in this cell" to "what is SLSA, where does it sit overall, and
where can I read more?" without leaving the site.

**Independent Test**: Click any record's name in any cell. Confirm the
detail view shows the record's `name`, `upstream_status`, `summary`,
complete `sdlc_stages` list (with status flags), complete `personas` list
(with status flags), stewarding working group (resolved to a display
name), and clickable links from the `sources` array.

**Acceptance Scenarios**:

1. **Given** the reader clicks the Scorecard record's name, **When** the
   detail view opens, **Then** it shows Scorecard's name, status
   `incubating`, summary, all SDLC and persona placements (including
   `needs-review` markers), stewarding WG (Best Practices WG), and at
   least three clickable source links.
2. **Given** a record has multiple aliases, **When** the detail view
   opens, **Then** the aliases are visible alongside the canonical name.
3. **Given** the reader closes the detail view, **When** they return to
   the persona-switched layout, **Then** the previously selected persona
   and stage focus are preserved.

---

### User Story 4 - Offline-capable, single-command build, hosted statically (Priority: P3)

A maintainer wants to publish the explorer at a stable URL (e.g., GitHub
Pages) and have anyone with the repository check out, build, and serve it
locally without backends or runtime configuration. The build is part of
the existing `make generate` flow; the output is plain static files
(HTML, CSS, JavaScript, JSON) ready to be served by any static host.

**Why this priority**: Reproducibility and offline buildability are
constitutional requirements (Principle V); the site has to fit them. This
story is lower priority than the content stories because it is operational
rather than visible to end users.

**Independent Test**: From a clean checkout, run `make generate`. Confirm
the output writes static files under `docs/generated/site/` (or the
designated location). Serve the directory with any static file server
(e.g., `python -m http.server`) and exercise US1–US3 in a browser. Repeat
on a machine with no network access and confirm the same.

**Acceptance Scenarios**:

1. **Given** a clean checkout, **When** `make generate` runs, **Then** the
   site files are produced under a designated output directory and the
   command exits successfully.
2. **Given** the site is served by a basic static file server with no
   backend, **When** a reader opens it, **Then** every interactive feature
   (US1–US3) works.
3. **Given** the build environment has no network access, **When**
   `make generate` runs, **Then** it still produces a working site
   (constitution Principle V; mirrors feature 002 FR-015).
4. **Given** `make verify-generated` runs after a fresh regen, **When**
   the working tree was clean, **Then** the committed site files match
   byte-for-byte.

---

### Edge Cases

- A record carries an SDLC stage value that has zero curated cell
  synopses for the current persona (e.g., AI/ML Security WG on
  `build` × `software-consumer` with no synopsis written yet): the cell
  MUST still render the record's name with the documented "(no
  cell-specific synopsis curated yet)" fallback per FR-006.
- A record carries `upstream_status: unknown` (e.g., FuzzingBrain): the
  detail view MUST display the status explicitly rather than as blank,
  consistent with FR-013 from feature 002.
- A cell synopsis carries `status: needs-review`: the synopsis MUST be
  visibly distinguished from `confirmed` synopses (italics, a needs-
  review tag, or equivalent), and the curator's inference note MUST be
  available to the reader.
- A reader navigates the site with JavaScript disabled: the site MUST
  render the minimal-stub fallback per FR-016, pointing the reader to
  the feature-002 pillar SVGs and the Markdown outputs. (Per the
  Session 2026-06-09 clarification, the site does not generate
  per-persona static HTML; the pillar SVGs already cover that ground.)
- A reader navigates using a keyboard only (no mouse): per FR-017 and
  SC-010, Tab/Shift+Tab MUST move focus across the persona switcher,
  the cell entries, and the record-detail open/close control; Enter
  or Space MUST activate the focused control; Escape MUST close the
  detail view.
- A reader opens the site on a mobile device: the persona switcher and
  column layout MUST adapt to a narrow viewport without losing access
  to any information.
- A `cell_synopses` entry references an SDLC stage or persona value not
  present in that record's own `sdlc_stages` or `personas`: the lint
  MUST reject this as a misclassification (synopses MUST anchor to
  cells the record actually inhabits).
- The corpus grows (records added, new threat-mapping records, etc.):
  the site MUST continue to build and render without code changes;
  only data changes should be required.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The site MUST display a persona switcher offering exactly
  the four canonical persona-axis values from the constitution
  (`software-producer`, `software-distributor`, `software-consumer`,
  `other`), labelled in human-readable form (Producer, Distributor,
  Consumer, Other).
- **FR-002**: Selecting a persona MUST re-populate the SDLC stage
  columns with the records whose `personas` array includes that persona,
  using the strict-transpose rule from the Session 2026-06-08
  clarification on feature 002 (no curator overrides, no keyword
  heuristics).
- **FR-003**: Persona switching MUST update the visible content without
  a full page reload and within one second on a contemporary developer
  laptop.
- **FR-004**: The site MUST display the six SDLC stage values from the
  constitution (`producer`, `source`, `build`, `distribution`,
  `consumer`, `dependencies`) as columns or sections, in the canonical
  order defined by the constitution.
- **FR-005**: A new data field — `cell_synopses` — MUST be added to the
  project and working-group record schemas. Each entry is a triple of
  `sdlc_stage`, `persona`, and `synopsis` (a short paragraph), plus the
  same `status` (`confirmed` | `needs-review`) and optional `note` and
  `sources` fields that the existing classification types use.
- **FR-006**: When a reader views a record in a (stage, persona) cell
  that has a curated `cell_synopses` entry matching that triple, the
  site MUST display the synopsis text. When the cell exists but no
  synopsis is curated yet, the site MUST display the record's top-level
  `summary` field plus a visible "(no cell-specific synopsis curated
  yet)" indicator.
- **FR-007**: Every `cell_synopses` entry's `sdlc_stage` value MUST
  match a value present in the record's own `sdlc_stages` array, and
  its `persona` value MUST match a value present in the record's own
  `personas` array. The corpus lint MUST reject violations.
- **FR-008**: A `cell_synopses` entry with `status: needs-review` MUST
  be visibly distinguished from `confirmed` entries in the rendered
  site (italics, badge, or equivalent), and the curator's inference
  note MUST be accessible to the reader.
- **FR-009**: The site MUST provide a record-level detail view
  (panel, modal, or dedicated route) exposing the record's name,
  aliases, upstream status, summary, complete `sdlc_stages` array,
  complete `personas` array, stewarding working group display name (for
  project records), and clickable links from the `sources` array.
- **FR-010**: The site MUST be served as static files (HTML, CSS,
  JavaScript, JSON or similar). No backend or runtime configuration is
  required.
- **FR-011**: The site build MUST be deterministic — the same inputs
  MUST produce byte-identical outputs across runs, consistent with
  Constitution Principle V and FR-001/FR-003 of feature 002.
- **FR-012**: The site build MUST be runnable from a clean checkout via
  the existing `make generate` (or equivalent single-command entry
  point) and MUST work offline at build time.
- **FR-013**: The site MUST gracefully handle records with
  `upstream_status: unknown` and `stewarded_by: unknown` (consistent
  with FR-013 from feature 002): display the literal status rather
  than empty or `None`.
- **FR-014**: The CI determinism gate (`make verify-generated`) MUST
  cover the site outputs alongside the existing Markdown and SVG
  artefacts, asserting byte-equality between committed site files and a
  fresh regeneration.
- **FR-015**: The site MUST be navigable on mobile-width viewports
  (≤ 480 px wide) without losing access to persona switching, cell
  synopses, or record detail views.
- **FR-016**: A reader navigating to the site with JavaScript disabled
  MUST land on a minimal stub page that (a) explains JavaScript is
  required for the interactive view and (b) links to the already-
  generated static per-persona pillar SVGs
  (`docs/generated/pillars/secure-*.svg`,
  `docs/generated/pillars/stewardship.svg`) and to
  `docs/generated/overview.md` and `docs/generated/tac_summary.md`.
  The site MUST NOT generate per-persona static HTML pages of its
  own; the existing feature-002 pillar SVGs serve as the static
  fallback.
- **FR-017**: The site MUST meet a basic accessibility baseline:
  - Semantic HTML elements (`<button>`, `<nav>`, `<main>`,
    `<dialog>` or equivalent) for every interactive surface.
  - Full keyboard navigability for the persona switcher, the column
    cell entries, and the record-detail open/close action.
  - Descriptive ARIA labels on the persona-switcher controls and on
    cell-entry buttons (so a screen reader announces the persona
    name and the record name + the (stage, persona) coordinate).
  - Visible focus indicators on every focusable element.
  WCAG 2.1 AA conformance (colour-contrast audit, focus-trap
  discipline in the detail view, reduced-motion handling, screen-
  reader-tested copy) is explicitly deferred to a follow-up feature.

### Key Entities *(include if feature involves data)*

- **CellSynopsis**: A new sub-structure on project and working-group
  records. Attributes: `sdlc_stage` (one of the constitution's six
  values), `persona` (one of the constitution's four values),
  `synopsis` (short paragraph, ≤ 500 chars), `status` (`confirmed` |
  `needs-review`), optional `note` (required when status is
  needs-review, ≤ 500 chars), optional `sources` array (re-uses the
  existing source-citation type). Anchored to a (stage, persona) cell
  the record actually inhabits.
- **PersonaView**: An in-memory rendering construct. Selecting a
  persona materialises six SDLC columns; each column contains the
  records whose `personas` includes the selected value AND whose
  `sdlc_stages` includes that column's stage value (strict transpose).
- **RecordDetail**: A composite read view exposing the union of a
  record's name, aliases, upstream status, summary, axis placements
  (with status flags), stewardship reference (resolved to a display
  name), and source citations.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A reader can switch between the four personas and see the
  matching column population update in under one second per switch.
- **SC-002**: 100% of records visible on the site trace to a record
  under `data/`; no facts appear in the site that aren't present in the
  corpus (mirrors feature 002's SC-002 / FR-006).
- **SC-003**: The CI determinism gate passes — committed site outputs
  match a fresh regeneration byte-for-byte.
- **SC-004**: Full site generation (Markdown + SVG + the new site
  files) completes in under 30 seconds on a developer laptop on the
  current corpus.
- **SC-005**: A reader can pick any record in a cell, see its per-cell
  synopsis (or the documented fallback), close the synopsis, and
  return to the persona view in under five seconds without losing
  their place.
- **SC-006**: At least 50% of (record, sdlc_stage, persona) cells that
  exist by the strict-transpose rule have a curated `cell_synopses`
  entry at site launch. The remainder use the documented fallback per
  FR-006.
- **SC-007**: A reader unfamiliar with the corpus can, within two
  minutes of opening the site, name three OSSF projects that target a
  chosen SDLC stage (e.g., `build`) for a chosen persona (e.g.,
  Consumer), purely from the persona-switched view.
- **SC-008**: A reader on a mobile-width viewport (≤ 480 px) can reach
  every piece of information available on a desktop viewport, including
  the record detail view and any cell synopsis.
- **SC-009**: The site loads (DOMContentLoaded) in under two seconds on
  a contemporary developer laptop served over localhost from a static
  file server.
- **SC-010**: A reader using a keyboard only (no mouse) can complete
  the US1, US2, and US3 acceptance scenarios — switch personas, open
  a cell synopsis, open and close a record detail view — using
  standard keyboard affordances (Tab/Shift+Tab to move focus, Enter
  or Space to activate, Escape to close the detail view).

## Assumptions

- The site is built once by `make generate` from the existing data
  corpus; no client-side data fetching beyond the bundled JSON. This
  preserves the constitutional reproducibility guarantee.
- Site outputs are checked into the repository under
  `docs/generated/site/` (or a similarly-named directory) and verified
  by `make verify-generated`. Mirrors the convention from feature 002.
- The site is a single-page application with in-page persona switching;
  a static fallback layout serves readers without JavaScript per
  FR-016.
- Persona switching uses URL-hash routing (e.g., `#producer`) so a
  reader can bookmark or share a specific persona view.
- The `cell_synopses` field is added by amending the existing
  `schemas/project.schema.json` and `schemas/working-group.schema.json`
  (and the design-time contracts under `specs/`). No new top-level
  record type is introduced.
- The synopsis curation for v1 prioritises records that already have
  confirmed axis placements; records with extensive `needs-review`
  flags carry only the per-cell synopses the curator can ground in
  upstream documentation.
- Diagrams from feature 002 (the SLSA threats SVG and the four pillar
  SVGs) remain in `docs/generated/` and `docs/generated/pillars/`; the
  site may link to them but does not replace them. Audience-routing for
  the Markdown outputs (`overview.md`, `tac_summary.md`) is unchanged.
- Hosting (GitHub Pages, internal server, etc.) is out of scope for
  this feature; v1 ships static files that any static host can serve.
- Search, full-text indexing, and saved views are explicitly out of
  scope for v1; the persona-switching UI plus the record detail view
  are sufficient for the user stories above.
- HTML output is allowed by this feature (it was deferred from v1 of
  feature 002's "Markdown + SVG only" constraint). The constraint
  carried in feature 002 expressed scope at that time; the constitution
  does not forbid HTML, and this feature explicitly broadens the
  allowable output set.
