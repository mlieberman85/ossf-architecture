# Feature Specification: Categories, Relationships, and Artifact Records

**Feature Branch**: `005-categories-relationships`

**Created**: 2026-06-16

**Status**: Draft

**Input**: User description: "Add ways to see things like 'SLSA is a Specification and also Best Practices, Gemara is a Specification, SLSA Tooling is Tooling that implements SLSA.' Show that SLSA Generator produces SLSA provenance, SLSA Verifier consumes it, GUAC ingests it. Also highlight where there are currently gaps."

## Clarifications

### Session 2026-06-16

- Q: When a reader selects multiple category chips, should the matrix show records matching ANY chip or only records matching ALL chips? → A: OR (any-of) — a record is shown when its `categories` intersects the selection (≥1 selected value present on the record).
- Q: Should artifact records appear in the (stage, persona) matrix grid? → A: Render in the matrix when placed — artifacts with both `sdlc_stages` and `personas` declared appear as cell entries (visually distinguished from projects/WGs); artifacts without placement live only in detail panels and relationship lists.
- Q: What hash-route format should artifact records use when they have no persona placement? → A: Dedicated `#artifact/<id>` namespace — artifacts WITH placement keep `#<persona>/<id>` like projects/WGs; artifacts WITHOUT placement use `#artifact/<id>`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Express and explore typed relationships between records (Priority: P1)

A curator can declare in YAML that one record **produces**, **consumes**, **implements**, **extends**, or is **superseded-by** another — including new first-class artifact records for output formats like SLSA Provenance, SBOM, in-toto attestation, VEX, SARIF, and OSV record. A reader landing on any record's detail dialog in the explorer sees the record's outgoing edges and the incoming edges that other records have declared toward it.

**Why this priority**: This is the heart of the request. Without it, the corpus can describe what exists in each (stage, persona) cell but cannot describe how the pieces connect — which is what readers ask the moment they see SLSA in one cell and GUAC in another. Relationships also unblock the gap report (US3) and gain structural meaning from categories (US2).

**Independent Test**: A reader opens the explorer, navigates to the SLSA detail panel, and can see at least one outgoing relationship (e.g., "produces SLSA Provenance") and at least one incoming reverse edge (e.g., "GUAC consumes SLSA Provenance"). The schema and lint reject malformed relationships (unknown verb, dangling target, self-edge, missing source citation).

**Acceptance Scenarios**:

1. **Given** a curator has added `relationships:` with `kind: produces` and `target: slsa-provenance` to a project record and committed an artifact record `data/artifacts/slsa-provenance.yml`, **When** they run `make validate` and `make generate`, **Then** validation passes, the generated `data.json` includes both edges, and the explorer record-detail dialog for that project lists "Produces → SLSA Provenance" as a clickable link to the artifact's detail panel.
2. **Given** two records `slsa-verifier` and `guac` both declare `kind: consumes, target: slsa-provenance`, **When** a reader opens the `slsa-provenance` detail panel, **Then** the panel shows an "Incoming relationships" section listing both consumers under "Consumed by".
3. **Given** a curator declares `kind: implements, target: nonexistent-spec`, **When** lint runs, **Then** lint fails with a message naming the offending record and the unresolved target identifier; nothing is generated.
4. **Given** a curator declares a relationship without a `sources` array (or with an empty one), **When** schema validation runs, **Then** validation fails citing Principle V's attribution requirement.
5. **Given** a record declares two relationships with the same `(kind, target)` pair, **When** lint runs, **Then** lint fails and names the duplicate edge.

---

### User Story 2 - Categorize records and filter the matrix by category (Priority: P2)

Each record can carry one or more **categories** drawn from a fixed enum (`specification`, `tooling`, `best-practices`, `framework`, `service`, `data-source`, `education`, `governance`). A reader can toggle category chips alongside the persona switcher to narrow the matrix to only records that match. SLSA shows up under both `specification` and `best-practices`; Gemara under `specification` only; tools like the SLSA Generator under `tooling`.

