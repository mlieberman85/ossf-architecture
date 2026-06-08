<!--
SYNC IMPACT REPORT
==================
Version change: 1.0.0 → 1.1.0
Bump rationale: MINOR — materially expanded Principle II (Two-Axis
Classification) with canonical value definitions for every SDLC axis value.
The expansion crisps up what each stage covers (the **system** at that
stage plus the **project's instance in that system**) and explicitly
flags that purely governance/policy records currently use `producer`
as a shoehorn, with a `governance` value noted as a future-amendment
candidate. No principle removed, no enum value added or removed, no
governance rule changed. Triggered by a curator-side analysis (2026-06-08)
that surfaced "producer = catchall" drift in the corpus.

Modified principles:
- II. Two-Axis Classification (NON-NEGOTIABLE): added per-value SDLC
  definitions; persona axis untouched.

Added sections: none.
Removed sections: none.

Templates requiring updates:
- ✅ .specify/templates/plan-template.md — no edits required; references
  the constitution generically.
- ✅ .specify/templates/spec-template.md — no edits required.
- ✅ .specify/templates/tasks-template.md — no edits required.
- ✅ .specify/templates/checklist-template.md — no edits required.
- ⚠ specs/001-initial-data-corpus/data-model.md — has SDLC stage
  descriptions that pre-date the constitution canonical definitions;
  a brief note added pointing readers at the constitution as the
  authoritative source.

Data follow-ups in this same change set:
- 4 project records lose `producer` from their `sdlc_stages` because
  the refined `producer` definition (engineer + workstation) does not
  fit them: security-insights, minder, oss-crs, gemara. All four
  retain `source` (and any other applicable stages).

Previous SYNC IMPACT REPORT (v1.0.0):
- Initial ratification. All template placeholders replaced with
  concrete, project-specific principles and governance; first
  canonical version. Principles I–V named and bodies authored;
  Data & Schema Standards, Contribution & Review Workflow, and
  Governance sections filled.

Follow-up TODOs: a dedicated SDLC value for governance / cross-cutting
records (TAC, Governing Board, BEAR, Global Cyber Policy) is flagged as
a future amendment but not adopted in v1.1.0.
-->

# OSSF Architecture Constitution

## Core Principles

### I. Machine-Readable Source of Truth

All architectural facts — OSSF projects, working groups, tools, deliverables,
SDLC placements, and persona mappings — MUST live in structured, machine-readable
data files (YAML or JSON) under a designated data directory. Generated documents,
diagrams, and tables MUST be derived from this data. No fact may appear in a
published output that is not traceable to a record in the data.

**Rationale**: Multiple audiences (End Users, Community, TAC, Governing Board)
must receive consistent, regenerable views. Treating prose as primary causes
drift; treating data as primary makes every view a deterministic function of one
source.

### II. Two-Axis Classification (NON-NEGOTIABLE)

Every catalogued OSSF effort MUST be classified along both axes:

1. **SDLC axis**: one or more of `producer`, `source`, `build`, `distribution`,
   `consumer`, `dependencies`. Each value covers both the **system** at that
   lifecycle stage and the **project's instance in that system**. Multi-stage
   placement is permitted but MUST be explicit, not implied. The canonical
   value definitions are:

   - `producer` — the engineer and their workstation, plus the project as it
     exists in the engineer's development environment. Includes developer
     identity, dev-tool and IDE security, local secrets hygiene, training,
     and the project-level practices a maintainer adopts on their own
     environment. Records here MUST address something the engineer does or
     installs directly; project-level governance that lives in the repo
     belongs under `source` instead.
   - `source` — the source repository and the SCM platform that hosts it
     (e.g., GitHub, GitLab). Includes branch protection, code review,
     repo-level signing, repository hygiene, and platform-level security
     features. Project metadata files that ship in the repo (e.g., a
     Security Insights file) sit here, not under `producer`.
   - `build` — the CI/CD infrastructure and the project's build configuration
     running on it. Includes build provenance, isolation, attestation, and
     the signing of build outputs.
   - `distribution` — the artifact registry and the project's published
     artifacts in that registry, plus distribution-level policy. Includes
     registry security, package integrity, and release channels.
   - `consumer` — the end-user environment and the project as it runs for
     downstream users. Includes installation, verification at use, and
     runtime consumption.
   - `dependencies` — the recursive loop: every consumer is the producer of
     another supply chain. Reserved for records whose *central concern* is
     supply-chain dependency relationships (vulnerability data, SBOM
     analysis, dependency verification, dependency-update tooling). Records
     that touch dependencies only tangentially MUST NOT be tagged here.

   Records that don't fit any of these stages (purely governance or policy
   work — e.g., the TAC, the Governing Board, the Global Cyber Policy WG)
   currently take `producer` as the least-bad fit. Adding a dedicated
   `governance` or `meta` SDLC value is a future-amendment candidate but
   has not yet been adopted.

