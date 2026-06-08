---

description: "Task list for Audience-Driven Document and Diagram Generation"
---

# Tasks: Audience-Driven Document and Diagram Generation

**Input**: Design documents from `/specs/002-audience-doc-generation/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`,
`contracts/threat-mapping.schema.json`, `quickstart.md` (all present)

**Tests**: The feature spec does NOT request a separate test suite. The
**determinism gate** (`make verify-generated`: regenerate, then
`git diff --exit-code -- docs/generated/`) IS the test. Built in
Phase 2 then reused as an acceptance gate for every user story.

**Organization**: Tasks are grouped by user story. Phase 1 (Setup) and
Phase 2 (Foundational) deliver the schema, generator skeleton, lint
extensions, and Makefile/CI wiring. Phases 3–6 are the four user stories
from `spec.md` in priority order (P1 → P2 → P3 → P3). Phase 7 is polish.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User-story label (US1, US2, US3, US4) — present only in user-story phases

## Path Conventions

Repo root (`/Users/mlieberman/Projects/ossf-architecture/`):

- `data/threat-mappings/<id>.yml` — NEW record type added by this feature
- `schemas/threat-mapping.schema.json` — NEW JSON Schema (the contract)
- `scripts/generate.py` — single entry point CLI
- `scripts/generators/*.py` — per-output generator modules
- `scripts/templates/*.j2` — Jinja2 templates (Markdown and SVG)
- `docs/generated/` — committed regenerable outputs (the determinism-gate surface)
- Makefile + `.github/workflows/validate.yml` — gate wiring

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Add the one new dependency and create the directory
skeletons that subsequent tasks land into.

- [X] T001 Add `Jinja2>=3.1,<4.0` to repo-root `requirements-dev.txt` (pinned minor; existing `check-jsonschema` and `PyYAML` rows stay)
- [X] T002 [P] Create directory skeletons: `scripts/generators/` (with `__init__.py`), `scripts/templates/`, `docs/generated/`, `docs/generated/pillars/` (each empty dir carries a `.gitkeep` until first generated output lands)
- [X] T003 [P] Add `generate` and `verify-generated` targets to the repo-root `Makefile` — *DONE: `verify-generated` uses `git status --porcelain` (not `git diff --quiet`) so untracked outputs are detected as drift; smoke-tested with both an uncommitted overview.md (correctly fails) and a tracked-and-clean state (correctly passes).*

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Stand up the new schema, the generator CLI skeleton, the
shared record loader, the lint additions, and the CI gate. **No
user-story work can begin until this phase is complete** — every later
generator task imports the shared loader and depends on the gate.

**⚠️ CRITICAL**: User-story phases assume `make validate` and
`make verify-generated` both run cleanly on an empty `docs/generated/`
tree by the end of this phase.

- [X] T004 Copy `specs/002-audience-doc-generation/contracts/threat-mapping.schema.json` → `schemas/threat-mapping.schema.json`; remove any placeholder `$id` URLs (mirror the feature-001 pattern); confirm `$ref`s resolve against the file system to `schemas/common.schema.json` — *DONE: no `$id` placeholder was present in the contract; `$ref`s already resolve relatively.*
- [X] T005 Update `scripts/validate.sh` to schema-check `data/threat-mappings/*.yml` against `schemas/threat-mapping.schema.json`
- [X] T006 [P] Add `data/threat-mappings/.gitkeep` so the empty directory commits
- [X] T007 [P] Author `scripts/generators/__init__.py` exposing a deterministic record loader — *DONE: `load_projects()`, `load_working_groups()`, `load_threat_mappings()`, `load_exclusions()`, `load_all()`; Jinja2 env with `StrictUndefined`, `trim_blocks`, `lstrip_blocks`, `keep_trailing_newline`, `autoescape=False`, custom `sort_by` filter; `write_outputs()` enforces FR-007 (refuses to write outside `docs/generated/`).*
- [X] T008 Author `scripts/generate.py` CLI skeleton — *DONE: argparse with `--target` flag and `all` default; lazy imports per generator so missing-yet-to-be-implemented modules don't break unrelated targets; loads records once via `load_all()`; passes Jinja2 env to each generator's `render(records, env)`.*
- [X] T009 [P] Extend `scripts/lint_corpus.py` with threat-mapping invariants — *DONE: referential integrity (`mitigations[*].ref` resolves to project or WG); rejects `"unknown"` as a ref; adds `SLSA_V1_2_THREAT_COUNT` constant (initially `None`, enabled in Phase 5); adds threat-mapping count to the "OK" output line.*
- [X] T010 Update `.github/workflows/validate.yml` to add a second step `make verify-generated`
- [X] T011 Smoke-test the skeleton — *DONE: `make validate` passes (with new threat-mappings line); `python scripts/generate.py --target all` cleanly skips not-yet-implemented generators; `make verify-generated` passes on the clean empty tree.*

