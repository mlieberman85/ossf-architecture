# Feature Specification: Initial OSSF Architecture Data Corpus

**Feature Branch**: `001-initial-data-corpus`

**Created**: 2026-06-03

**Status**: Draft

**Input**: User description: "I want to create some initial data around this
architecture. I want to fetch the various list of projects:
https://docs.google.com/document/d/1-nHXMqvWNzgOxAq08O8Wu2BTHz0U60yBoAklrJAMaRc/edit?tab=t.0
-- I also want to look at the various openssf docs and repors like ossf/tac to
build up a corpus of info and where they fit in."

## Clarifications

### Session 2026-06-03

- Q: What is the scope of non-project records in v1? → A: Projects + working
  groups + committees (the TAC and the Governing Board are explicitly
  catalogued as `committee`-type records via the existing working-group
  schema). OSSF deliverables and reports (e.g., SLSA spec, Concise Guide)
  are *not* records in v1; they may appear only as source citations on
  other records.
- Q: When does the `dependencies` SDLC axis value apply? → A: Reserved for
  records whose *central concern* is supply-chain dependency management
  (e.g., vulnerability data, dependency analysis, dependency verification,
  dependency update tooling). Records that touch dependencies only
  tangentially MUST NOT be tagged `dependencies`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Seed the catalog from the canonical OSSF project list (Priority: P1)

A repository maintainer needs to bootstrap the architecture with a structured
catalog of all OSSF projects so that every subsequent piece of work — diagrams,
audience documents, gap analysis — has a single, machine-readable starting
point. The maintainer wants to use the OSSF-maintained Google Doc
("Open Source Security Foundation - Projects") as the authoritative inventory,
then produce one structured record per project that captures basic metadata
(name, status, stewarding working group), a link back to the source, and an
initial placement on both architecture axes (SDLC stage and persona category).

**Why this priority**: Without this baseline, nothing else in the architecture
project can be produced or reviewed. This story is the minimum viable
deliverable — a complete, classified catalog of OSSF projects in the repo's
data layer, conforming to the constitution's "machine-readable source of
truth" and "two-axis classification" principles.

**Independent Test**: After completing this story, a reviewer can open the
repository, locate the data directory, see one record per OSSF project from
the source list, confirm each record validates against the schema, and confirm
each record carries both an SDLC and a persona classification plus a link to
the upstream source. No diagrams or generated outputs are required to validate
the story; the data itself is the deliverable.

**Acceptance Scenarios**:

1. **Given** the source Google Doc lists N OSSF projects, **When** the seeding
   work is complete, **Then** the data layer contains N project records, each
   with a stable identifier, a name, a status, at least one SDLC-axis value,
   at least one persona-axis value, and a link to the source entry.
2. **Given** a project record exists, **When** a validator runs against the
   data, **Then** the record passes schema validation with no missing required
   fields.
3. **Given** a reviewer reads any project record, **When** they follow the
   `source` link, **Then** they reach an authoritative OSSF page (the source
   doc entry, a project repo, a working group page, or equivalent) that
   substantiates the record's claims.

---

### User Story 2 - Surface working groups, committees, and structural context (Priority: P2)

A community contributor or TAC member wants to see how projects relate to the
broader OSSF organisational structure — working groups, SIGs, committees, and
high-level reports such as those maintained in `ossf/tac` — because a project
in isolation is hard to place. The contributor needs the corpus to include
these structural entities and to link projects to the groups that steward
them, so the resulting architecture map reflects governance lineage and not
just project names.

**Why this priority**: Knowing *where a project sits in the OSSF structure* is
what makes the two-axis map useful, especially for the TAC and Governing
Board audiences. Without structural records, the catalog is a flat list and
the "Other" persona category (governance, advocacy, policy) is unpopulated.
This story remains independent of US1: even without structural records, US1
delivers a usable project catalog.

**Independent Test**: A reviewer can locate records for OSSF working
groups/committees in the data layer; pick a project record; confirm the
project record references the working group that stewards it (or marks the
relationship as unknown); and confirm working-group records carry their own
two-axis classification.

**Acceptance Scenarios**:

1. **Given** the source repositories and pages describe a set of OSSF working
   groups and committees, **When** the seeding work is complete, **Then** the
   data layer contains one record per identified working group or committee,
   each with a stable identifier, name, type (working group / committee /
   SIG / other), and source link.
2. **Given** a project record exists, **When** the stewarding working group is
   identifiable from upstream sources, **Then** the project record references
   the working group by its stable identifier; if not identifiable, the
   reference field carries an explicit "unknown" value rather than being
   omitted.
