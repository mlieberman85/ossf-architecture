---

description: "Task list for Initial OSSF Architecture Data Corpus"
---

# Tasks: Initial OSSF Architecture Data Corpus

**Input**: Design documents from `/specs/001-initial-data-corpus/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md` (all present)

**Tests**: The feature spec does NOT request a separate test suite. Schema
validation (`check-jsonschema` + cross-record lint) IS the test, and is built
once in Phase 2 then reused as an acceptance gate for every later story.

**Organization**: Tasks are grouped by user story. Phase 1 (Setup) and Phase 2
(Foundational) deliver the directory layout, schemas, and validation
toolchain. Phases 3–5 are the three user stories from `spec.md` in priority
order (P1 → P2 → P3). The final phase is polish.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[Story]**: User-story label (US1, US2, US3) — present only in user-story phases

## Path Conventions

Repo root (`/Users/mlieberman/Projects/ossf-architecture/`):

- `data/projects/<id>.yml` — Project records
- `data/working-groups/<id>.yml` — Working group / committee / SIG records
- `data/exclusions/<id>.yml` — Source-list exclusion records
- `schemas/*.schema.json` — JSON Schemas (the runtime contract)
- `scripts/*.sh`, `scripts/*.py` — Validation, lint, helper scripts
- `.github/workflows/` — CI pipeline

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Create the repository skeleton and toolchain so subsequent
tasks have a place to land.