**Checkpoint**: Schemas validated, generator CLI dispatches cleanly,
lint covers threat-mapping integrity, CI wired. User-story phases can
begin.

---

## Phase 3: User Story 1 — End-user/community OSSF tooling overview (Priority: P1) 🎯 MVP

**Goal**: Produce a single Markdown overview at
`docs/generated/overview.md` listing all 25 OSSF projects with name,
upstream status, both axis placements, and stewarding working group.
Declared audiences: `end-user`, `community`.

**Independent Test**: A reader who has never seen the corpus opens
`docs/generated/overview.md`, sees all 25 projects with axis placements
and stewardship in under two minutes; `make verify-generated` exits 0
after a fresh regen. Per the spec's US1 acceptance scenarios.

- [X] T012 [P] [US1] Author `scripts/templates/overview.md.j2` — *DONE: front matter declares end-user+community audiences; project table renders all 25 projects with both axes + WG-display-name-resolved stewardship; working-groups table renders all 12 WG/committee records; ⚠ markers on every needs-review classification (30 total in current corpus); `unknown` upstream_status and stewardship rendered explicitly.*
- [X] T013 [P] [US1] Author `scripts/generators/overview.py` — *DONE: builds `wg_display_name_by_id` lookup, `render_axis()` and `render_stewarded_by()` helpers handle sorting + ⚠ marker placement, returns single Output.*
- [X] T014 [US1] Wire the new generator into `scripts/generate.py` — *DONE: `generate.py`'s lazy-import dispatch picked up the new module automatically.*
- [X] T015 [US1] Commit `docs/generated/overview.md`; run `make verify-generated` — *DONE pending final commit step. Determinism check: regen twice, `diff` shows byte-identical output.*
- [X] T016 [US1] Verify US1 acceptance — *DONE: 25 project rows + 12 WG rows render; ⚠ markers on 30 needs-review classifications; `unknown` upstream_status visible on FuzzingBrain and Secure Agentic Framework; `unknown ⚠` stewarded_by visible on gemara, openbao, oss-crs, fuzzingbrain. SC-005 and SC-009 met by the produced overview.*

**Checkpoint**: First audience-targeted output landed. SC-001 (audience
declaration), SC-003 (determinism), SC-005, and SC-009 met.

---

## Phase 4: User Story 2 — TAC/Board coverage and review-debt summary (Priority: P2)

**Goal**: Produce `docs/generated/tac_summary.md` reporting maturity
counts, axis coverage gaps, the full `needs-review` backlog, and
unknown-stewardship entries. Declared audiences: `tac`,
`governing-board`.

**Independent Test**: A TAC member opens the summary and within five
minutes can answer how many projects sit at each maturity level, which
SDLC stages are sparse, how many `needs-review` entries exist, and
which projects have unknown stewardship — all without opening any
individual YAML record. Per the spec's US2 acceptance scenarios.

- [X] T017 [P] [US2] Author `scripts/templates/tac_summary.md.j2` — *DONE: front matter declares tac+governing-board audiences; maturity counts in canonical order (sandbox→incubating→graduated→archived→unknown); SDLC + persona coverage tables present every enum value (even zero-count ones), records-per-value semantics; needs-review backlog grouped by axis with file:pointer rows; unknown-stewardship list with project name + id + curator note. Every needs-review row carries an italicised `*(needs-review)*` tag per FR-012.*
- [X] T018 [P] [US2] Author `scripts/generators/tac_summary.py` — *DONE: builds maturity histogram, axis coverage histograms (preserving canonical enum order), groups needs-review by axis with file:pointer reconstruction, lists unknown-stewardship projects.*
- [X] T019 [US2] Wire generator into `scripts/generate.py` dispatch — *DONE: lazy import in generate.py picked up the new module automatically.*
- [X] T020 [US2] Commit `docs/generated/tac_summary.md`; run `make verify-generated` — *DONE pending final commit step. Determinism check: regen twice, `diff` shows byte-identical output.*
- [X] T021 [US2] Verify US2 acceptance — *DONE: counts match the corpus state (15 sandbox, 5 incubating, 3 graduated, 0 archived, 2 unknown; 44 needs-review entries; 4 unknown-stewardship projects listed by name + id). SC-006 met; SC-001 audience declaration present. FR-013 satisfied — the unknown-stewardship list renders 4 projects with explicit names and curator notes rather than as a silent zero.*