3. **Given** a working group record exists, **When** schema validation runs,
   **Then** the record carries both an SDLC-axis placement and a persona-axis
   placement, even if those placements are broad (e.g., persona `other` for
   governance committees).

---

### User Story 3 - Record provenance and review status for every assertion (Priority: P3)

A reviewer (TAC member, working group lead, or community contributor) wants to
see, for every classification or relationship in the corpus, where the
information came from and how confident the curator was. Some placements will
be obvious from upstream descriptions; others will be inferred. The reviewer
needs records to expose this difference so corrections can be made quickly
and the corpus can mature over time without silently absorbing inaccurate
guesses.

**Why this priority**: Provenance and confidence are what makes the corpus
trustworthy at the TAC/Governing-Board level. Without them, reviewers cannot
distinguish "documented fact" from "curator inference" and the data layer
becomes opaque. This story is lower priority than US1/US2 because the catalog
is still usable without it, but the corpus is significantly less reviewable.

**Independent Test**: A reviewer can pick any classification on any record,
see which source(s) support that classification, and see a status flag
indicating whether the classification is `confirmed` (directly stated upstream)
or `needs-review` (inferred by the curator). The flag must be filterable so
that the reviewer can list every `needs-review` entry in one query.

**Acceptance Scenarios**:

1. **Given** a record carries a non-trivial classification (an axis placement
   or a working-group reference), **When** a reviewer inspects the record,
   **Then** they can see at least one source citation supporting that
   classification.
2. **Given** the curator was unable to find a direct upstream statement
   supporting a placement, **When** the record is written, **Then** the
   placement is flagged `needs-review` with a short note explaining the
   inference.
3. **Given** the corpus contains a mix of confirmed and needs-review entries,
   **When** a reviewer asks for the list of items needing review, **Then** the
   list can be produced from the data alone, without reading any prose.

---

### Edge Cases

- A project listed in the Google Doc is no longer active or has been
  archived: the record MUST still be created, with a status field reflecting
  the upstream state (e.g., `archived`, `sandbox`, `graduated`), and MUST NOT
  be silently omitted.
- A project clearly spans multiple SDLC stages (e.g., a tool used in both
  `build` and `distribution`): the record MUST list all applicable stages
  rather than picking one arbitrarily.
- A project's stewarding working group cannot be determined from upstream
  sources: the working-group reference MUST be explicitly recorded as
  unknown (with `needs-review` flag) rather than left blank.
- The source Google Doc contains entries that are not OSSF projects per se
  (e.g., links, headings, deprecated rows): the curator MUST skip them and
  record the skip rationale so a later reviewer understands why an entry was
  excluded.
- The source Google Doc is updated upstream after seeding: this is expected
  and acceptable for the initial corpus; ongoing synchronisation is out of
  scope for this feature (see Assumptions).
- Two records would collide on identifier (e.g., a project renamed upstream):
  identifiers MUST remain stable, and a separate `aliases` field captures
  prior names rather than minting a new identifier.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The data layer MUST contain one record per OSSF project listed
  in the source Google Doc, excluding entries that the curator explicitly
  marks as not-a-project.
- **FR-002**: The data layer MUST contain one record per identified OSSF
  working group, committee, or SIG referenced by the source list or by
  authoritative OSSF repositories (e.g., `ossf/tac`). This explicitly
  includes the OSSF TAC and the OSSF Governing Board as `committee`-type
  records. OSSF deliverables and reports (e.g., SLSA specifications,
  Concise Guide) are NOT records in v1; they may appear only as source
  citations on other records.
- **FR-003**: Every project record MUST carry a stable identifier that does
  not change when the project's human-readable name changes; prior names MUST
  be retained as aliases.
- **FR-004**: Every project record and every working-group/committee record
  MUST be classified on the SDLC axis using one or more of the values
  `producer`, `source`, `build`, `distribution`, `consumer`, `dependencies`.
  The `dependencies` value is reserved for records whose central concern is
  supply-chain dependency management (vulnerability data, dependency
  analysis, dependency verification, dependency update tooling); records
  that touch dependencies only tangentially MUST NOT be tagged
  `dependencies`.
- **FR-005**: Every project record and every working-group/committee record
  MUST be classified on the persona axis using one or more of the values
  `software-producer`, `software-distributor`, `software-consumer`, `other`.
- **FR-006**: Every record MUST link to at least one authoritative upstream
  source (the source Google Doc entry, the project repository, a working
  group page, or an equivalent OSSF page).