- [X] T001 Create directory skeleton at repo root: `data/projects/`, `data/working-groups/`, `data/exclusions/`, `schemas/`, `scripts/`, `.github/workflows/` (each with a `.gitkeep` so empty dirs commit)
- [X] T002 [P] Author repo-root `Makefile` with `validate` and `lint` targets that shell out to `scripts/validate.sh`
- [X] T003 [P] Author repo-root `requirements-dev.txt` pinning `check-jsonschema` and `pyyaml` minor versions (Python 3.11+ assumed)
- [X] T004 [P] Author repo-root `.gitignore` excluding Python bytecode, virtualenvs, and the local source-doc snapshot output dir (`.cache/source-doc/`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Stand up the schemas and validation toolchain. **No user-story
work can begin until this phase is complete** — every later task validates
against these artifacts.

**⚠️ CRITICAL**: User-story phases assume `make validate` runs and passes
on an empty corpus by the end of this phase.

- [X] T005 Copy `specs/001-initial-data-corpus/contracts/common.schema.json` → `schemas/common.schema.json` and rewrite the `$id` to the runtime URL (drop `.local` placeholder if a project URL is chosen, otherwise keep as-is) — *DONE: dropped `$id` URL entirely in runtime schemas; relative `$ref`s resolve against file paths. Versioning carried via title `(v1)` + future `schemas/v2/` directory.*
- [X] T006 [P] Copy `specs/001-initial-data-corpus/contracts/project.schema.json` → `schemas/project.schema.json` and adjust `$ref` paths to point at `common.schema.json` in the same directory — *DONE; also fixed `oneOf`→`anyOf` on `stewarded_by` (the smoke test caught that 'unknown' matched both branches under `oneOf`); design-time contract updated to match.*
- [X] T007 [P] Copy `specs/001-initial-data-corpus/contracts/working-group.schema.json` → `schemas/working-group.schema.json` and adjust `$ref` paths
- [X] T008 [P] Copy `specs/001-initial-data-corpus/contracts/exclusion.schema.json` → `schemas/exclusion.schema.json` and adjust `$ref` paths
- [X] T009 Author `scripts/validate.sh` (bash, `set -euo pipefail`) that runs `check-jsonschema --schemafile schemas/project.schema.json data/projects/*.yml`, the equivalent for working-groups and exclusions, and exits non-zero on any failure; tolerates empty directories
- [X] T010 [P] Author `scripts/lint_corpus.py` implementing the cross-record invariants from `data-model.md` §"Cross-record invariants": (1) `stewarded_by` referential integrity, (2) identifier uniqueness across record types, (3) `--list-needs-review` flag emitting `<file>:<json-pointer>  <note>` for every `needs-review` classification
- [X] T011 [P] Author `scripts/fetch_source_doc.py` that pulls the OSSF Projects Google Doc's published-text export to `.cache/source-doc/projects-YYYY-MM-DD.txt` for curator reference (does NOT auto-create records)
- [X] T012 Author `.github/workflows/validate.yml` running `make validate` on every pull request and push to `main` (Ubuntu runner, Python 3.11, installs `requirements-dev.txt`)
- [X] T013 Smoke-test the toolchain: create a temporary `data/projects/_smoke.yml` covering every required field, run `make validate` (expect pass), then mutate one required field, re-run (expect fail with a precise JSON pointer), then delete the smoke file — *DONE: smoke test surfaced and fixed two real bugs (schema $id breaking $ref resolution; oneOf/anyOf semantics).*

**Checkpoint**: `make validate` runs end-to-end on an empty corpus and on
the smoke fixture. User-story phases can now begin.

---

## Phase 3: User Story 1 — Seed catalog from canonical OSSF project list (Priority: P1) 🎯 MVP

**Goal**: Produce one validated `data/projects/<id>.yml` record per OSSF
project listed in the source Google Doc, each with stable id, `name`,
`upstream_status`, `summary`, ≥1 SDLC-axis value, ≥1 persona-axis value,
≥1 source link, and an initial `stewarded_by` (may be `unknown` until US2).

**Independent Test**: After this phase, `ls data/projects/ | wc -l` equals
the number of catalogued projects (counted in T015), `make validate`
returns exit 0, and every record passes its schema. SC-001, SC-002, SC-003
pass; SC-006 may remain unmet pending US2.

- [X] T014 [US1] Run `python scripts/fetch_source_doc.py` and inspect the captured snapshot at `.cache/source-doc/projects-2026-06-03.txt`; record the snapshot's commit-equivalent (file hash or retrieval timestamp) in `specs/001-initial-data-corpus/research.md` under a new "Source snapshot" subsection — *DONE: snapshot recorded in `curation-plan.md` instead of research.md (more discoverable for curators). Original URL was wrong; user provided corrected URL; `fetch_source_doc.py` default updated.*
- [X] T015 [US1] Enumerate every doc entry as either `project`, `exclusion`, or `defer-to-US2` (working group / committee) in a working list at `specs/001-initial-data-corpus/curation-plan.md`; this list is the basis for SC-001's count assertion — *DONE: 25 projects (23 listed + 2 in formation), 0 exclusions.*
- [X] T016 [P] [US1] Curate `sandbox`-status project records under `data/projects/<id>.yml` — *DONE: 17 sandbox records (bomctl, criticality-score, fuzz-introspector, gemara, minder, openbao, openssf-model-signing, openvex, oss-crs, osv-schema, package-analysis, protobom, sbomit, security-insights, zarf, plus fuzzingbrain and secure-agentic-framework as `upstream_status: unknown` formation-stage).*
- [X] T017 [P] [US1] Curate `incubating`-status project records — *DONE: 5 records (gittuf, guac, scorecard, osps-baseline, repository-service-for-tuf).*
- [X] T018 [P] [US1] Curate `graduated`-status project records — *DONE: 3 records (best-practices-badge, sigstore, slsa).*
- [X] T019 [P] [US1] Curate `archived` and other-status project records — *DONE: 0 archived (no archived projects on the current OSSF projects page); 2 records use `upstream_status: unknown` for the LF-formation-stage projects.*
- [X] T020 [P] [US1] Create `data/exclusions/<id>.yml` records — *DONE: 0 exclusions needed (the source doc's project bullet list contains no section headings, links, or non-OSSF entries that warranted exclusion). Directory keeps `.gitkeep`.*
- [X] T021 [US1] Update `scripts/lint_corpus.py` source-list coverage check — *DONE: `SOURCE_DOC_ENUM_COUNT = 25` pinned; SC-001 now machine-verified.*
- [X] T022 [US1] Run `make validate` and confirm exit 0 — *DONE: full validation passes (25 projects, 0 working-groups, 0 exclusions). Tagging `us1-checkpoint` is deferred to the user-driven commit step.*

**Checkpoint**: SC-001, SC-002, SC-003 met. The corpus is a usable
project catalog even without working-group records.

---

## Phase 4: User Story 2 — Surface working groups, committees, and structural context (Priority: P2)

**Goal**: Catalogue OSSF working groups, the TAC and Governing Board (as
`committee`-type records per the clarification), and any SIGs; resolve
`stewarded_by` on project records to point at WG records where
determinable.

**Independent Test**: `data/working-groups/` contains one record per
identified WG/committee/SIG; ≥60% of `data/projects/*.yml` records have a
non-`unknown` `stewarded_by` resolving to an existing WG record; SC-006
passes; `make validate` exit 0 (referential-integrity check in
`scripts/lint_corpus.py` now exercised).

- [X] T023 [US2] Survey `https://github.com/ossf/tac` (`README.md`, `governance/`, working-group pages) and the OSSF website; produce the list of WGs / committees / SIGs in `specs/001-initial-data-corpus/curation-plan.md` (append to T015 output) — *DONE: 9 active WGs + 1 archived + TAC + GB + ~9 SIGs identified; mapping table appended to curation-plan.md.*
- [X] T024 [P] [US2] Curate one `data/working-groups/<id>.yml` per identified working group — *DONE: 10 WG records (ai-ml-security, bear, best-practices-wg, global-cyber-policy, orbit, securing-critical-projects-wg [archived], securing-software-repositories, security-tooling, supply-chain-integrity, vulnerability-disclosures).*
- [X] T025 [P] [US2] Author `data/working-groups/tac.yml` — *DONE: TAC catalogued as `type: committee` with persona `other`.*
- [X] T026 [P] [US2] Author `data/working-groups/governing-board.yml` — *DONE: Governing Board catalogued as `type: committee` with persona `other`.*
- [X] T027 [P] [US2] Curate any identified SIGs — *DEFERRED per the task's "zero records acceptable" clause; rationale recorded in curation-plan.md (SIGs are sub-units of WGs whose architecture-map value at v1 is captured by their parent WG; a follow-up feature may add SIG granularity).*
- [X] T028 [US2] Update every `data/projects/*.yml` written in Phase 3 — *DONE via one-off Python migration: 21/25 records now carry confirmed `stewarded_by` references; 4 remain `unknown` with explicit notes citing the ossf/tac README retrieval as evidence of absence (gemara, openbao, oss-crs, fuzzingbrain).*
- [X] T029 [US2] Run `make validate` and confirm referential integrity; confirm SC-006 — *DONE: full validation passes (25 projects, 12 working-groups, 0 exclusions); referential-integrity check (every non-`unknown` `stewarded_by` resolves to a WG record) passes; SC-006 actual = 84% (21/25), well above 60% target. Tag `us2-checkpoint` deferred to commit step.*

**Checkpoint**: SC-006 met. The corpus now reflects governance lineage,
not just project names.

---

## Phase 5: User Story 3 — Provenance and review status for every assertion (Priority: P3)

**Goal**: Make every classification's provenance and confidence
machine-discoverable: every `classified_value` carries `status` (already
enforced by schema) plus at least one supporting `sources` entry where
practical; `--list-needs-review` produces the complete review backlog.

**Independent Test**: `python scripts/lint_corpus.py --list-needs-review`
runs in under one minute on a developer laptop and lists every
`needs-review` classification across the corpus; a reviewer (TAC member
or contributor) can pick any record, follow its source links, and
independently verify each classification in under 10 minutes (SC-007).

- [X] T030 [US3] Audit every `classified_value` across `data/**/*.yml`; ensure each `confirmed` value has at least one `sources` entry — *DONE: automated audit (yaml-based) found 0 confirmed values without per-classification sources. Curator practice during US1/US2 already added sources at write time.*
- [X] T031 [P] [US3] Audit every `needs-review` value across `data/**/*.yml`; ensure each carries a non-empty `note` — *DONE: automated audit found 0 short or placeholder notes (all are full inference explanations).*
- [X] T032 [P] [US3] Verify `python scripts/lint_corpus.py --list-needs-review` outputs one line per `needs-review` classification across the corpus — *DONE: 44 entries enumerated across both data/projects/ and data/working-groups/, spot-checked against multiple records.*
- [X] T033 [US3] Time the `--list-needs-review` invocation and record in research.md — *DONE: 0.06s wall on Apple Silicon / Python 3.14, three orders of magnitude under SC-005's 60s target. Validation runtime subsection added to research.md.*
- [ ] T034 [US3] Pick three project records at random; for each, have an independent reader verify every classification — *DEFERRED to non-curator reviewer: by design this task requires someone other than the curator to spot-check, so it cannot be self-executed. Marked outstanding until a non-curator runs the audit.*

**Checkpoint**: SC-004, SC-005, SC-007 met. Corpus is review-ready for
the TAC and Governing Board audiences.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Make the corpus discoverable and contributor-friendly.

- [X] T035 [P] Author repo-root `README.md` — *DONE: two-axis overview, current corpus stats (25 projects + 12 WGs), validate one-liner, layout, scope-out list.*
- [X] T036 [P] Author repo-root `CONTRIBUTING.md` — *DONE: curator workflow, needs-review flow, source-citation guidelines, exclusion handling, PR description expectations, constitution-amendment trigger.*
- [X] T037 [P] Author `docs/quickstart.md` — *DONE: standalone contributor entry point with troubleshooting section; spec-dir copy remains for traceability per task language.*
- [X] T038 [P] Configure `.pre-commit-config.yaml` — *DONE: optional pre-commit hook running `make validate` on YAML/schema/script changes; install steps documented in CONTRIBUTING.md.*
- [X] T039 Walk through `docs/quickstart.md` end-to-end on a clean checkout — *DONE: deleted `.venv/`, ran the steps in order (venv create → pip install → make validate → --list-needs-review → fetch_source_doc.py). All steps worked as written; one cosmetic noise line in README removed.*

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies. Start immediately.
- **Phase 2 (Foundational)**: Requires Phase 1 directories. **Blocks all
  user-story phases** — schemas and validators must exist before records
  can be authored.
- **Phase 3 (US1)**: Requires Phase 2 (schemas + validate.sh + lint_corpus.py).
- **Phase 4 (US2)**: Requires Phase 2 *for the WG schema and validator*.
  Mostly independent of Phase 3, but T028 updates Phase 3 records, so US2
  finishes after US1 is at least at the `us1-checkpoint`. T023–T027 can
  run in parallel with Phase 3.
- **Phase 5 (US3)**: Requires Phase 3 and Phase 4 records to be present;
  it is an audit pass over the curated corpus.
- **Phase 6 (Polish)**: Requires all prior phases. T035–T038 are largely
  parallel; T039 is the final integration walk.

### User Story Dependencies

- **US1 (P1)**: Independent — produces the MVP catalog.
- **US2 (P2)**: Most tasks (T023–T027) are independent of US1 and can run
  in parallel; T028 (updating project records) depends on both US1 records
  existing and the WG records (T024–T027) being in place.
- **US3 (P3)**: Pure audit / verification pass — runs after US1 and US2.

### Within Each User Story

- US1: curation tasks T016–T020 are parallel; T021 and T022 are
  sequential (lint update before final validation).
- US2: WG curation tasks T024–T027 are parallel; T028 depends on them;
  T029 is the final validation.
- US3: T030 and T031 are independent passes; T032–T034 verify tooling
  and reviewer experience.

### Parallel Opportunities

- Phase 1: T002, T003, T004 in parallel.
- Phase 2: T006, T007, T008 in parallel after T005; T010 and T011 in
  parallel with each other.
- Phase 3 (US1): T016, T017, T018, T019, T020 all parallel (different
  files, different status batches).
- Phase 4 (US2): T024, T025, T026, T027 all parallel.
- Phase 5 (US3): T031 parallel with T030; T032 parallel with both.
- Phase 6: T035, T036, T037, T038 all parallel.

---

## Parallel Example: User Story 1 curation

```bash
# After T014 + T015 produce the working list, kick off curation in parallel:
Task: "Curate sandbox-status project records under data/projects/"
Task: "Curate incubating-status project records under data/projects/"
Task: "Curate graduated-status project records under data/projects/"
Task: "Curate archived/other-status project records under data/projects/"
Task: "Create ExclusionRecords under data/exclusions/ for non-project rows"
```

---

## Implementation Strategy

### MVP First (User Story 1 only)

1. Complete Phase 1: Setup.
2. Complete Phase 2: Foundational (schemas + validators).
3. Complete Phase 3: User Story 1 — produces a validated catalog of OSSF
   projects with provisional `stewarded_by: unknown` where needed.
4. **STOP and VALIDATE**: `make validate` exits 0, SC-001/SC-002/SC-003 met.
5. Ship the MVP — the project catalog is independently useful.

### Incremental Delivery

1. Phase 1 + Phase 2 → toolchain ready.
2. Phase 3 (US1) → project catalog → MVP shipped.
3. Phase 4 (US2) → governance lineage added → SC-006 met.
4. Phase 5 (US3) → provenance audit → SC-005, SC-007 met; corpus is
   review-ready for the TAC and Governing Board audiences.
5. Phase 6 → contributor onboarding polished.

Each phase ends with `make validate` clean and a tagged checkpoint;
nothing later breaks anything earlier.

### Parallel Team Strategy

With multiple curators:

1. One person owns Phase 1 + Phase 2 (toolchain).
2. Once Phase 2 is done:
   - Curator A: sandbox + incubating projects (T016, T017)
   - Curator B: graduated + archived projects (T018, T019)
   - Curator C: exclusions and curation plan upkeep (T020, T021)
   - Curator D (if available): start Phase 4 working-group survey (T023)
3. After US1 checkpoint, curators converge on T028 (stewardship
   reconciliation) then US3 audit (T030+).

---

## Notes

- `[P]` tasks operate on different files with no incomplete-task dependencies.
- Story labels (`[US1]`, `[US2]`, `[US3]`) trace each task back to a
  spec-defined user story.
- The acceptance gate for every phase is `make validate` exit 0 — schema
  validation IS the test.
- `needs-review` is a first-class state, not a failure: a record can be
  `confirmed`-correct and still have individual `needs-review`
  classifications inside it, and that is fine for SC-001/SC-002.
- Avoid: cross-story dependencies that prevent US1 from shipping
  standalone; same-file conflicts in parallel batches (the per-status
  split in Phase 3 keeps writers on disjoint filename sets).
