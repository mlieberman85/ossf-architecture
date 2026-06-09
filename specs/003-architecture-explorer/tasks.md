---

description: "Task list for Interactive Architecture Explorer"
---

# Tasks: Interactive Architecture Explorer

**Input**: Design documents from `/specs/003-architecture-explorer/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`,
`contracts/cell-synopses-amendment.md`,
`contracts/site-data.schema.json`, `quickstart.md` (all present)

**Tests**: The feature spec does NOT request a separate test suite.
The determinism gate (`make verify-generated`) IS the test, and is the
same gate established in feature 002. New lint invariants for
`cell_synopses` (referential integrity, no duplicates, needs-review
note) are exercised by `make validate`.

**Organization**: Tasks are grouped by user story. Phase 1 (Setup) and
Phase 2 (Foundational) deliver the schema amendments, lint extensions,
generator skeleton, and CI wiring. Phases 3–6 are the four user
stories from `spec.md` in priority order (US1 and US2 are both P1 and
together form the MVP; US3 is P2; US4 is P3). Phase 7 is polish.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User-story label (US1, US2, US3, US4) — present only in user-story phases

## Path Conventions

Repo root (`/Users/mlieberman/Projects/ossf-architecture/`):

- `data/projects/<id>.yml`, `data/working-groups/<id>.yml` — existing
  records; gain an optional `cell_synopses` array
- `schemas/{common,project,working-group}.schema.json` — amended
- `scripts/lint_corpus.py` — extended with `cell_synopses` invariants
- `scripts/generate.py` — adds the `site` target
- `scripts/generators/site.py` — NEW generator module
- `scripts/templates/site/{index.html.j2,no-js.html.j2,style.css,script.js}` — NEW templates and static assets
- `docs/generated/site/{index.html,no-js.html,style.css,script.js,data.json}` — NEW committed regenerable outputs

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create directories and verify no new dependencies are needed.

- [X] T001 Create the directory `scripts/templates/site/` with a placeholder `.gitkeep` (removed when real templates land in Phase 3); verify the existing `requirements-dev.txt` already pins `Jinja2>=3.1,<4.0` from feature 002 (no new dependency)
- [X] T002 [P] Create the directory `docs/generated/site/` with a `.gitkeep` (removed when the site files first land in Phase 3)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Amend the schemas, extend the lint, wire the site target into
the CLI, and smoke-test the toolchain on an empty corpus extension.
**No user-story work can begin until this phase is complete** — every
later task assumes the schema validates `cell_synopses` and the lint
catches anchored-placement violations.

**⚠️ CRITICAL**: User-story phases assume `make validate` exits 0 on
the corpus AFTER the schema amendments land, even before any
`cell_synopses` entries are curated (the field is optional per the
research.md Decision 5 backwards-compatibility note).

- [X] T003 Amend `schemas/common.schema.json`: add `$defs/cell_synopsis` per `specs/003-architecture-explorer/contracts/cell-synopses-amendment.md` (object with required `sdlc_stage`, `persona`, `synopsis`, `status`; optional `note`, `sources`; needs-review entries require `note` via the existing `allOf` pattern); refs to existing `$defs/sdlc_stage`, `$defs/persona`, `$defs/classification_status`, `$defs/source_citation`
- [X] T004 [P] Amend `schemas/project.schema.json`: add the optional `cell_synopses` property pointing at `common.schema.json#/$defs/cell_synopsis`; bump the `title` from `(v1)` to `(v1.1)`
- [X] T005 [P] Amend `schemas/working-group.schema.json`: add the optional `cell_synopses` property pointing at `common.schema.json#/$defs/cell_synopsis`; bump the `title` from `(v1)` to `(v1.1)`
- [X] T006 Run `make validate` and confirm exit 0 — the schema amendments are additive (optional field) so existing records pass without change
- [X] T007 Extend `scripts/lint_corpus.py` with a new `_check_cell_synopses_invariants()` function that enforces three rules per the data-model.md "Cross-record invariants": (1) **anchored placement** — every entry's `sdlc_stage` MUST appear in the record's own `sdlc_stages[*].value` and its `persona` MUST appear in `personas[*].value`; (2) **no duplicate (sdlc_stage, persona) pair within a record**; (3) **needs-review entries MUST carry a non-empty `note`**. Hook into the main lint call list alongside the existing checks; update the "OK" output line to include the `cell_synopses` count across the corpus
- [X] T008 Add `site` to the `--target` choices in `scripts/generate.py` alongside `overview`, `tac-summary`, `slsa-threats`, `pillars`, `all`; wire a try/import for `from generators import site` mirroring the existing per-target import pattern. The new target is part of `--target all`
- [X] T009 [P] Smoke-test the foundational changes: with no `cell_synopses` entries curated yet, run `make validate` (expect pass), run `python scripts/generate.py --target site` (expect a clean "site generator not yet implemented" skip — wires are in place but the module ships in Phase 3), run `make verify-generated` (expect pass — no drift in `docs/generated/`)

