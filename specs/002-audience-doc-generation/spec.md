# Feature Specification: Audience-Driven Document and Diagram Generation

**Feature Branch**: `002-audience-doc-generation`

**Created**: 2026-06-08

**Status**: Draft

**Input**: User description: "Build an audience-driven document generation
layer on top of the data corpus from feature 001. Generate canonical outputs
(Markdown initially; HTML and diagrams as follow-ups) targeting four audiences
— end-user, community, tac, governing-board — from the YAML records under
data/. Each output declares its target audience(s); outputs may be shared
across audiences where the content fits, and we MUST NOT produce redundant
per-audience documents purely for category symmetry (constitution Principle
IV). Generation is deterministic, runnable from a clean checkout via a single
command, and CI MUST verify that committed outputs match a fresh
regeneration. Generated outputs land under docs/generated/ (separate from
human-authored docs); the human-authored docs/quickstart.md and similar files
stay untouched. The first concrete deliverables target the end-user and
community audiences (an OSSF tooling overview that places each project on
both axes); the TAC and Governing Board outputs likely share the same
higher-level overview plus one TAC/Board-specific summary of coverage gaps
and needs-review debt. Ideally this should include two sets of diagrams: one
that takes the SLSA threats diagram
(https://slsa.dev/spec/v1.2/images/supply-chain-threats.svg) and aligns it
with working groups and technical initiatives, plus four pillar diagrams
covering Secure Production, Secure Distribution, Secure Consumption, and a
fourth pillar for policy, education, and meta concerns like inclusivity."

## Clarifications

### Session 2026-06-08

- Q: How should the Stewardship pillar decide which records to include? →
  A: Strict persona-axis transpose. The Stewardship pillar contains
  exactly the records whose persona axis includes `other`. Education-
  heavy or inclusivity-focused records whose persona axis is
  `software-producer` (e.g., Best Practices WG) appear on the Secure
  Production pillar, not on Stewardship. The sparseness of the
  Stewardship pillar is itself an intended architectural signal — if
  more records belong there, the right fix is to update those records'
  persona arrays during curation, not to bend the pillar definition.
- Q: Which SLSA threats-taxonomy version should the initial threat-
  mappings data layer pin to? → A: **SLSA v1.2**, matching the URL
  referenced in the feature input
  (`https://slsa.dev/spec/v1.2/images/supply-chain-threats.svg`). The
  schema's `slsa_version` field defaults to `"v1.2"`; refreshing to a
  later version is a deliberate curator action, not an automatic
  upgrade.
- Q: Should the threat-mappings data contain a record for every SLSA
  threat (including uncovered ones) or only for threats with at least
  one OSSF mitigation? → A: **Every threat gets a record**. Threats
  with no OSSF mitigation carry an empty `mitigations: []` array. This
  makes coverage gaps a first-class fact in the data layer rather than
  implicit-by-absence, lets the diagram generator enumerate the canonical
  threat list by reading the directory, and makes the "every threat
  covered by the diagram" assertion in SC-007 machine-checkable via the
  same count assertion pattern used for SC-001 in feature 001.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - End users and the community can see an OSSF tooling overview from the data (Priority: P1)

An OSSF newcomer (end user or community contributor) wants to know what
projects the foundation offers and where each one sits in the supply-chain
lifecycle and persona model. Today they have to read individual project
READMEs and infer relationships. They want a single page derived from the
machine-readable corpus that lists every project, its current status, its
SDLC-axis placement(s), its persona-axis placement(s), and the working group
that stewards it.

**Why this priority**: This is the widest audience and the lowest-effort
deliverable. The end-user and community audiences overlap heavily, and a
single overview can serve both per Principle IV's "no redundant
audience-symmetric documents" rule. Without this story, the feature delivers
no immediately visible value; with it, the architecture's payoff becomes
concrete.

**Independent Test**: A reader who has never seen the corpus can open the
generated overview, see all 25 OSSF projects classified on both axes with
their stewarding working group, and reach an authoritative upstream source
within two clicks. The overview is byte-identical when regenerated from a
clean checkout.

**Acceptance Scenarios**:

1. **Given** the corpus contains 25 project records, **When** the generator
   runs, **Then** the generated end-user/community overview lists exactly 25
   projects, each with name, status, SDLC stages, persona placements, and
   stewarding working group identifier.
2. **Given** the overview declares `audiences: [end-user, community]`,
   **When** an auditor reads the front matter, **Then** the audience list is
   present and machine-readable.
3. **Given** the overview is regenerated on a clean checkout, **When** the
   output is compared to the committed version, **Then** the two are byte-
   identical (CI deterministic-generation check passes).

---

### User Story 2 - The TAC and Governing Board can see coverage gaps and review debt (Priority: P2)

A TAC member or Governing Board member needs a roll-up view of the
ecosystem's state: how many projects are at each maturity level, which SDLC
stages and persona categories have thin coverage, and how much review debt
(`needs-review` classifications) is outstanding. Today they would have to
manually traverse the corpus; the generated summary makes the state legible
at a glance.

**Why this priority**: TAC and Governing Board reviewers are the audiences
whose decisions most directly benefit from machine-aggregated views. They
overlap enough that a single summary can serve both per Principle IV. This
story unlocks the corpus's value at the governance layer once the end-user
overview (US1) establishes the read pattern.

**Independent Test**: A TAC member can open the generated summary and within
five minutes answer: (a) how many projects sit at each maturity level; (b)
which SDLC stages have the fewest covering projects; (c) how many
`needs-review` entries exist and which records they belong to; (d) which
projects still have `stewarded_by: unknown`. None of these answers require
opening any individual YAML record.

**Acceptance Scenarios**:

1. **Given** the corpus contains 21 confirmed and 4 unknown stewardships,
   **When** the TAC/Board summary is generated, **Then** it reports those
   counts and lists the four unknown-stewardship projects by name.
2. **Given** the corpus contains 44 `needs-review` classifications, **When**
   the summary is generated, **Then** it reports the count broken down by
   axis (sdlc_stages, personas, stewarded_by) and links to each entry.
3. **Given** the summary declares `audiences: [tac, governing-board]`,
   **When** an auditor reads the front matter, **Then** the audience list
   is present.
4. **Given** the summary is regenerated, **When** compared to the committed
   version, **Then** the two are byte-identical.

---

### User Story 3 - A SLSA-aligned threats diagram shows where OSSF efforts mitigate each threat (Priority: P3)

A community contributor or TAC member familiar with the SLSA supply-chain
threats taxonomy wants to see, for each canonical threat (A: producer
compromise, B: source code modification, C: build environment compromise,
D: dependencies / external builds, E: package compromise, etc.), which
OSSF working groups, projects, and initiatives address it. Today the SLSA
threats diagram exists in isolation; overlaying OSSF coverage onto it makes
gaps and overlaps visible.

**Why this priority**: This is the highest-payoff visualisation for the
governance audiences (TAC, Governing Board) because it directly answers
"where does the OSSF have coverage and where does it have gaps?" against an
industry-standard threat model. It is lower priority than US1/US2 because it
requires a new data layer (threat→mitigation mapping) that doesn't exist in
feature 001's corpus.

**Independent Test**: A reader can open the generated SLSA-aligned diagram,
see each SLSA v1.x threat as a labelled region, see which OSSF projects /
working groups overlay each region, and verify the mapping by reading the
corresponding entries in `data/threat-mappings/`. Threats with zero OSSF
coverage are visibly distinguished from threats with coverage.

**Acceptance Scenarios**:

1. **Given** the SLSA v1.x threats taxonomy is mirrored into
   `data/threat-mappings/`, **When** the diagram is generated, **Then**
   every SLSA threat appears as a distinct labelled element in the diagram.
2. **Given** a project or working group is mapped to a threat, **When** the
   diagram is generated, **Then** the project/WG name appears as an overlay
   on or beside that threat element.
3. **Given** a threat has no OSSF coverage, **When** the diagram is
   generated, **Then** that threat element is visibly distinguished (e.g.,
   different colour, "(no coverage)" annotation).
4. **Given** the diagram is regenerated, **When** compared to the committed
   SVG, **Then** the two are byte-identical.

---

### User Story 4 - Four pillar diagrams transpose the corpus onto persona-axis pillars (Priority: P3)

Producer-audience, distributor-audience, consumer-audience, and
governance/policy-audience views of the corpus each need their own visual
summary that organises projects and working groups by what those audiences
actually care about. The four pillars are: **Secure Production** (producers
+ source/build stages), **Secure Distribution** (distributors +
distribution stage), **Secure Consumption** (consumers + consumer +
dependencies stages), and **Stewardship** (the `other` persona — policy,
education, inclusivity, governance bodies). Each pillar's diagram presents
the records that align with that pillar's persona-axis value, organised by
SDLC stage.

**Why this priority**: The four pillars are a direct transpose of the
corpus's two-axis structure and provide a complementary view to US1/US2's
flat lists and US3's threat-aligned view. They turn the persona axis into
visual organising principles, which is the most natural mental model for
non-developer audiences.

**Independent Test**: A reader can open the Secure Production diagram and
see only records carrying `software-producer` on the persona axis, organised
by SDLC stage. Same for the other three pillars. Records carrying multiple
persona values appear on multiple pillar diagrams. The four diagrams
collectively cover every project and working-group record at least once.

**Acceptance Scenarios**:

1. **Given** the corpus contains 25 project records and 12 working-group
   records, **When** the four pillar diagrams are generated, **Then** every
   record appears on at least one pillar diagram.
2. **Given** a record carries two persona-axis values, **When** the pillar
   diagrams are generated, **Then** the record appears on each corresponding
   pillar's diagram.
3. **Given** the Stewardship pillar covers the `other` persona, **When**
   the diagram is generated, **Then** it includes the OpenSSF TAC, the
   Governing Board, and any project carrying `other` (e.g., Gemara, BEAR).
4. **Given** the four diagrams are regenerated, **When** compared to the
   committed SVGs, **Then** the four are byte-identical.

---

### Edge Cases

- A project record carries `upstream_status: unknown` (formation-stage):
  generated outputs MUST display it with a clear "in formation" annotation
  rather than treating it as a typo or omitting it.
- A project record carries `stewarded_by: unknown`: the end-user/community
  overview MUST show "unknown (needs-review)" rather than dropping the
  stewardship column for that row.
- A classification carries `status: needs-review`: every generated output
  MUST visibly distinguish needs-review entries from confirmed entries (the
  reader should never silently treat curator inference as confirmed fact).
- The SLSA threats taxonomy changes upstream (new SLSA version): the
  threat-mappings data layer MUST pin to a specific SLSA version so a
  regeneration produces stable output until the curator deliberately
  refreshes the pin.
- A new project is added under `data/projects/` but no threat mappings exist
  yet: the SLSA-aligned diagram MUST still generate cleanly (the new project
  simply doesn't appear in the diagram until mappings are added).
- A pillar diagram has zero records (extremely unlikely with the current
  corpus but possible for a sparse persona): the diagram MUST still generate
  with an explicit "no records in this pillar yet" message rather than
  failing or producing an empty file.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Generation MUST be deterministic — the same input data and
  generator code MUST produce byte-identical output on any clean checkout.
- **FR-002**: Generation MUST be runnable from a clean checkout via a single
  documented command (in line with constitution Principle V).
- **FR-003**: CI MUST verify on every pull request that committed outputs
  under `docs/generated/` match a fresh regeneration; mismatches block
  merge.
- **FR-004**: Every generated output MUST declare its target audience(s)
  using the canonical set `{end-user, community, tac, governing-board}` in
  a machine-readable front matter (or equivalent metadata).
- **FR-005**: Multiple audiences MAY share an output where the content is
  appropriate; the generator MUST NOT produce per-audience duplicate files
  whose content is substantially the same.
- **FR-006**: Every fact appearing in any generated output MUST be traceable
  to a record under `data/` — no facts may exist only in the generator
  source code or in human-authored prose injected at generation time.
- **FR-007**: Generated outputs MUST land under `docs/generated/`; the
  generator MUST NOT modify, overwrite, or delete files outside that
  directory.
- **FR-008**: The first deliverable MUST be an end-user/community OSSF
  tooling overview (Markdown) listing every project record with name,
  upstream status, SDLC-axis placement(s), persona-axis placement(s), and
  stewarding working group reference.
- **FR-009**: The second deliverable MUST be a TAC/Governing-Board summary
  (Markdown) reporting maturity-level counts, axis coverage gaps, and the
  full `needs-review` and `stewarded_by: unknown` backlogs.
- **FR-010**: The third deliverable MUST be a SLSA-aligned threats diagram
  (SVG) showing each SLSA supply-chain threat overlaid with the OSSF
  projects and working groups that address it; threats with zero OSSF
  coverage MUST be visually distinguished. The diagram MUST enumerate every
  threat present in `data/threat-mappings/` (one record per threat, per
  FR-014); zero-coverage threats are records whose `mitigations` array is
  empty, not records that are omitted from the data layer.
- **FR-011**: The fourth deliverable MUST be a set of four pillar diagrams
  (SVG) — Secure Production, Secure Distribution, Secure Consumption, and
  Stewardship — each presenting the records aligned with that pillar's
  persona-axis value, organised by SDLC stage. Pillar membership is a
  strict transpose of the persona axis: a record appears on a pillar if
  and only if its `personas` array contains that pillar's corresponding
  persona-axis value (`software-producer` → Secure Production,
  `software-distributor` → Secure Distribution, `software-consumer` →
  Secure Consumption, `other` → Stewardship). The generator MUST NOT
  apply keyword heuristics, curator-opinion overrides, or additional
  inclusion criteria; if a record belongs on a different pillar, the
  remedy is to update its `personas` array in the data layer.
- **FR-012**: Every generated output MUST visibly distinguish
  `needs-review` classifications from `confirmed` classifications so a
  reader never mistakes curator inference for upstream-verified fact.
- **FR-013**: The generator MUST gracefully handle records with
  `upstream_status: unknown` and `stewarded_by: unknown` rather than
  failing or omitting them.
- **FR-014**: A new data type `data/threat-mappings/<threat-id>.yml`
  introduced by this feature MUST validate against a versioned JSON Schema
  added to `schemas/` and MUST pin to SLSA threats-taxonomy **v1.2** in
  v1 of this feature. Subsequent SLSA versions require a deliberate
  curator-driven re-pin (new data records or a schema-level version bump),
  not an automatic upgrade. The data layer MUST contain exactly one record
  per SLSA v1.2 threat; records for threats with no current OSSF
  mitigation carry an empty `mitigations: []` array rather than being
  omitted. The corpus-lint script MUST assert that the count of records in
  `data/threat-mappings/` equals the pinned `SLSA_V1_2_THREAT_COUNT`
  constant.
- **FR-015**: The generator MUST NOT depend on network access at runtime;
  all source data, including the SLSA threats taxonomy, MUST live under
  `data/` so that generation is reproducible offline (in line with
  constitution Principle V's "reproducible from clean checkout" rule).

### Key Entities *(include if feature involves data)*

- **Output**: A generated artifact (e.g., a Markdown file, an SVG diagram).
  Attributes: relative path under `docs/generated/`, declared target
  audience(s) from the canonical set, generator identifier (which generator
  produced it), generated-from manifest (which data records contributed to
  this output).
- **Generator**: A process that produces one or more Outputs from records
  under `data/`. Attributes: identifier, declared target Outputs, declared
  source data scope (which subdirectories under `data/` it reads).
- **ThreatMapping**: A record under `data/threat-mappings/<id>.yml` that
  maps a single SLSA threat (identified by SLSA version + threat code) to
  zero or more OSSF records (project ids or working-group ids) that
  mitigate it. Attributes: stable threat id (e.g., `slsa-v1.2-a1`),
  `slsa_version` (pinned to `"v1.2"` in v1 of this feature), threat label,
  threat description, `mitigations` array of record references (may be
  empty for threats with no current OSSF coverage), per-mitigation status
  (confirmed / needs-review) with notes, source citations. One record per
  SLSA v1.2 threat — uncovered threats are represented by records with
  `mitigations: []`, never by absent files.
- **Pillar**: One of the four corpus views — `secure-production`,
  `secure-distribution`, `secure-consumption`, `stewardship`. Each pillar
  corresponds to a persona-axis value: `software-producer`,
  `software-distributor`, `software-consumer`, `other` respectively.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of generated outputs declare their target audience(s)
  using the canonical four-audience enum.
- **SC-002**: 100% of facts appearing in any generated output are traceable
  to a record under `data/` (verified by a generator-side lint that asserts
  no string in any output references content not present in the data).
- **SC-003**: CI's deterministic-generation check passes — committed
  outputs match a fresh regeneration byte-for-byte.
- **SC-004**: Full generation completes in under 30 seconds on a developer
  laptop on the current corpus (25 projects + 12 working groups + initial
  threat mappings).
- **SC-005**: The end-user/community overview lists all 25 project records
  with their SDLC and persona placements and stewardship.
- **SC-006**: The TAC/Governing-Board summary lists all 44 (or current
  count) `needs-review` entries and all 4 (or current count) `unknown`
  stewardship entries.
- **SC-007**: The SLSA-aligned diagram covers every threat in the pinned
  SLSA threats taxonomy version (zero threats silently omitted), and every
  threat-to-OSSF mapping is independently verifiable from the
  `data/threat-mappings/` records. Machine-checked: the corpus-lint
  invariant `len(data/threat-mappings/*.yml) == SLSA_V1_2_THREAT_COUNT`
  must hold, mirroring the SC-001 coverage assertion pattern from feature
  001.
- **SC-008**: The four pillar diagrams collectively include every project
  and working-group record at least once; no record is silently dropped.
- **SC-009**: A reader unfamiliar with the corpus can, by reading only the
  end-user/community overview, name three OSSF projects targeting a chosen
  SDLC stage (e.g. `build`) within two minutes.

## Assumptions

- Markdown is the primary text-output format for v1; HTML output is
  explicitly deferred to a future feature, but the generator's design SHOULD
  not preclude an HTML emitter being added later.
- Diagram output format is SVG for v1, since SVG is text-diffable in PRs
  and the deterministic-generation check works naturally on SVG. PNG or
  rasterised exports are deferred.
- Generated outputs are checked into the repository under `docs/generated/`
  (rather than built only in CI). This makes them visible in PR diffs and
  reduces the cost of reading the docs without running the generator
  locally. CI verifies the committed outputs match a fresh regeneration.
- The SLSA threats taxonomy is mirrored into this repo's data layer (as
  `data/threat-mappings/` records pinned to a SLSA version) rather than
  fetched live at generation time. This satisfies FR-015 (no network at
  runtime) and gives the curator control over the version cadence.
- The four-pillar model maps one-to-one with the persona-axis enum from the
  constitution: `software-producer` → Secure Production,
  `software-distributor` → Secure Distribution, `software-consumer` →
  Secure Consumption, `other` → Stewardship. No persona-axis values are
  added or removed by this feature.
- The end-user and community audiences share an OSSF tooling overview
  output; the TAC and Governing Board audiences share a separate
  governance-roll-up output. The SLSA-aligned diagram and the four pillar
  diagrams serve all four audiences (their content does not vary by
  audience). This pattern keeps total output count low while serving all
  four audiences per Principle IV.
- Threat-mapping records are human-curated (just like project records); the
  generator does not infer threat mitigations automatically. Initial
  curation of the SLSA mappings is part of this feature's implementation.
- Records that the curator cannot confidently classify on the SLSA threats
  taxonomy are flagged with `status: needs-review` and a note, exactly as
  in the project and working-group schemas. The audit and `--list-needs-
  review` tooling from feature 001 extends to cover the new record type.
- The OSSF Security Architecture meeting notes document (the source-doc
  inventory from feature 001) is not consumed at generation time; this
  feature reads only from `data/` and `schemas/`.