- **FR-007**: Project records MUST reference their stewarding working group
  or committee by stable identifier when the relationship is determinable
  from upstream sources, and MUST explicitly record `unknown` otherwise.
- **FR-008**: Every classification or relationship MUST be marked with a
  status of either `confirmed` (directly supported by an upstream statement)
  or `needs-review` (inferred by the curator), and `needs-review` entries
  MUST carry a short inference note.
- **FR-009**: All records MUST validate against a single versioned schema
  kept in the repository; records that fail validation MUST NOT be merged.
- **FR-010**: A reviewer MUST be able to enumerate every `needs-review`
  classification across the corpus from the data alone (no prose scanning).
- **FR-011**: Records for projects in non-active upstream states (archived,
  graduated, sandbox, etc.) MUST be created with a status field reflecting
  the upstream state rather than being omitted from the corpus.
- **FR-012**: When the curator chooses to exclude a source-list entry (e.g.,
  it is a section heading or a non-OSSF link), the exclusion MUST be
  recorded with a brief rationale so future curators can audit the decision.

### Key Entities *(include if feature involves data)*

- **Project**: An OSSF-recognised project listed in the source inventory.
  Attributes: stable identifier, current name, aliases, upstream status
  (sandbox / incubating / graduated / archived / other), SDLC-axis
  placement(s), persona-axis placement(s), stewarding-group reference (or
  `unknown`), one or more source links, per-classification status
  (`confirmed` / `needs-review`) with inference notes.
- **WorkingGroup / Committee / SIG**: An OSSF organisational unit referenced
  by projects or by structural docs. Attributes: stable identifier, name,
  type (working-group / committee / SIG / other), SDLC-axis placement(s),
  persona-axis placement(s), one or more source links, per-classification
  status.
- **SourceCitation**: A pointer to an upstream OSSF page or document
  substantiating a record or a specific classification within a record.
  Attributes: URL, short description of what the source establishes, optional
  retrieval date.
- **ExclusionRecord**: A note that a particular entry in the source inventory
  was deliberately excluded from the corpus. Attributes: the excluded entry's
  text or location, the rationale for exclusion, the date of the decision.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of OSSF projects listed in the source Google Doc are
  represented in the data layer by exactly one record (counting projects
  flagged as excluded as represented via an ExclusionRecord).
- **SC-002**: 100% of records (projects + working groups + committees)
  validate against the corpus schema with zero validation errors.
- **SC-003**: 100% of records carry at least one SDLC-axis value, at least
  one persona-axis value, and at least one source link.
- **SC-004**: Every classification across the corpus is tagged either
  `confirmed` or `needs-review`, with no untagged classifications remaining.
- **SC-005**: A reviewer can list every `needs-review` classification across
  the corpus in under one minute, working from the data files alone.
- **SC-006**: At least 60% of project records have their stewarding working
  group identified (i.e., not `unknown`), reflecting the depth of upstream
  documentation; the remainder are explicitly `unknown` rather than blank.
- **SC-007**: A new reviewer unfamiliar with the corpus can, by reading a
  single record and following its source links, independently confirm or
  challenge each of that record's classifications within 10 minutes.

## Assumptions

- The source Google Doc is publicly readable; if access becomes restricted,
  the curator falls back to authoritative OSSF repositories
  (`ossf/tac`, individual project READMEs, OSSF website pages) as the primary
  inventory.
- The initial seeding is a human-curated effort; automation may assist
  (e.g., scripts that fetch upstream pages or pre-fill structural fields)
  but classifications and exclusions are author-reviewed before merge.
- Ongoing synchronisation between the corpus and upstream sources is out of
  scope for this feature; this feature delivers a point-in-time seed only.
  Subsequent features will address refresh cadence.
- "OSSF projects" includes projects at all maturity levels (sandbox,
  incubating, graduated) and any archived projects still listed for historical
  completeness, unless the upstream source has explicitly removed them.
- Generated documents (the audience-facing outputs described by the
  constitution) are out of scope for this feature; this feature delivers the
  data and schema that those generators will later consume.
- OSSF deliverables and reports (e.g., SLSA specs, Concise Guide) are out
  of scope as records in v1; a future feature may introduce a dedicated
  record type for them.
- Stable identifiers for projects and working groups are minted by the
  curator at first ingestion using a deterministic naming convention; the
  exact convention is a downstream design decision and does not affect this
  spec.
- The schema referenced by FR-009 is created as part of this feature's
  implementation; it does not need to pre-exist.