**Checkpoint**: Schemas + lint cover `cell_synopses`; CLI dispatches
to the not-yet-implemented site target without failing. User-story
phases can begin.

---

## Phase 3: User Story 1 — Persona switcher (Priority: P1, MVP part 1 of 2) 🎯

**Goal**: Produce `docs/generated/site/{index.html,style.css,script.js,
data.json}` that, when served locally, lets a reader click between
Producer / Distributor / Consumer / Other and see the six SDLC stage
columns repopulate with the records whose `personas` includes the
selected value. Declared audiences: all four.

**Independent Test**: Run `make generate`. Open
`docs/generated/site/index.html` (via `python -m http.server` from the
site dir or any static host). Click each persona in turn; confirm the
columns populate with the same records that appear in the
corresponding pillar SVG from feature 002 (e.g. clicking Producer
shows the same records as `docs/generated/pillars/secure-production.svg`).
`make verify-generated` exits 0.

- [X] T010 [P] [US1] Author `scripts/generators/site.py` exposing `render(records, env) -> list[Output]`: loads `projects` + `working_groups` via the shared loader; builds the runtime JSON payload (manifest, personas, sdlc_stages, records sorted by id) per `specs/003-architecture-explorer/contracts/site-data.schema.json`; renders `index.html.j2`; copies `style.css` and `script.js` verbatim from `scripts/templates/site/`; returns four `Output` entries targeting `docs/generated/site/`. JSON is emitted via `json.dumps(sort_keys=True, indent=2, ensure_ascii=False)` (research.md Decision 4). **The four persona display labels — Producer / Distributor / Consumer / Other — are hardcoded as constants in this generator and emitted into the `personas` array of `data.json`; renaming a label means editing `site.py`, not a data file.** The existing `make verify-generated` target from feature 002 already covers `docs/generated/site/` (it runs `git status --porcelain` against the full directory), so no CI workflow changes are needed (FR-014)
- [X] T011 [P] [US1] Author `scripts/templates/site/index.html.j2`: HTML5 doctype; `<head>` with `<title>OSSF Architecture Explorer</title>`, `<meta name="audiences" content="end-user community tac governing-board">`, `<link rel="stylesheet" href="style.css">`; `<body>` containing a `<header>` with title and a one-line description, a `<nav aria-label="Persona">` with four `<button>` elements (one per persona), a `<main>` with an empty `<section id="columns">` (script.js populates it), a `<noscript>` block that redirects via `<meta http-equiv="refresh">` to `no-js.html`, and `<script src="data.json" type="application/json" id="bundled-data">` followed by `<script type="module" src="script.js"></script>`. Templated values are limited to the four persona display names and the six SDLC stage labels, both pulled from the loaded data via the generator
- [X] T012 [P] [US1] Author `scripts/templates/site/style.css` (static file copied verbatim): six-column CSS grid for `#columns`; column header styling; record cell styling; persona switcher styling (horizontal `<nav>` of `<button>`s with visible focus indicators per FR-017); responsive break at `≤480px` collapsing the grid to a single column; no animations beyond instantaneous content swap; no external font loading
- [X] T013 [P] [US1] Author `scripts/templates/site/script.js` (static file copied verbatim): ES2022 module that fetches `data.json` on `DOMContentLoaded`; reads the URL hash for the current persona (default Producer); renders the six SDLC columns with records whose `personas[*].value` includes the active persona; updates `window.location.hash` on persona-button click; re-renders columns on `hashchange`. Strict-transpose membership rule per FR-002. NO cell-expand or detail-dialog logic yet (those land in Phase 4 and Phase 5)
- [X] T014 [US1] Wire the new generator into `scripts/generate.py`'s dispatch; remove the placeholder `.gitkeep` files from `scripts/templates/site/` and `docs/generated/site/`; run `python scripts/generate.py --target site`; commit the four files under `docs/generated/site/`; run `make verify-generated` and confirm exit 0
- [X] T015 [US1] Verify US1 acceptance: serve the site via `python -m http.server 8000` from `docs/generated/site/`; open in a browser; confirm the persona switcher shows four buttons (Producer / Distributor / Consumer / Other); confirm clicking each persona repopulates the six SDLC columns; confirm the rendered records for each persona match the corresponding pillar SVG from feature 002 (e.g. Producer view = Secure Production records); confirm the URL hash updates on persona click; time at least three persona switches and confirm each completes in under one second (SC-001). **Per SC-007**, pick a (stage, persona) pair (e.g., `build` × `software-producer`) and confirm you can name three OSSF records appearing in that cell within two minutes purely from the rendered view (if not, the site's information density needs revisiting — either the column layout or the cell-entry styling)

**Checkpoint**: Interactive site lands. Persona switching works. SC-001,
SC-003, SC-009, partial SC-007 met. Per-cell synopses still need
US2 to deliver the full user-visible payoff.

---

## Phase 4: User Story 2 — Per-cell synopses (Priority: P1, MVP part 2 of 2) 🎯

**Goal**: Add the `cell_synopses` data to ≥50% of (record × stage ×
persona) cells across the corpus (SC-006), and enhance `script.js`
plus `style.css` so each cell entry expands inline to show the
synopsis text (with the FR-006 fallback when no synopsis is curated
for that cell). Declared audiences: all four.

**Independent Test**: After running `make generate`, open the site
and switch to any persona. Click any record's cell entry in any
column. Confirm the displayed text either (a) matches that record's
curated `cell_synopses` entry for the (stage, persona) triple verbatim,
or (b) shows the documented "(no cell-specific synopsis curated yet)"
fallback alongside the record's top-level `summary`. Spot-check the
SLSA build × producer cell carries provenance-related text and the
SLSA source × producer cell carries Source-Track-related text per the
spec's worked example. `make validate` enforces the anchored-placement
rule (FR-007) and the no-duplicates rule. `make verify-generated`
exits 0.

- [X] T016 [US2] Enumerate the (record, sdlc_stage, persona) cells that exist by strict transpose across all 37 records (script-derived list); record the total count and the 50% target in a new `specs/003-architecture-explorer/curation-plan.md` (created here, analogous to features 001 and 002). This is the basis for the SC-006 acceptance check
- [X] T017 [P] [US2] Curate `cell_synopses` for the 3 graduated projects (best-practices-badge, sigstore, slsa). Each entry: `sdlc_stage`, `persona`, a 1–3 sentence synopsis explaining how the record applies to *that specific* cell, `status: confirmed` where the upstream docs directly support the synopsis (else `needs-review` with a note), source citations. Land all curated synopses in the existing `data/projects/<id>.yml` files
- [X] T018 [P] [US2] Curate `cell_synopses` for the 5 incubating projects (gittuf, guac, scorecard, osps-baseline, repository-service-for-tuf); same per-cell rules as T017
- [X] T019 [P] [US2] Curate `cell_synopses` for the 15 sandbox projects (bomctl, criticality-score, fuzz-introspector, gemara, minder, openbao, openssf-model-signing, openvex, oss-crs, osv-schema, package-analysis, protobom, sbomit, security-insights, zarf); same per-cell rules as T017. This is the largest curation batch
- [X] T020 [P] [US2] Curate `cell_synopses` for the 2 formation-stage projects (fuzzingbrain, secure-agentic-framework); given the lack of public docs, expect most entries to be `status: needs-review` with notes acknowledging the provisional placement
- [X] T021 [P] [US2] Curate `cell_synopses` for the 12 working-group / committee records (ai-ml-security, bear, best-practices-wg, global-cyber-policy, orbit, securing-critical-projects-wg, securing-software-repositories, security-tooling, supply-chain-integrity, tac, vulnerability-disclosures, governing-board). Each WG's per-cell synopsis describes *what that working group's work does in this cell*, not "the projects it stewards" (those carry their own synopses)
- [X] T022 [US2] Run `make validate` and confirm: (a) all curated `cell_synopses` entries pass schema validation; (b) the new anchored-placement check rejects nothing (every entry's stage and persona are in the record's own axes); (c) no duplicate (stage, persona) pairs within any record; (d) the `[lint] OK ...` line now includes the cell-synopses count
- [X] T023 [US2] Compute the curation-coverage ratio from `scripts/lint_corpus.py` (curated cell-synopses count ÷ total possible (record, stage, persona) cells); record the actual percentage in `curation-plan.md`; assert ≥50% per SC-006. If the ratio falls short, return to T017–T021 to fill gaps; if it comfortably exceeds, the surplus is welcome
- [X] T024 [P] [US2] Enhance `scripts/templates/site/script.js`: each record cell now renders TWO affordances per the research.md Decision 7 — an "expand synopsis" `<button>` (cell entry) and a "show record detail" link/button on the record name. Clicking the cell entry toggles an inline `<details>`-style panel beneath it carrying the synopsis text; clicking again collapses it. Look up the synopsis via `record.cell_synopses` matching the current `(sdlc_stage, persona)`; if absent, render the FR-006 fallback "(no cell-specific synopsis curated yet)" followed by the record's `summary`. Per FR-008, `status: needs-review` synopses render with a visually distinct style (italics + a `[needs-review]` tag) and surface the `note`
- [X] T025 [P] [US2] Update `scripts/templates/site/style.css` for the inline synopsis panel: subtle background tint to distinguish from the column body; needs-review styling (italic + amber/grey tag chip) per FR-008; the panel collapses gracefully on mobile-width viewports per FR-015 / SC-008
- [X] T026 [US2] Run `python scripts/generate.py --target site`; commit the regenerated `docs/generated/site/data.json`, `index.html`, `script.js`, `style.css`; run `make verify-generated` and confirm exit 0
- [X] T027 [US2] Verify US2 acceptance: open the site; pick the SLSA × build × Producer cell, click to expand, confirm the synopsis is about provenance generation; pick SLSA × source × Producer, expand, confirm the synopsis is about Source Track and source-forge tampering (matches the worked example in spec.md). Pick at least three cells with FR-006 fallbacks and confirm the "(no cell-specific synopsis curated yet)" indicator appears with the record-level `summary`. Pick at least three needs-review synopses and confirm the visual distinction + the note are visible per FR-008

**Checkpoint**: MVP complete. End-user / community / TAC / Governing
Board readers can switch personas and read per-cell synopses. SC-001,
SC-002, SC-003, SC-005 (partial — detail view in US3), SC-006, SC-007,
SC-009 met.

---

## Phase 5: User Story 3 — Record-level detail view (Priority: P2)

**Goal**: A reader can click any record's name (not its cell entry) to
open a native `<dialog>` carrying the record's name, aliases, upstream
status, summary, full SDLC and persona placements with `needs-review`
flags, stewarding working group display name, and clickable source
citations. Escape closes the dialog; the persona view is preserved.

**Independent Test**: Open the site. Click any record name. Confirm
the dialog opens, contains every field listed under FR-009, and that
Escape closes it; the persona selection is preserved. Source links
in the dialog are clickable and resolve to the URLs in the record's
`sources` array. `make verify-generated` exits 0.

- [X] T028 [P] [US3] Add a `<dialog>` element (initially closed) to `scripts/templates/site/index.html.j2` for the record-detail view; mark it `aria-label="Record detail"` per FR-017
- [X] T029 [P] [US3] Enhance `scripts/templates/site/script.js` to populate and `showModal()` the detail dialog on record-name click; render the record's name + aliases, upstream status, summary, full `sdlc_stages` and `personas` arrays (with needs-review markers per FR-012), stewarding WG display name (resolved via the data bundle's records list), and `sources` as clickable links; bind Escape and the dialog's close `<button>` to `close()`; the URL hash gains a second segment `#<persona>/<record-id>` when the dialog is open and clears when it closes (research.md Decision 3)
- [X] T030 [P] [US3] Update `scripts/templates/site/style.css` for the dialog: clear visual frame, scrollable body, prominent close button, mobile-width adaptation per FR-015. Native `<dialog>` already provides focus management
- [X] T031 [US3] Run `python scripts/generate.py --target site`; commit the regenerated files; run `make verify-generated` and confirm exit 0
- [X] T032 [US3] Verify US3 acceptance: open the site; click a project record's name (e.g., Scorecard); confirm the dialog shows the name, status `incubating`, summary, all axis placements with their `needs-review` markers preserved, the stewarding WG (Best Practices for Open Source Developers), and clickable links to the `sources`. Close with Escape; confirm the persona selection is preserved. Repeat with a working-group record (e.g., Supply Chain Integrity). Per FR-013, confirm a `stewarded_by: unknown` project (e.g., Gemara) shows the status explicitly rather than as blank

