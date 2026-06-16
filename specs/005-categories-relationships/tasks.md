---

description: "Task list for feature 005 — categories, relationships, and artifact records"
---

# Tasks: Categories, Relationships, and Artifact Records

**Input**: Design documents from `/specs/005-categories-relationships/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/, quickstart.md (all present)

**Tests**: Not requested. Per feature 003's established pattern, the determinism gate (`make verify-generated`) is the test. No `tests/` directory created. SC-004 is verified by a documented manual smoke test in `quickstart.md`.

**Organization**: Tasks are grouped by user story to enable independent implementation and incremental delivery. MVP = Phase 1 + Phase 2 + Phase 3 (User Story 1).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: US1, US2, or US3 — only on user story tasks (setup / foundational / polish carry no story label)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Confirm the working tree state and create the new data directory.

- [X] T001 Confirm Python venv and required packages are installed (`.venv/bin/pip install -r requirements-dev.txt`) and `python -c "import yaml, jsonschema, jinja2"` succeeds
- [X] T002 Create empty directory `data/artifacts/` and commit a placeholder `.gitkeep` if needed so the path exists before validate.sh references it
- [X] T003 [P] Confirm branch state: `git status` shows clean working tree on `005-categories-relationships`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Land the schema additions, lint invariants, and generator scaffolding that every user story depends on. All 37 existing records MUST continue to validate (SC-001).

**⚠️ CRITICAL**: No user story work begins until this phase is complete.

### Schema work

- [X] T004 [P] Add `$defs.category`, `$defs.relationship_kind`, `$defs.relationship` to `schemas/common.schema.json` per `specs/005-categories-relationships/contracts/schemas-amendment.md §1`; bump title from `(v1.1)` to `(v1.2)`
- [X] T005 [P] Add optional `categories` and `relationships` properties to `schemas/project.schema.json` per contracts §2; bump title from `(v1.1)` to `(v1.2)`
- [X] T006 [P] Add optional `categories` and `relationships` properties to `schemas/working-group.schema.json` per contracts §3; bump title from `(v1.1)` to `(v1.2)`
- [X] T007 [P] Create `schemas/artifact.schema.json` by copying from `specs/005-categories-relationships/contracts/artifact.schema.json` (already authoritative); confirm title is `(v1.2)`
- [X] T008 Update `scripts/validate.sh` to add a guarded loop validating `data/artifacts/*.yml` against `schemas/artifact.schema.json` per contracts §5
- [X] T009 Run `make validate` against the existing corpus and confirm zero changes (SC-001 sanity check before any data edits)

### Lint work

- [X] T010 [P] In `scripts/lint_corpus.py`, add `_load_artifact_records()` (or extend the existing loader) to discover `data/artifacts/*.yml` alongside projects and working-groups
- [X] T011 [P] In `scripts/lint_corpus.py`, add `_check_relationship_invariants(records)` covering: target resolution against the combined record-id set, no self-edges, no duplicate `(kind, target)`, `superseded-by` acyclicity (DFS cycle detection — fail), and `extends` cycle detection (warn)
- [X] T012 [P] In `scripts/lint_corpus.py`, add `_check_artifact_invariants(records)` covering: artifact placement both-or-neither (`sdlc_stages` and `personas` together or neither), artifact id collision against all other record kinds, FR-007 anchored-placement on artifact `cell_synopses` if present
- [X] T013 In `scripts/lint_corpus.py`, extend the OK-line summary to include artifact, relationship, and category counts per `data-model.md §5.3`; add `assert "artifact" not in PERSONA_VALUES, "reserved token collision"` static guard
- [X] T014 Run `python scripts/lint_corpus.py` against the existing corpus and confirm OK output (lint passes with the new invariants but zero relationships / categories / artifacts to check)

### Generator scaffolding

- [X] T015 In `scripts/generators/site.py`, extend `_build_payload()` to emit top-level `categories` and `relationship_kinds` arrays per `contracts/site-data.amendment.md §1` (sorted, with display strings)
- [X] T016 In `scripts/generators/site.py`, extend `_record_to_runtime()` to project `categories`, outgoing `relationships`, and to set `kind: "artifact"` on artifact records; preserve existing record sorting by `id`
- [X] T017 In `scripts/generators/site.py`, add a precompute pass that walks all records' `relationships` and builds the reverse-edge index (`incoming: [{kind, source_id, status, sources, note?}]`) per contracts §2.3, sorted by `(kind, source_id)`
- [X] T018 In `scripts/generate.py`, register a `gaps` target placeholder (function stub raising `NotImplementedError`) and add `gaps` to the `all` target list so the CLI dispatch table is in place before US3 fills it in
- [X] T019 Run `make generate && make verify-generated` and confirm the regenerated `data.json` contains the new top-level keys (with zero records using them yet) without breaking determinism

**Checkpoint**: Foundation ready. Schema, lint, and the generator's data shape are all in place. The existing corpus regenerates byte-identical except for the new top-level keys in `data.json`.

---

## Phase 3: User Story 1 - Express and explore typed relationships (Priority: P1) 🎯 MVP

**Goal**: A curator can declare `relationships:` on records (including new `artifact` records), the schema and lint validate them, and the explorer's record-detail dialog shows outgoing and incoming edges for any record that participates in any edge.

**Independent Test**: A reader opens the explorer, navigates to the SLSA detail panel, and sees at least one outgoing relationship (e.g., "produces SLSA Provenance") and at least one incoming reverse edge (e.g., "consumed by GUAC"). Lint rejects unknown verbs, dangling targets, self-edges, and unsourced edges.

### Site runtime — relationships and artifact routing

- [X] T020 [US1] In `scripts/templates/site/script.js`, extend the hash-route parser per `research.md` Decision 5 — recognise `#artifact/<id>` as a dedicated namespace; recognise the four persona prefixes as before; treat any other first segment as invalid and render the explorer with no detail dialog open and the default persona (`software-producer`) active
- [X] T021 [US1] In `scripts/templates/site/script.js`, render the **Outgoing relationships** section in the record detail dialog from `record.relationships`, using `relationship_kinds[k].outgoing_display` for the verb and linking each target to its detail panel (`#<persona>/<id>` or `#artifact/<id>` per the target's placement)
- [X] T022 [US1] In `scripts/templates/site/script.js`, render the **Incoming relationships** section in the record detail dialog from `record.incoming`, using `relationship_kinds[k].incoming_display`; omit the whole section when `record.incoming` is empty/absent
- [X] T023 [US1] In `scripts/templates/site/script.js`, ensure clicking a relationship link inside an open dialog routes to the target's panel (dialog content swap + hash update + focus management)
- [X] T024 [P] [US1] In `scripts/templates/site/style.css`, add styles for `.relationships-section`, `.relationships-list`, `.relationship-entry`, and an `.artifact-badge` per `research.md` Decision 7 (italic name + small uppercase badge with `--artifact-accent` muted purple variable); add a visual cue for `needs-review` relationship entries mirroring the existing `needs-review` cell styling
- [X] T025 [US1] In `scripts/generators/site.py`, render artifact records in the matrix grid when both `sdlc_stages` and `personas` are declared (FR-022a) — emit them in the same per-cell list as projects/WGs but with `kind: "artifact"` flowing through so the JS renders the badge; matrix entries continue to sort by `id`

### Seed data — artifact records

- [X] T026 [P] [US1] Create `data/artifacts/slsa-provenance.yml` per the example in `data-model.md §8.1` — placed at `(build, software-producer)`, status `needs-review`, sources cite SLSA spec
- [X] T027 [P] [US1] Create `data/artifacts/in-toto-attestation.yml` per `data-model.md §8.3` — relationship-only (no `sdlc_stages`/`personas`), `categories: [specification]`
- [X] T028 [P] [US1] Create `data/artifacts/sbom.yml` — placed at `(distribution, software-distributor)` and `(consumer, software-consumer)`, status `needs-review`, sources cite the umbrella SBOM spec
- [X] T029 [P] [US1] Create `data/artifacts/vex.yml` — placed at `(consumer, software-consumer)`, status `needs-review`, sources cite the VEX spec
- [X] T030 [P] [US1] Create `data/artifacts/sarif.yml` — placed at `(source, software-producer)`, status `needs-review`, sources cite the OASIS SARIF spec
- [X] T031 [P] [US1] Create `data/artifacts/osv-record.yml` — `name: "OSV Record (vulnerability record format)"` with a summary that explicitly contrasts with the existing `data/projects/osv-schema.yml` project record (artifact = the record format produced/consumed by tooling; project = the schema-authoring effort). Placed at `(dependencies, software-consumer)`, status `needs-review`, sources cite the OSV schema. Include `relationships: [{kind: extends, target: osv-schema, status: confirmed, sources: [...]}]` so the artifact ↔ project linkage is modelled (also contributes one confirmed edge toward SC-003).

### Seed data — new project records needed for the worked example

- [X] T032 [P] [US1] If not already present, create `data/projects/slsa-github-generator.yml` — minimal record with `id`, `name`, `summary`, `sources`, `sdlc_stages: [build]`, `personas: [software-producer]`, `upstream_status`, `stewarded_by` — all classifications `needs-review`
- [X] T033 [P] [US1] If not already present, create `data/projects/slsa-verifier.yml` — minimal record analogous to T032, `sdlc_stages: [build, distribution]`, `personas: [software-producer, software-consumer]`, all `needs-review`
- [X] T033a [P] [US1] Create `data/projects/in-toto.yml` — minimal record with `id`, `name: in-toto`, `summary`, `sources` citing the in-toto specification, `sdlc_stages: [build]`, `personas: [software-producer]`, `upstream_status`, `stewarded_by`. All classifications `needs-review`. Required so the in-toto-attestation artifact (T027) has a producer (unblocks T035 and keeps SC-003 reachable).

### Seed data — relationships (≥10 confirmed; the rest needs-review)

- [X] T034 [US1] Add `relationships: [produces slsa-provenance (confirmed)]` to `data/projects/slsa.yml`; cite SLSA provenance spec; depends on T026
- [X] T035 [US1] Add `relationships: [produces in-toto-attestation (confirmed)]` to `data/projects/in-toto.yml`; cite in-toto attestation framework; depends on T027 and T033a
- [X] T036 [US1] Add `relationships: [implements slsa (confirmed), produces slsa-provenance (confirmed)]` to `data/projects/slsa-github-generator.yml`; depends on T032
- [X] T037 [US1] Add `relationships: [implements slsa (confirmed), consumes slsa-provenance (confirmed)]` to `data/projects/slsa-verifier.yml`; depends on T033
- [X] T038 [US1] Add `relationships: [consumes slsa-provenance (confirmed), consumes sbom (confirmed)]` to `data/projects/guac.yml`; depends on T026, T028
- [X] T039 [US1] Add `relationships: [produces sarif (confirmed)]` to `data/projects/scorecard.yml`; depends on T030
- [X] T040 [US1] Add `relationships: [consumes osv-record (needs-review)]` to a dependency-aware project record that already exists in the corpus (e.g., the existing `data/projects/osv-schema.yml` is a candidate as the schema's reference implementation, or any other project that genuinely consumes OSV records). If no existing record fits, intentionally leave the consumer side empty so `osv-record` surfaces in `gaps.md` under "Artifacts with producers but no consumers" — that's a *correct* gap, not a task failure. Depends on T031.

### Validation, generation, and smoke test

- [X] T041 [US1] Run `make validate && python scripts/lint_corpus.py` and confirm the new artifact records validate, the relationships pass all four invariants, and the OK-line shows updated counts (≥6 artifacts, ≥10 relationships)
- [X] T042 [US1] Run `make generate && make verify-generated` and confirm `docs/generated/site/data.json` carries the new categories/relationships/incoming/artifact-records payload byte-stably
- [X] T043 [US1] Manual smoke test of SC-004 per `quickstart.md §"Smoke test"` — open `docs/generated/site/index.html`, navigate to SLSA, confirm at least one outgoing + one incoming edge render; click the SLSA Provenance link and confirm the artifact detail panel opens

**Checkpoint**: User Story 1 is functional and demoable. The explorer answers "who produces SLSA Provenance? who consumes it?" without categories or gap reporting.

---

## Phase 4: User Story 2 - Categorize records and filter by category (Priority: P2)

**Goal**: Records carry `categories: []`; the explorer renders a chip row alongside the persona switcher; selecting chips narrows the matrix using OR / any-of semantics; the persona switcher and category filter compose orthogonally.

**Independent Test**: A reader clicks the `specification` chip and sees the matrix narrow to SLSA, Gemara, and any seeded artifact specs while every other record is hidden. Clearing the chip restores the full view.

### Site runtime — category filter

- [ ] T044 [US2] In `scripts/templates/site/index.html.j2`, render a `<nav aria-label="Category filter">` containing a `role="group"` `<div>` with one `<button class="category-button" data-category="{{ c.value }}" aria-pressed="false">{{ c.display }}</button>` per category enum value (iterate the new top-level `categories` list emitted by site.py); add the "All" reset chip first
- [ ] T045 [US2] In `scripts/templates/site/script.js`, manage `activeCategories` state (initialized empty) and wire each chip's click to toggle membership + update `aria-pressed`; the "All" chip clears the set
- [ ] T046 [US2] In `scripts/templates/site/script.js`, extend the per-cell record-list rendering so that when `activeCategories.size > 0`, a record renders only if `record.categories` intersects `activeCategories` (OR / any-of per FR-019); records with no `categories` field are hidden when any chip is active
- [ ] T047 [US2] In `scripts/templates/site/script.js`, render an empty-state `<p class="empty-state">No records match the current filter. Toggle a chip to see more.</p>` in the matrix area when every visible cell is empty under the active persona + categories combination per `research.md` Decision 6
- [ ] T048 [P] [US2] In `scripts/templates/site/style.css`, add styles for `.category-button`, `.category-button[aria-pressed="true"]`, the chip row container, and `.empty-state`; ensure focus-visible outlines mirror the persona switcher
- [ ] T049 [US2] In `scripts/templates/site/no-js.html.j2`, add a category index section linking to a static per-category listing of records (one bullet per category, grouped); update the existing artifact link list to include the new `gaps.md` once US3 lands (cross-referenced in T058)

### Seed data — categorize the 43+ records

- [ ] T050 [P] [US2] Add `categories` to every project record under `data/projects/*.yml` per `research.md` Decision 3 — at least 80% of additions land as `needs-review` overall (SC-008). Most records get a single category; SLSA gets `[specification, best-practices]`, GUAC gets `[tooling]`, OpenSSF Best Practices Badge gets `[best-practices]`, OSV gets `[data-source]`, etc.
- [ ] T051 [P] [US2] Add `categories` to every working-group record under `data/working-groups/*.yml`; most are `[governance]` (TAC, Governing Board, BEAR, Global Cyber Policy WG) or `[education]` (Education WG, Marketing WG if present); choose conservatively and use `needs-review` (SC-008)
- [ ] T052 [P] [US2] Add `categories` to every artifact record under `data/artifacts/*.yml` — all six seeded artifacts get `[specification]` at minimum; SBOM may additionally carry `[data-source]` if appropriate

### Validation, generation, and smoke test

- [ ] T053 [US2] Run `make validate && python scripts/lint_corpus.py` and confirm category counts in the OK line approximately equal "≥80% needs-review" per SC-008 (eyeball check: most additions are `needs-review`; ≤20% `confirmed`)
- [ ] T054 [US2] Run `make generate && make verify-generated` and confirm `data.json` carries the new categories on records and the new top-level `categories` list
- [ ] T055 [US2] Manual smoke test — open the explorer, click `specification`, confirm matrix narrows to specs; click `best-practices`; confirm SLSA stays visible (it has both); click "All" to clear; confirm full view restored

**Checkpoint**: User Stories 1 AND 2 are both functional and independently demoable.

---

## Phase 5: User Story 3 - Surface structural gaps (Priority: P3)

**Goal**: Running `make generate` emits `docs/generated/gaps.md` with four fixed sections listing specifications without tooling, artifacts without producers/consumers, and tools with no modelled flow.

**Independent Test**: After US1+US2 ship, `make generate` produces `gaps.md` listing at least 3 distinct structural gaps drawn from real corpus data (SC-005).

- [X] T056 [P] [US3] Capture the T035, T040, and any other deferred relationship additions as follow-up bullets in `gaps.md`'s expected output — these intentionally surface as gaps if the parent record doesn't exist; document the assumption inside `data-model.md` if discovered to be wrong
- [X] T057 [US3] Create `scripts/generators/gaps.py` implementing four gap detectors per `data-model.md §7` and `contracts/gaps-md.contract.md`: specs-without-tooling, artifacts-with-producers-no-consumers, artifacts-with-consumers-no-producers, tools-with-no-flow; emit byte-stable Markdown via Jinja2; declare audiences `tac, governing-board, community` in the file header
- [X] T058 [US3] Create `scripts/templates/gaps.md.j2` rendering the four sections in fixed order with the entry templates from `contracts/gaps-md.contract.md`; sections with zero entries render `_No gaps detected._`
- [X] T059 [US3] In `scripts/generate.py`, replace the `gaps` target stub (from T018) with the real `gaps.py` dispatcher
- [X] T060 [US3] Update `scripts/templates/site/index.html.j2` footer to add a `gaps.md` link alongside the existing overview / tac_summary links
- [X] T061 [US3] Update `scripts/templates/site/no-js.html.j2` to add `gaps.md` to its document list (cross-references T049)
- [X] T062 [US3] Run `make generate && make verify-generated` and confirm `docs/generated/gaps.md` exists, contains the four required headings, and lists at least 3 distinct gaps total (SC-005)

**Checkpoint**: All three user stories functional; gaps.md is a usable curator + TAC worklist.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Documentation, performance check, full regeneration, and final validation across all three stories.

- [ ] T063 [P] Update `docs/quickstart.md` with a brief "Editing categories and relationships" subsection pointing at `specs/005-categories-relationships/quickstart.md` for the full curator workflow
- [ ] T064 [P] Update `README.md` (if it exists) or add a short note under `docs/` describing the new artifact + relationship facets at a glance for first-time visitors
- [ ] T065 Run `time make generate` and confirm the whole pipeline still completes in under 1 second on a developer laptop (SC-007)
- [ ] T066 Run `make validate && python scripts/lint_corpus.py && make generate && make verify-generated` end-to-end and confirm all four steps succeed with zero drift
- [ ] T067 Final manual smoke test — two parts: (a) **JS-enabled**: re-run the SC-004 walkthrough from `quickstart.md`, confirm the SLSA panel shows outgoing + incoming edges, the artifact detail panel routes via `#artifact/<id>`, the category chip row filters correctly, and `gaps.md` opens from the explorer footer; (b) **no-JS** (SC-006): open `docs/generated/site/no-js.html` with scripting disabled in the browser, confirm the four pillar SVG links resolve, the `gaps.md` link works, the new per-category index section renders with records grouped under categories, and the overview / tac-summary links still resolve
- [ ] T068 Audit lint OK-line counts and confirm: ≥42 records (37 + ≥5 new), ≥6 artifacts, ≥10 confirmed relationships, ≥80% needs-review across the new classifications (SC-008)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup; BLOCKS all user stories. T004–T007 parallelizable; T008–T009 sequential after schemas land; T010–T013 parallelizable across lint functions but all gated by T015 which extends the generator
- **User Story 1 (Phase 3)**: Depends on Foundational. Within US1: T020–T024 (site runtime) can land in parallel with T026–T033 (seed artifacts + projects); T034–T040 (add relationships) depend on the seed records existing; T041–T043 (validate/generate/smoke) are sequential at the end
- **User Story 2 (Phase 4)**: Depends on Foundational; runs **after US1** in practice (the chip row needs categories on records to be meaningful, and most curation work in T050–T052 is easier once US1's seed records exist). Could theoretically run in parallel by a different developer touching different files
- **User Story 3 (Phase 5)**: Depends on US1 (needs relationships) and US2 (needs categories to identify specs and tools). Must run last
- **Polish (Phase 6)**: Depends on all user stories complete

### User Story Dependencies

- **US1 (P1)**: Independent of US2 and US3. Can ship alone as MVP.
- **US2 (P2)**: Independent of US3, but the curation tasks (T050–T052) benefit from US1's seed records existing first.
- **US3 (P3)**: Hard dependency on both US1 (relationships) and US2 (categories). Cannot meaningfully ship without them.

### Parallel Opportunities

- T004–T007 (four independent schema files)
- T010–T012 (three independent lint functions in the same file — coordinate via small commits)
- T026–T031 (six independent artifact YAML files)
- T032–T033 (two independent project YAML files)
- T050–T052 (curation across many files, organised by record kind)

---

## Parallel Example: Phase 2 (Foundational)

```bash
# Schema files — four independent edits, all [P]:
Task: "Edit schemas/common.schema.json — add $defs.category, $defs.relationship_kind, $defs.relationship"
Task: "Edit schemas/project.schema.json — add optional categories + relationships"
Task: "Edit schemas/working-group.schema.json — add optional categories + relationships"
Task: "Create schemas/artifact.schema.json — copy from contracts/"

# Lint functions — three new private functions in the same file, sequence as small commits:
Task: "Add _check_relationship_invariants() to scripts/lint_corpus.py"
Task: "Add _check_artifact_invariants() to scripts/lint_corpus.py"
```

## Parallel Example: Phase 3 (User Story 1) — seed records

```bash
# Six independent artifact YAML files, all [P]:
Task: "Create data/artifacts/slsa-provenance.yml"
Task: "Create data/artifacts/in-toto-attestation.yml"
Task: "Create data/artifacts/sbom.yml"
Task: "Create data/artifacts/vex.yml"
Task: "Create data/artifacts/sarif.yml"
Task: "Create data/artifacts/osv-record.yml"

# Two independent project YAML files, all [P]:
Task: "Create data/projects/slsa-github-generator.yml"
Task: "Create data/projects/slsa-verifier.yml"
```

---

## Implementation Strategy

### MVP First (User Story 1 only)

1. Complete Phase 1: Setup (T001–T003)
2. Complete Phase 2: Foundational (T004–T019) — schema + lint + generator scaffolding
3. Complete Phase 3: User Story 1 (T020–T043) — relationships + artifacts + detail-dialog rendering + seed data + smoke test
4. **STOP and VALIDATE**: SC-004 smoke test confirms the SLSA detail panel shows outgoing + incoming edges
5. Ship as a usable increment — readers can now answer "what produces / consumes / implements / extends X?"

### Incremental delivery

1. MVP (above) → demo / merge
2. Add US2 (T044–T055) — category filter + curate categories → demo / merge
3. Add US3 (T056–T062) — `gaps.md` derived report → demo / merge
4. Polish (T063–T068) — docs, perf check, final validation

Each story adds value without breaking the previous. The determinism gate ensures every merge regenerates byte-identical outputs from the new data.

### Notes on tests

This feature follows the feature 001–003 convention: **no `tests/` directory**. The test surface is:

- JSON Schema validation (`make validate`) — catches malformed records
- `scripts/lint_corpus.py` — catches cross-record invariant violations
- `make verify-generated` — catches non-determinism and stale snapshots
- Manual smoke test in `quickstart.md` — covers SC-004

If a future feature introduces logic that is hard to express as data invariants, add a `tests/` directory then. For 005 the gate-as-test approach is sufficient.

---

## Notes

- [P] tasks operate on different files with no incomplete dependencies
- Every task references concrete file paths so an implementer can start without context-switching to other docs
- Commit after each task or logical task group; do not batch big multi-task commits, to keep the determinism gate's diff scope tight
- The Phase 5 `gaps.md` generation will fail until US1 and US2 have populated enough of the relationship graph — that's intentional, not a bug; US3's task list runs last