**Why this priority**: Categories give the corpus a vocabulary for *what kind of thing* each record is — a question independent of *where on the SDLC* it sits. This makes relationship semantics legible (you can tell a spec from its tooling) and gives readers a useful second filter axis. It depends on neither US1 nor US3 being shipped, but lands richer once US1 exists so categories can colour the relationships view.

**Independent Test**: A reader can open the explorer, click the `specification` chip, and see the matrix narrow to specifications across all stages and personas — including SLSA and Gemara — while every other record is hidden. Clearing the chip restores the full view.

**Acceptance Scenarios**:

1. **Given** records carry `categories: [specification]` and others carry `categories: [tooling]`, **When** a reader clicks the `specification` chip, **Then** only records whose categories include `specification` remain visible.
2. **Given** the reader selects two chips (`specification`, `best-practices`), **When** the matrix re-renders, **Then** records matching *either* category are shown (logical OR, matching the persona-axis behaviour).
3. **Given** a curator adds `categories: [invalid-value]`, **When** schema validation runs, **Then** validation fails listing the allowed enum values.
4. **Given** a record has no `categories` field, **When** validation runs and the explorer renders, **Then** validation passes (backward compatible) and the record appears under all category filters (treated as uncategorized rather than excluded).

---

### User Story 3 - Surface structural gaps to TAC and curators (Priority: P3)

A `gaps.md` generated document lists structural gaps inferred from categories + relationships: specifications with no implementing tooling, artifacts with producers but no consumers (or vice versa), and tools that do not produce or consume any artifact the corpus knows about. This gives the TAC and curators a worklist for both data curation and ecosystem-level investment.

**Why this priority**: This is the payoff of US1 + US2 — the explanation for "where are the gaps?". It depends on relationships and categories being populated, so it lands after them, but is the document most likely to be quoted in TAC meetings.

**Independent Test**: After US1 and US2 ship and at least 5 artifact records and 10 confirmed relationships are seeded, running `make generate` produces `docs/generated/gaps.md` that lists at least 3 distinct structural gaps with named records and direct links to their detail pages.

**Acceptance Scenarios**:

1. **Given** the corpus has a spec `gemara` with category `specification` and no record declares `implements: gemara`, **When** `make generate` runs, **Then** `gaps.md` lists Gemara under "Specifications without tooling".
2. **Given** the corpus has an artifact `slsa-provenance` with at least one `produces` edge but no `consumes` edge, **When** `gaps.md` regenerates, **Then** the artifact appears under "Artifacts with no consumers".
3. **Given** a tool record has `categories: [tooling]` but zero `produces` or `consumes` relationships, **When** `gaps.md` regenerates, **Then** the tool appears under "Tools with no modelled artifact flow".

---

### Edge Cases

- **Backward compatibility**: existing 25 project and 12 working-group records must continue to validate unchanged. Categories and relationships are optional on every record kind.
- **Self-edges**: a record may not declare a relationship targeting itself (`source = target`). Lint must reject this.
- **Cycles in `extends`**: cycles among `extends` edges produce confusing semantics but are not always wrong (rare cross-references). Lint warns but does not fail.
- **Cycles in `superseded-by`**: cycles are nonsensical; lint must fail.
- **Cross-kind relationships**: edges may cross record kinds in either direction (project → artifact, working-group → project, artifact → artifact for `extends`). Schema must permit any kind-to-kind reference.
- **Dangling target**: a relationship whose `target` is not a known record id must fail lint with a clear message.
- **Renamed records**: when a record id changes, any inbound relationship targets become dangling and lint fails — forcing the rename to be propagated explicitly.
- **Category enum drift**: introducing a new category value requires a schema MINOR bump and migration of any records that should adopt it (no silent additions).
- **Artifact records with and without SDLC/persona placement**: an artifact MAY carry `sdlc_stages` + `personas` (then it appears as a cell entry visually distinguished from projects/WGs, e.g. an "artifact" badge or italics, and the anchored-placement invariant from feature 003 — its FR-007 — applies the same as for any other record); or it MAY omit them (then it appears only in detail panels and relationship lists, never in the matrix). Both shapes MUST validate. A record that declares one of {`sdlc_stages`, `personas`} but not the other MUST fail lint, since the matrix needs both to render a cell entry.
- **gaps.md for an empty corpus**: when no relationships exist yet, gaps.md still generates and reports "no gaps detected" rather than failing, so the determinism gate passes from day one.