**Checkpoint**: SC-005 fully met. Detail view available end-to-end.

---

## Phase 6: User Story 4 — Offline-capable static build, a11y baseline, no-JS fallback (Priority: P3)

**Goal**: Verify the site builds offline, lands as static files, meets
the basic a11y baseline (FR-017, SC-010), produces the minimal-stub
no-JS fallback (FR-016), and meets the SC-008 mobile and SC-009 load-
time targets.

**Independent Test**: From a clean checkout on a network-isolated
machine (or with `unshare -n` on Linux / equivalent on macOS), run
`make generate` and confirm it succeeds. Serve the site; complete US1
+ US2 + US3 acceptance scenarios using only the keyboard (no mouse)
per SC-010. Disable JavaScript in the browser; confirm
`docs/generated/site/no-js.html` renders the minimal-stub layout
with links to the four pillar SVGs and the Markdown outputs. Load
the site on a mobile-width viewport (≤480 px); confirm every feature
is reachable per SC-008.

- [X] T033 [US4] Author `scripts/templates/site/no-js.html.j2`: minimal-stub layout per FR-016 with a header explaining JavaScript is required, then four links to `../pillars/secure-production.svg`, `../pillars/secure-distribution.svg`, `../pillars/secure-consumption.svg`, `../pillars/stewardship.svg` (relative paths from `docs/generated/site/` up to `docs/generated/pillars/`), plus links to `../overview.md` and `../tac_summary.md`. Templated values: pillar display names pulled from the loaded corpus
- [X] T034 [US4] Update `scripts/generators/site.py` to also emit `no-js.html` via the new template; the `<noscript>` block in `index.html.j2` (from T011) already redirects to it
- [X] T035 [US4] Run `python scripts/generate.py --target site`; commit `docs/generated/site/no-js.html`; run `make verify-generated`
- [X] T036 [US4] Verify FR-017 / SC-010 keyboard-only path: with mouse disabled, use Tab/Shift+Tab to move focus across the persona switcher, the cell entries, and the record-name buttons; Enter or Space activates each; Escape closes the detail dialog; confirm the visible focus indicator is present at every focused element. Repeat across all four personas
- [X] T037 [US4] Verify FR-015 / SC-008 mobile responsiveness: open the site in a browser dev-tools mobile emulation at 375 × 667 px and at 320 × 568 px; confirm the persona switcher, the SDLC sections (collapsed to a single vertical column at ≤480 px per the T012 CSS), the inline synopsis panels, and the record-detail dialog are all reachable without horizontal scrolling
- [X] T038 [US4] Verify SC-009 load-time + SC-004 generation-time: measure the wall-clock duration of `make generate` (three consecutive runs) and the browser DOMContentLoaded time on localhost. Record both in `specs/003-architecture-explorer/research.md` under a new "Runtime measurements" subsection. Confirm `make generate` <30 s and DOMContentLoaded <2 s
- [X] T039 [US4] Verify FR-015's offline-build claim: on a machine with no network access (or via `unshare -n` on Linux), `make validate` and `make generate` MUST succeed. Document the verification in the same "Runtime measurements" subsection. If offline simulation is not available locally, document the verification as deferred and link the relevant tasks for a future PR