2. **Persona axis**: one or more of `software-producer`,
   `software-distributor`, `software-consumer`, `other` (governance, risk,
   compliance, advocacy, policy).

Entries missing either axis MUST fail schema validation and MUST NOT be merged.

**Rationale**: The architecture's value is locating things consistently in two
dimensions. Optional placement collapses the model back into an unstructured
list.

### III. Schema-Validated, Versioned Data

All data files MUST validate against a versioned schema stored in the
repository. Schema changes MUST be versioned using semantic versioning and
accompanied by a migration note describing how existing data must adapt.
Continuous integration MUST run schema validation on every pull request and
block merges on failure.

**Rationale**: Downstream generators and consumers depend on stable shapes.
Silent schema drift breaks generated outputs and erodes trust in the data.

### IV. Audience-Driven Output Generation

Generated documents MUST declare their target audience(s) from the canonical
set: `end-user`, `community`, `tac`, `governing-board`. Audiences MAY share an
output when the content is appropriate for each; a new document MUST NOT be
produced solely to give every audience its own file. Audience declarations are
part of the generator configuration and are versioned alongside the data.

**Rationale**: The four audiences have overlapping needs. Symmetrically
generating four documents for every topic creates noise and maintenance burden;
right-sized outputs serve readers better.

### V. Reproducible Generation & Attributable Sources

Document and diagram generation MUST be deterministic and runnable from a clean
checkout via a single documented command. Outputs that are checked into the
repository MUST be byte-stable across runs, and CI MUST verify that committed
outputs match a fresh generation. Every data record referencing an external
OSSF artifact MUST link to an authoritative upstream source (project repo,
charter, working group page, or equivalent).

**Rationale**: The architecture is a map of the OSSF ecosystem, not a fork of
its facts. Reproducibility lets any contributor or reviewer regenerate the
picture; attribution preserves provenance and keeps the map honest as the
upstream ecosystem changes.

## Data & Schema Standards

The data layer is the contract for everything else in this repository.

- Data files MUST use a single, declared serialization format (YAML or JSON);
  mixing formats within the same dataset is prohibited.
- Each entity (project, working group, tool, deliverable, output document) MUST
  carry a stable identifier that does not change when human-readable fields
  change.
- Schemas MUST be human-readable, kept in a `schemas/` directory (or equivalent
  declared location), and referenced from every conformant data file.
- Free-form prose fields MUST be limited to descriptive content; classification
  data (axes, audiences, identifiers, links) MUST be enumerable values
  validated by the schema, never free text.
- Breaking schema changes (field removal, type narrowing, enum value removal)
  require a MAJOR schema bump and corresponding migration of existing data in
  the same change set.

## Contribution & Review Workflow

- Changes to data, schemas, generators, or constitution principles MUST flow
  through pull requests; direct pushes to the main branch are prohibited.
- Every pull request that modifies data or schemas MUST pass schema validation
  and the deterministic-generation check in CI before merge.
- Pull requests that change generator behavior MUST include a regenerated
  output snapshot demonstrating the effect, and reviewers MUST diff the
  snapshot, not only the generator code.
- Reviewers SHOULD confirm two-axis classification (Principle II) is correct
  and that any external links (Principle V) resolve at review time.
- Substantive changes to scope — adding a new audience, a new SDLC stage, or a
  new persona category — require constitution amendment (see Governance) and
  cannot be introduced via a data-only PR.

## Governance

This constitution supersedes ad-hoc conventions and tooling defaults. Where a
template, script, or generator conflicts with a principle here, the principle
wins and the conflicting artifact MUST be updated.

**Amendment procedure**: Amendments are proposed via pull request modifying
this file. The PR description MUST state the version bump (MAJOR / MINOR /
PATCH) and rationale, and MUST list every dependent template or document that
needs aligned changes. An amendment merges only when those dependent changes
are either included in the same PR or explicitly deferred with a tracked
follow-up.

**Versioning policy**: This constitution uses semantic versioning.

- **MAJOR**: Removing a principle, redefining a principle in a backward-
  incompatible way, or removing/renaming a governance rule.
- **MINOR**: Adding a new principle, adding a new mandatory section, or
  materially expanding existing guidance.
- **PATCH**: Wording clarifications, typo fixes, or non-semantic refinements
  that do not change what the document requires.

**Compliance review**: Every pull request MUST be reviewed for compliance with
the principles. Reviewers SHOULD explicitly note which principles a non-trivial
PR exercises. Any deviation from a principle MUST be justified in the PR
description and accepted by a maintainer; unjustified deviations block merge.
Periodic audits of the data and generated outputs against this constitution
SHOULD be performed at least quarterly.

**Version**: 1.1.0 | **Ratified**: 2026-06-03 | **Last Amended**: 2026-06-08