## Requirements *(mandatory)*

### Functional Requirements

#### Schema and validation

- **FR-001**: The runtime schema MUST add an optional `categories: []` field on the project, working-group, and artifact record kinds.
- **FR-002**: The `categories` field MUST be validated against a fixed enum containing exactly these values: `specification`, `tooling`, `best-practices`, `framework`, `service`, `data-source`, `education`, `governance`.
- **FR-003**: The runtime schema MUST add an optional `relationships: []` array on every record kind (project, working-group, artifact).
- **FR-004**: Each relationship MUST carry `kind` (verb), `target` (identifier of another record), `status` (one of `needs-review`, `confirmed`), and `sources` (a non-empty array of source citations). `note` is optional.
- **FR-005**: The `kind` field on a relationship MUST be one of: `implements`, `produces`, `consumes`, `extends`, `superseded-by`.
- **FR-006**: A relationship's `target` MUST resolve to a known record identifier in the corpus; unresolved targets MUST fail lint.
- **FR-007**: A relationship MUST NOT name its own record as the target; self-edges MUST fail lint.
- **FR-008**: A record MUST NOT contain two relationships with the same `(kind, target)` pair; duplicates MUST fail lint.
- **FR-009**: Cycles among `superseded-by` edges MUST fail lint. Cycles among `extends` edges MUST produce a lint warning but not fail.

#### New artifact record kind

- **FR-010**: A new record kind `artifact` MUST be introduced under `data/artifacts/*.yml` with its own JSON Schema in `schemas/artifact.schema.json`.
- **FR-011**: Artifact records MUST carry `id`, `name`, `summary`, and `sources`; they MAY additionally carry `aliases`, `categories`, `sdlc_stages`, `personas`, `cell_synopses`, and `relationships`. They MUST NOT carry `upstream_status`, `stewarded_by`, or `type` (those are project- and WG-specific). When an artifact carries either of `sdlc_stages` or `personas`, it MUST carry both (lint enforced) so the matrix can render it; declaring only one is a lint failure.
- **FR-012**: Artifact identifiers MUST be unique across all record kinds (no project/WG/artifact id collisions).
- **FR-013**: Lint MUST surface the count of artifact records and the count of relationships in its summary line alongside the existing project / WG / threat-mapping counts.

#### Backward compatibility and determinism

- **FR-014**: All 37 existing records (25 projects + 12 working groups) MUST continue to validate without modification after the schema changes ship. The categories and relationships fields are additive and optional everywhere.
- **FR-015**: The `make verify-generated` determinism gate MUST cover the new artifact data, the relationship payload in `data.json`, and the generated `gaps.md`.

#### Explorer site