**Checkpoint**: All four user stories acceptance-tested. SC-001
through SC-010 all met or explicitly deferred with a tracked note.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Make the explorer site discoverable through the
contributor docs and add it to the fresh-checkout walk-through.

- [X] T040 [P] Update repo-root `README.md`: add the explorer site to the "Current corpus" list (cite `docs/generated/site/index.html` as the new audience-targeted output); add a "Open the explorer" subsection under "Quick start" with the `make generate` + `python -m http.server` recipe; refresh the layout diagram to show `docs/generated/site/`
- [X] T041 [P] Update repo-root `CONTRIBUTING.md`: add a "Adding or editing a `cell_synopses` entry" section mirroring the threat-mapping section pattern from feature 002; cross-link to `specs/003-architecture-explorer/quickstart.md`
- [X] T042 [P] Update `docs/quickstart.md`: add a new "Open the explorer" subsection per `plan.md`'s docs spec; cross-link to `specs/003-architecture-explorer/quickstart.md`
- [X] T043 [P] Update the table of generated outputs in `docs/quickstart.md` to include the seven existing outputs PLUS the four new site files (`index.html`, `no-js.html`, `style.css`, `script.js`, `data.json` — actually five new files); audiences for each
- [X] T044 Walk through `specs/003-architecture-explorer/quickstart.md` end-to-end on a clean checkout: delete `.venv/`, run `pip install -r requirements-dev.txt`, `make validate`, `make generate`, `make verify-generated`, then serve and complete US1–US3 acceptance flows. Every step must work as written; fix anything that does not

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies. Start immediately.
- **Phase 2 (Foundational)**: Requires Phase 1 dirs. **Blocks every
  user-story phase** — schema + lint + CLI dispatch must exist before
  curation or template work begins.