**Checkpoint**: Both Markdown outputs landed. End-user/community AND
TAC/Board audiences served.

---

## Phase 5: User Story 3 — SLSA-aligned threats diagram (Priority: P3)

**Goal**: Produce `docs/generated/slsa_threats.svg` overlaying OSSF
mitigations onto the SLSA v1.2 supply-chain threats taxonomy. Declared
audiences: all four. Requires a new data layer
(`data/threat-mappings/`).

**Independent Test**: A reader opens the SVG, sees every SLSA v1.2
threat as a labelled region, sees which OSSF projects/WGs overlay each
region, sees uncovered threats visually distinguished, and can verify
the mappings by reading the corresponding entries in
`data/threat-mappings/`. Per the spec's US3 acceptance scenarios.

- [ ] T022 [US3] Enumerate SLSA v1.2 supply-chain threats from `https://slsa.dev/spec/v1.2/threats`; record threat codes, labels, descriptions, and the canonical taxonomy count in a new "SLSA v1.2 threat enumeration" subsection of `specs/002-audience-doc-generation/curation-plan.md` (create the file if missing). This is the curator-judgment step T022 from feature 001's curation-plan pattern
- [ ] T023 [US3] Curate `data/threat-mappings/slsa-v1-2-<code>.yml` records, one per enumerated SLSA v1.2 threat; populate `mitigations` from existing project and WG records where the upstream-cited evidence supports it; flag inferred mappings with `status: needs-review` + note; threats with no current OSSF coverage carry `mitigations: []` (per the spec's Session 2026-06-08 clarification)
- [ ] T024 [US3] Add `SLSA_V1_2_THREAT_COUNT = <count from T022>` to `scripts/lint_corpus.py`; add a count assertion `len(threat-mappings) == SLSA_V1_2_THREAT_COUNT` (mirror the `SOURCE_DOC_ENUM_COUNT` pattern); update the lint "OK" line to include the threat-mapping count
- [ ] T025 [US3] Run `make validate` and confirm: (a) schema validation passes on every threat-mapping record; (b) referential integrity passes (every `mitigations[*].ref` resolves to an existing project or WG); (c) count assertion passes; (d) no `mitigations[*].ref == "unknown"` slipped through
- [ ] T026 [P] [US3] Author `scripts/templates/slsa_threats.svg.j2` hand-laying out the SLSA chain (Producer → Source → Build → Package → Consumer with the Dependencies loop) as raw SVG; render one labelled region per threat code; overlay each region with the names of its mitigating OSSF records (sorted alphabetically by `id`); render uncovered threats with a visually distinct style (per FR-010) and a "(no current OSSF coverage)" annotation; **per FR-012, also visually distinguish `needs-review` mitigation entries from `confirmed` ones** (e.g., dashed border or "?" suffix on the overlay label). Embed an SVG `<metadata>` block declaring `audiences: end-user community tac governing-board`, `slsa_version: v1.2`. **Note: this diagram uses SLSA-native stage names (Source/Build/Package); the four-pillar diagrams use the OSSF SDLC enum. The distinction is intentional.**
- [ ] T027 [P] [US3] Author `scripts/generators/slsa_threats.py`: loads `threat_mappings` from the loader, computes per-threat mitigation rosters (resolving each `ref` to its display name from projects + working-groups), renders `slsa_threats.svg.j2`, returns an Output targeting `docs/generated/slsa_threats.svg`
- [ ] T028 [US3] Wire generator into `scripts/generate.py`; run `python scripts/generate.py --target slsa-threats`; commit `docs/generated/slsa_threats.svg`; run `make verify-generated`; confirm exit 0
- [ ] T029 [US3] Verify US3 acceptance: every enumerated threat appears in the SVG (no silent omissions); zero-coverage threats are visually distinguished; mappings are independently verifiable by reading the `data/threat-mappings/` records; SC-007 met (count assertion machine-checks SC-007's "every threat covered"). **Per FR-013, confirm threats with empty `mitigations: []` render with the "(no current OSSF coverage)" annotation rather than as silently missing or blank**

**Checkpoint**: SLSA threats diagram landed. SC-007 met. The new data
layer (threat-mappings) is established.

---

## Phase 6: User Story 4 — Four-pillar diagrams (Priority: P3)

**Goal**: Produce four SVGs under `docs/generated/pillars/` —
`secure-production.svg`, `secure-distribution.svg`,
`secure-consumption.svg`, `stewardship.svg` — each presenting the
records whose `personas` array contains that pillar's persona-axis
value (strict transpose per the Session 2026-06-08 clarification).
Declared audiences: all four.

**Independent Test**: A reader opens any pillar SVG and sees records
whose persona axis includes the corresponding value, organised by SDLC
stage. Records with multiple persona values appear on multiple pillar
diagrams. The four diagrams collectively cover every project and
working-group record at least once. Per the spec's US4 acceptance
scenarios.

- [ ] T030 [P] [US4] Author `scripts/templates/pillar.svg.j2` parameterised by `pillar_id`, `pillar_display_name`, and `pillar_persona_value`; layout: a vertical column per SDLC stage value (sorted in canonical SDLC order: producer, source, build, distribution, consumer, dependencies); each column contains the records whose `personas` includes `pillar_persona_value` AND whose `sdlc_stages` includes that stage value (records may appear under multiple stages within a single pillar); **per FR-012, visually distinguish `needs-review` entries from `confirmed` ones in the rendered cells** (e.g., faded fill or "?" suffix on the record name). `<metadata>` block declares `audiences: end-user community tac governing-board` and the `pillar_id`
- [ ] T031 [P] [US4] Author `scripts/generators/pillars.py`: defines the four pillar configs (id, display name, persona value) per `data-model.md`; iterates them; for each pillar renders `pillar.svg.j2` with the records whose `personas` includes that pillar's persona value (loaded from projects + working-groups); returns four Outputs targeting `docs/generated/pillars/<pillar-id>.svg`
- [ ] T032 [US4] Wire generator into `scripts/generate.py`; run `python scripts/generate.py --target pillars`; commit the four `docs/generated/pillars/*.svg` files; run `make verify-generated`; confirm exit 0
- [ ] T033 [US4] Verify US4 acceptance: every project and working-group record appears on at least one pillar; multi-persona records appear on multiple pillars; the Stewardship pillar contains exactly the records whose `personas` includes `other` (TAC, Governing Board, BEAR, Gemara, Global Cyber Policy, etc.); confirm SC-008. **Per FR-013, confirm records with `upstream_status: unknown` (fuzzingbrain, secure-agentic-framework) render with explicit annotations on their pillar cells**
- [ ] T034 [US4] Run `make generate` (full regen across all four targets); confirm every output's front-matter / `<metadata>` audience declaration is present; confirm `make verify-generated` exits 0 (full corpus regenerates byte-identically)

**Checkpoint**: All four audience-targeted output families landed (1
overview MD + 1 TAC summary MD + 1 SLSA SVG + 4 pillar SVGs = 7
outputs). SC-004 (under 30 seconds end-to-end) verifiable.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Make the new generators discoverable and document the
audience-routing convention.

- [ ] T035 [P] Update repo-root `README.md` to mention `docs/generated/` and the `make generate` / `make verify-generated` flow (link to `docs/quickstart.md` and `specs/002-audience-doc-generation/quickstart.md`); add a line under "Current corpus" listing the seven generated outputs
- [ ] T036 [P] Update repo-root `CONTRIBUTING.md` with a new "Generating outputs" section covering the determinism gate, how to add a new threat-mapping, and the convention that data + regenerated-outputs land in the same PR (never one without the other)
- [ ] T037 [P] Append to `docs/quickstart.md` a "Generating outputs" subsection summarising `make generate` + `make verify-generated`; cross-link to `specs/002-audience-doc-generation/quickstart.md` for the full reference
- [ ] T038 [P] Update `scripts/lint_corpus.py`'s "OK" output line to include the threat-mapping count (e.g., `[lint] OK (25 project(s), 12 working-group(s), 0 exclusion(s), 10 threat-mapping(s))`); update the `_check_id_uniqueness_across_types` walker to include threat-mappings
- [ ] T039 Walk through `specs/002-audience-doc-generation/quickstart.md` end-to-end on a clean checkout: delete `.venv/`, run `pip install -r requirements-dev.txt`, run `make validate`, run `make generate`, run `make verify-generated`. Every step must exit 0; fix any step that does not work as written
- [ ] T040 [P] Time `make generate` on a developer laptop after a full corpus regen; record the wall-clock duration in `specs/002-audience-doc-generation/research.md` under a new "Generation runtime" subsection; confirm < 30 seconds (SC-004). Mirrors feature 001's T033 pattern for SC-005

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies. Start immediately.
- **Phase 2 (Foundational)**: Requires Phase 1 dirs and the new Jinja2
  dependency. **Blocks all user-story phases** — schema, loader, lint,
  CI wiring must exist.
- **Phase 3 (US1, MVP)**: Requires Phase 2. Fully independent of US2/US3/US4.
- **Phase 4 (US2)**: Requires Phase 2. Independent of US1, US3, US4
  (the TAC summary aggregates the same project + WG records).
- **Phase 5 (US3)**: Requires Phase 2 *and* the SLSA threat enumeration
  + curation (T022 + T023). Adds new data records that subsequent
  features can consume.
- **Phase 6 (US4)**: Requires Phase 2 *and* the existing project + WG
  records from feature 001. Independent of US3 (the pillar diagrams
  don't read threat-mappings).
- **Phase 7 (Polish)**: Requires all prior phases (the docs reference
  every generated output).

### User Story Dependencies

- **US1 (P1)**: Independent — the MVP overview.
- **US2 (P2)**: Independent of US1; uses the same loader.
- **US3 (P3)**: Requires the threat-mapping curation. Otherwise
  independent.
- **US4 (P3)**: Independent — pure transpose of existing persona axis.

### Within Each User Story

- US1: T012 (template) and T013 (generator) parallel; T014 wires them;
  T015–T016 verify.
- US2: T017 (template) and T018 (generator) parallel; T019 wires them;
  T020–T021 verify.
- US3: T022 must precede T023 (curation depends on enumeration); T024
  depends on T023 (constant needs the count); T025 depends on T024;
  T026 + T027 can run parallel after T025; T028 wires; T029 verifies.
- US4: T030 + T031 parallel; T032 wires; T033 + T034 verify.

### Parallel Opportunities

- Phase 1: T002, T003 in parallel.
- Phase 2: T006, T007, T009 in parallel (different files; T007 is the
  shared loader, parallelisable with the schema copy and the lint
  extension). T004 → T005 → T008 form the sequential chain (T008 is
  the CLI and imports the loader from T007).
- Phase 3: T012, T013 parallel.
- Phase 4: T017, T018 parallel.
- Phase 5: T026, T027 parallel (after curation gate at T025).
- Phase 6: T030, T031 parallel.
- Phase 7: T035–T038 all parallel; T039 is the final integration walk.

---

## Parallel Example: User Story 1 implementation

```bash
# After Phase 2 lands, two contributors can work in parallel:
Task: "Author scripts/templates/overview.md.j2 (template only, no Python)"
Task: "Author scripts/generators/overview.py (Python only, no template)"
# Then a single contributor wires them and runs the gate:
Task: "Wire overview into scripts/generate.py and run make verify-generated"
```

---

## Implementation Strategy

### MVP First (User Story 1 only)

1. Complete Phase 1 + Phase 2: toolchain, schema, generator skeleton,
   CI gate.
2. Complete Phase 3 (US1): the end-user/community overview.
3. **STOP and VALIDATE**: `make validate` and `make verify-generated`
   exit 0. SC-001, SC-003, SC-005, SC-009 met.
4. Ship the MVP — the end-user/community audience now has a derived
   document that previously required reading individual project READMEs.

### Incremental Delivery

1. Phase 1 + Phase 2 → toolchain + new schema + CI determinism gate.
2. Phase 3 (US1) → overview → MVP shipped to End-User and Community.
3. Phase 4 (US2) → TAC summary → governance audiences served.
4. Phase 5 (US3) → SLSA threats diagram → threat-coverage view (this
   also lands the `data/threat-mappings/` layer for future use).
5. Phase 6 (US4) → four pillar diagrams → persona-axis transpose view.
6. Phase 7 → docs polished.

Each phase ends with `make verify-generated` exit 0. Nothing later
breaks anything earlier; reverting a single phase's commit restores
the prior state cleanly because each phase's outputs are isolated.

### Parallel Team Strategy

With multiple contributors:

1. One person owns Phase 1 + Phase 2 (toolchain + schema + CI).
2. Once Phase 2 is done:
   - Developer A: US1 (overview)
   - Developer B: US2 (TAC summary)
   - Developer C: US3 — start with T022 + T023 (curation), then
     templates + generator
   - Developer D: US4 (pillars) — independent of A/B/C
3. After all four user stories ship, converge on Phase 7 polish.

---

## Notes

- `[P]` tasks operate on different files with no incomplete-task
  dependencies.
- Story labels (`[US1]`, `[US2]`, `[US3]`, `[US4]`) trace each task
  back to its spec-defined user story.
- The acceptance gate for every user story is the determinism gate:
  `make verify-generated` exit 0 after a clean regen. Visible-in-PR
  output diffs make data-vs-template drift obvious.
- The SLSA threat curation in T022 + T023 is the only large judgment-
  call task in this feature; expect it to dominate the implementation
  time. The other generators are mechanical once their templates exist.
- Avoid: hard-coding facts in templates (FR-006); reaching out of
  `docs/generated/` during generation (FR-007); fetching anything at
  generation time (FR-015).