- **FR-016**: The record-detail dialog in the interactive explorer MUST display two relationship sections when the record participates in any edge: "Outgoing" (this record's declared `relationships`) and "Incoming" (relationships from other records whose `target` is this record). Each entry MUST link to the related record's detail panel.
- **FR-017**: Each rendered relationship MUST show the verb (e.g., "produces", "consumed by") and the related record's display name. `needs-review` relationships MUST be visually distinguishable from `confirmed` ones, matching the existing needs-review styling pattern.
- **FR-018**: The explorer MUST render a category-filter chip row above or alongside the persona switcher. Each chip corresponds to one value of the category enum (skipping enum values no record uses) plus an "All" reset chip.
- **FR-019**: Selecting one or more category chips MUST restrict the matrix to records whose `categories` value contains at least one of the selected chips (OR / any-of semantics). Example: with `[specification, best-practices]` selected, a record with `categories: [specification]` is shown, a record with `categories: [best-practices, framework]` is shown, and a record with `categories: [framework]` only is hidden. The empty selection (all chips off or "All" chip on) MUST show every record. Records with no `categories` field are shown under "All" but hidden when any chip is active.
- **FR-020**: The category filter MUST compose with the persona switcher: changing persona while a category filter is active preserves the category selection, and vice versa.
- **FR-021**: The fallback `no-js.html` page MUST link to the new `gaps.md` and MUST add a per-category index **section inline within `no-js.html` itself** (no separate page) listing each category alongside the records that carry it, so non-JS readers can still navigate categories. The fallback need not implement client-side filtering.
- **FR-022**: Selecting an artifact record from a relationship link MUST open the artifact's detail panel showing its summary, sources, categories, related records, and any cell synopses it carries — using the same dialog component as project/WG detail panels.
- **FR-022a**: Artifact records that declare both `sdlc_stages` and `personas` MUST render as cell entries in the matrix grid alongside projects and working groups, visually distinguished as artifacts (e.g., italicized name, an "artifact" badge, or equivalent affordance). The anchored-placement invariant from feature 003 (its FR-007 — record appears in cell *c* iff `personas` includes *c*'s persona value) applies uniformly to artifact records. Artifacts that omit one or both of those fields MUST NOT appear in the matrix and remain reachable only through relationship links and direct hash-route navigation.
- **FR-022b**: Hash-route format MUST follow these rules: (a) any record that declares `personas` uses `#<persona>/<id>` (existing scheme — applies to all projects, all working groups, and artifacts WITH placement); (b) records without `personas` use the dedicated `#artifact/<id>` namespace (currently only artifacts can omit `personas`, so this segment is reserved for them). Direct loading of either form MUST open the corresponding detail panel; the route parser MUST treat `artifact` as a reserved first segment that is not a persona value.

#### Gap report generator

- **FR-023**: A new generator MUST emit `docs/generated/gaps.md` containing at least four sections: "Specifications without implementing tooling", "Artifacts with producers but no consumers", "Artifacts with consumers but no producers", and "Tools with no modelled artifact flow".
- **FR-024**: Each gap entry MUST name the affected record, link to its source YAML (as a path **relative to `docs/generated/gaps.md`** — e.g., `../../data/artifacts/<id>.yml`), and link to its explorer detail page using the routing rules in FR-022b (`#<persona>/<id>` for placed records, `#artifact/<id>` for unplaced artifacts), and include a one-line explanation of why it is flagged.
- **FR-025**: When the corpus has zero gaps in a section, that section MUST still render with an explicit "No gaps detected." line — never be omitted — so the document shape is stable across regenerations.
- **FR-026**: `gaps.md` MUST declare its audiences as `tac`, `governing-board`, and `community` in its generation manifest (per Principle IV).

### Key Entities

- **Category**: an enumerated label drawn from `{specification, tooling, best-practices, framework, service, data-source, education, governance}`. Multi-valued on a record. Independent of the SDLC and persona axes; it answers "what kind of thing is this?" not "where in the lifecycle?" or "who is it for?".
- **Artifact**: a first-class record kind for an output format that flows between projects (e.g., SLSA Provenance, SBOM, VEX, SARIF, OSV record, in-toto attestation). Reuses the existing identifier, source-citation, status, and cell-synopsis patterns. May carry SDLC/persona placement but is not required to.
- **Relationship**: a typed directed edge embedded in a record, naming another record (`target`) and a verb (`kind`). Carries the same `status` + `sources` discipline as every other classification in the corpus. Verbs are: `implements` (subject conforms to an interface/spec defined by target), `produces` (subject creates instances of an artifact target), `consumes` (subject ingests instances of an artifact target), `extends` (subject builds on or specializes target), `superseded-by` (subject is replaced by target).
- **Gap**: a derived (not curated) finding produced by the gap-report generator from the relationship graph; never stored in a YAML record.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of pre-existing project and working-group records (37 total) validate against the new schema without any field being added or modified. Verified by running `make validate` after the schema changes ship and before any record edits.
- **SC-002**: At least 5 artifact records are seeded covering the spine of the supply-chain output flow: SLSA Provenance, SBOM, in-toto attestation, VEX, and one of {SARIF, OSV record}. Each carries a non-empty `sources` array and at least one related project or working group elsewhere in the corpus.
- **SC-003**: At least 10 `confirmed`-status relationships span the corpus, including (minimum) the SLSA / SLSA-tooling / SLSA-Verifier / GUAC / SLSA-Provenance pattern from the original request and at least one `implements` edge from a tooling record to a specification record.
- **SC-004**: A reader opening the SLSA detail panel in the explorer can see, without further clicks, at least one outgoing edge **and** at least one incoming reverse edge from another record. Verified by manual smoke test described in the quickstart.
- **SC-005**: `gaps.md` lists at least 3 distinct gaps drawn from real corpus data on the first run after US1 + US2 ship. (The point is not to maximise gaps but to prove the report is non-trivial; 3 is a floor, not a target.)
- **SC-006**: All site functionality continues to degrade gracefully when JavaScript is disabled: `no-js.html` continues to render correctly, and its link list grows to include `gaps.md`. Verified by loading `no-js.html` directly in a browser with scripting disabled.
- **SC-007**: Full-site regeneration from a clean checkout (`make generate`) completes in under 1 second on a developer laptop. Baseline is the current ~0.14s; the new generators (artifacts emission, gaps.md, relationships into data.json) must not push the total past 1s.
- **SC-008**: At least 80% of the relationships and categories shipped with this feature carry `status: needs-review` rather than `confirmed`, mirroring the corpus-wide review discipline established in features 001–003. The point is to be honest about authorship: I am the author, not the authority.

## Assumptions

- **New project records will likely be required.** The user's example references "SLSA Tooling", "SLSA Generator", and "SLSA Verifier"; the current corpus has a single `slsa` record. We will add records for the relevant tooling (e.g., `slsa-github-generator`, `slsa-verifier`) as needed alongside the artifact records. This is scope of US1, not a new feature.
- **No graph visualization in this feature.** The relationships ship as in-detail-panel lists and as the `gaps.md` derived doc; a network/graph rendering is deliberately deferred. The user explicitly chose "lists first, picture later" via clarification.
- **Categories are a separate facet from `kind`.** The existing `kind` field (`project` | `working-group` | `artifact` after this feature) is about *the corpus type of record*. `categories` is about *what the record represents in the ecosystem*. Working-groups stay typed as `working-group` even if their category is `governance`.
- **Constitution Principle V applies to relationships.** Every relationship MUST carry sources, mirroring the rule for SDLC/persona placement. This is consistent with the rest of the corpus and does not require a constitution amendment.
- **Determinism gate stays as-is.** Sorting and JSON emission rules from feature 003 apply to the new fields. Relationship arrays in `data.json` are sorted by `(kind, target)`; gaps.md lists are sorted by record id.
- **Out of scope for this feature**:
  - A graph or network visualization of the relationship corpus.
  - Adding a `governance` SDLC enum value (separate constitution amendment).
  - Bulk-importing artifact definitions from in-toto / SLSA / CycloneDX project repos.
  - Automatic discovery of relationships from upstream repositories.
  - SIG records (still deferred from feature 001).
- **The `dot-project-federation` feature (specs/004-…) and this feature are independent.** They share neither schema nor generator code paths; either can ship first. If 004 ships first, it adds fields under `registry:` that this feature does not touch.