- **Phase 3 (US1)**: Requires Phase 2 — the generator skeleton lands
  the data.json, but the cell_synopses field can be empty arrays
  until US2 curates.
- **Phase 4 (US2)**: Requires Phase 3 (the site's JSON shape needs to
  expose `cell_synopses` to the JS). Curation (T017–T021) can run in
  parallel with Phase 3's UI work in principle, but a single-curator
  reality usually sequences them.
- **Phase 5 (US3)**: Requires Phase 3 (the JS module to enhance).
  Independent of US2.
- **Phase 6 (US4)**: Requires US1 + US2 + US3 to validate keyboard nav
  across all flows; otherwise acceptance is incomplete.
- **Phase 7 (Polish)**: Requires all prior phases (the docs reference
  every output).

### User Story Dependencies

- **US1 (P1)**: Independent — produces the persona-switching MVP.
- **US2 (P1)**: Depends structurally on US1's data.json shape. The
  curation tasks (T017–T021) can happen before, during, or after US1
  technical work since they only touch `data/projects/` and
  `data/working-groups/`.
- **US3 (P2)**: Independent of US2 — the dialog reads record-level
  fields, not `cell_synopses`.
- **US4 (P3)**: Validation-only across all three prior stories.

### Within Each User Story

- US1: T010 (generator), T011 (HTML template), T012 (CSS), T013 (JS)
  all parallel; T014 wires + runs; T015 verifies.
- US2: T016 (enumerate cells) precedes T017–T021 (parallel curation
  batches); T022 (validate) and T023 (coverage compute) come after;
  T024 (JS) and T025 (CSS) are parallel; T026 wires + runs; T027
  verifies.
- US3: T028 (HTML), T029 (JS), T030 (CSS) all parallel; T031 wires +
  runs; T032 verifies.
- US4: T033 (no-js template) → T034 (wire) → T035 (run + verify);
  T036–T039 are acceptance checks.

### Parallel Opportunities

- Phase 1: T001, T002 in parallel.
- Phase 2: T004, T005 in parallel (different schema files); T006/T007
  sequential after T003; T008 sequential; T009 parallel with T007.
- Phase 3 (US1): T010, T011, T012, T013 all parallel.
- Phase 4 (US2): T017–T021 all parallel (different files); T024 + T025
  parallel.
- Phase 5 (US3): T028 + T029 + T030 all parallel.
- Phase 6 (US4): T036 + T037 + T038 + T039 all parallel.
- Phase 7: T040–T043 all parallel; T044 is the final integration walk.

---

## Parallel Example: User Story 2 curation

```bash
# After T016 enumerates the cells, the curation batches can run in parallel:
Task: "Curate cell_synopses for the 3 graduated projects in data/projects/"
Task: "Curate cell_synopses for the 5 incubating projects in data/projects/"
Task: "Curate cell_synopses for the 15 sandbox projects in data/projects/"
Task: "Curate cell_synopses for the 2 formation-stage projects"
Task: "Curate cell_synopses for the 12 working-group / committee records"
```

---

## Implementation Strategy

### MVP First (US1 + US2 only)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational (schemas, lint, generator skeleton,
   CI dispatch).
3. Complete Phase 3 (US1): persona-switching UI.
4. Complete Phase 4 (US2): curation + cell-expand UI. **Both US1 and
   US2 are P1; both are required for the MVP.**
5. **STOP and VALIDATE**: `make generate` exits 0; `make verify-generated`
   exits 0; serve the site; verify persona switching + per-cell synopses
   work end-to-end.
6. Ship the MVP — the explorer site is independently useful even
   without the record-detail dialog (US3) or the offline / a11y /
   mobile validations (US4).

### Incremental Delivery

1. Phase 1 + Phase 2 → schemas + toolchain ready.
2. Phase 3 (US1) → persona switching → first interactive output.
3. Phase 4 (US2) → per-cell synopses → MVP shipped.
4. Phase 5 (US3) → record-detail dialog → SC-005 fully met.
5. Phase 6 (US4) → offline + a11y + mobile validations → all SCs met.
6. Phase 7 → contributor docs polished.

Each phase ends with `make verify-generated` exit 0 and a tagged
checkpoint; reverting a single phase's commits restores the prior
state cleanly.

### Parallel Team Strategy

With multiple contributors:

1. One person owns Phase 1 + Phase 2 (schemas + toolchain).
2. Once Phase 2 is done:
   - Developer A: US1 (T010–T015) — generator + HTML/CSS/JS skeleton
   - Curator B: US2 curation (T016–T023) — the cell-synopses content
   - Developer C: US2 UI (T024–T027) once US1's JS module exists
   - Developer D: US3 dialog (T028–T032) — independent of US2 content
3. After all four stories ship, converge on US4 acceptance (T036–T039)
   and Phase 7 polish.

---

## Notes

- `[P]` tasks operate on different files with no incomplete-task
  dependencies.
- Story labels (`[US1]`, `[US2]`, `[US3]`, `[US4]`) trace each task
  back to its spec-defined user story.
- The acceptance gate for every phase is `make verify-generated`
  exit 0 — the determinism gate IS the test (research.md Decision 4).
- The largest curation surface is T017–T021 (writing per-cell
  synopses across all 37 records). Expect this to dominate
  implementation time, analogous to feature 002's threat-mapping
  curation (T022–T023 there).
- Avoid: hard-coding facts in templates (FR-006 / Principle I);
  reaching out of `docs/generated/site/` during generation (FR-007 in
  feature 002); fetching anything at generation or runtime (FR-015 in
  feature 002, inherited).
