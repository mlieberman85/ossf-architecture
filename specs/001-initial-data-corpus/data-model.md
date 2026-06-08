# Phase 1 Data Model: Initial OSSF Architecture Data Corpus

This document is the human-readable companion to the JSON Schemas in
`contracts/`. The schemas are authoritative; this document explains the
shape and intent. Field-name conventions: lowercase `snake_case`.

## Shared definitions (`common.schema.json`)

### `sdlc_stage` (enum)

One of:

- `producer` — work performed before code enters a source repo (developer
  workstation tooling, identity, training, threat modelling)
- `source` — the source repository and the practices around it (branch
  protection, code review, secret scanning, repository hygiene)
- `build` — build systems, compilation, transformation pipelines, SLSA
  provenance generation
- `distribution` — packaging, signing, registries, release distribution
- `consumer` — installation, verification, and runtime consumption by
  downstream users (manufacturers, end users)
- `dependencies` — the recursive loop: every consumer is the producer of
  another supply chain. **Curator rule**: apply this value only to records
  whose *central concern* is supply-chain dependency management
  (vulnerability data, dependency analysis, dependency verification,
  dependency update tooling). Records that merely touch dependencies in
  passing MUST NOT be tagged `dependencies`; this preserves the axis's
  filtering signal.

### `persona` (enum)

One of:

- `software-producer` — maintainers, contributors, individual developers
- `software-distributor` — package forges, source forges (npm, PyPI,
  Maven Central, GitHub, GitLab)
- `software-consumer` — manufacturers (commercial vendors that integrate
  open source) and end users (orgs deploying software)
- `other` — governance, risk and compliance, advocacy, policy

### `source_citation` (object)

```yaml
url: string (required, URI)
description: string (required, ≤ 200 chars) — what this source establishes
retrieved: string (optional, ISO date YYYY-MM-DD) — when fetched
```

### `classified_value` (object) — used wherever a classification appears

```yaml
value: <enum-value> (required)
status: "confirmed" | "needs-review" (required)
note: string (optional, ≤ 500 chars) — required when status is "needs-review"
sources: array of source_citation (optional, at least one strongly recommended)
```

This wrapper is what makes provenance machine-listable (SC-005): a single
`jq`-style traversal over the corpus can collect every `classified_value`
with `status: needs-review`.

## Entity: Project (`project.schema.json`, lives in `data/projects/<id>.yml`)

| Field | Type | Required | Notes |
|---|---|---|---|
| `id` | string (kebab-case) | yes | Stable identifier; equal to the filename stem |
| `name` | string | yes | Current canonical name |
| `aliases` | string[] | no | Prior names; never includes `name` |
| `upstream_status` | enum | yes | `sandbox` \| `incubating` \| `graduated` \| `archived` \| `unknown` |
| `summary` | string | yes | One-sentence description (≤ 280 chars) |
| `sdlc_stages` | array of `classified_value` (value = `sdlc_stage`) | yes, ≥ 1 | All applicable stages |
| `personas` | array of `classified_value` (value = `persona`) | yes, ≥ 1 | All applicable personas |
| `stewarded_by` | string \| "unknown" | yes | Either a working-group `id` or the literal string `unknown` |
| `stewarded_by_status` | "confirmed" \| "needs-review" | yes | Provenance for the stewardship link |
| `stewarded_by_note` | string | no | Required when `stewarded_by_status: needs-review` |
| `sources` | array of `source_citation` | yes, ≥ 1 | Record-level sources (project repo, charter, doc entry) |

**Validation rules**:

- `id` MUST match `^[a-z0-9][a-z0-9-]*[a-z0-9]$`
- `sdlc_stages` MUST contain at least one item; duplicate `value`s
  prohibited
- `personas` MUST contain at least one item; duplicate `value`s prohibited
- Every `classified_value` with `status: needs-review` MUST carry a `note`
- `stewarded_by_note` is required iff `stewarded_by_status: needs-review`
- `stewarded_by` resolves via cross-record check (in
  `scripts/lint_corpus.py`): must equal `unknown` or match an existing
  `data/working-groups/<id>.yml`

**Example**:

```yaml
# yaml-language-server: $schema=../../schemas/project.schema.json
id: scorecard
name: Scorecard
aliases:
  - OpenSSF Scorecard
upstream_status: graduated
summary: >-
  Automated checks for a number of supply-chain security heuristics on
  a project's source repository, producing a score and report.
sdlc_stages:
  - value: source
    status: confirmed
    sources:
      - url: https://github.com/ossf/scorecard
        description: Project README describes repository-targeted checks
  - value: build
    status: needs-review
    note: Some checks (signed releases, packaging) cross into build/dist
    sources:
      - url: https://github.com/ossf/scorecard/blob/main/docs/checks.md
        description: Checks list includes release-related controls
personas:
  - value: software-producer
    status: confirmed
    sources:
      - url: https://github.com/ossf/scorecard
        description: Documentation aimed at project maintainers
stewarded_by: working-group-best-practices
stewarded_by_status: confirmed
sources:
  - url: https://github.com/ossf/scorecard
    description: Project repository
```

## Entity: WorkingGroup / Committee / SIG (`working-group.schema.json`, lives in `data/working-groups/<id>.yml`)

| Field | Type | Required | Notes |
|---|---|---|---|
| `id` | string (kebab-case) | yes | Stable identifier; equal to the filename stem |
| `name` | string | yes | Current canonical name |
| `aliases` | string[] | no | Prior names |
| `type` | enum | yes | `working-group` \| `committee` \| `sig` \| `other` |
| `summary` | string | yes | One-sentence description (≤ 280 chars) |
| `sdlc_stages` | array of `classified_value` (value = `sdlc_stage`) | yes, ≥ 1 | Broad placements acceptable |
| `personas` | array of `classified_value` (value = `persona`) | yes, ≥ 1 | Governance entities are typically `other` |
| `sources` | array of `source_citation` | yes, ≥ 1 | Charter, governance doc, WG home page |

**Validation rules**: same id-pattern, classified-value, and `needs-review`
rules as Project.

**State transitions**: none. Records do not encode lifecycle workflow; the
upstream status is whatever the upstream source says today.

## Entity: ExclusionRecord (`exclusion.schema.json`, lives in `data/exclusions/<id>.yml`)

Captures source-list entries the curator deliberately did not catalogue
(e.g., section headings, broken links, non-OSSF references).

| Field | Type | Required | Notes |
|---|---|---|---|
| `id` | string (kebab-case) | yes | Stable identifier; equal to the filename stem |
| `excluded_text` | string | yes | Verbatim or near-verbatim excerpt of the entry as it appears in the source |
| `source` | `source_citation` | yes | Where the excluded entry was found |
| `reason` | string | yes | Why it was excluded (≤ 500 chars) |
| `decided_on` | string (ISO date) | yes | Date of the curator's decision |

**Validation rules**: id-pattern as above. No two ExclusionRecords may
share an `id`.

## Cross-record invariants (enforced by `scripts/lint_corpus.py`)

These cannot be expressed in JSON Schema alone:

1. **Referential integrity**: every `project.stewarded_by` value other
   than `unknown` MUST match exactly one `data/working-groups/<id>.yml`.
2. **Identifier uniqueness across types**: an `id` may not appear in
   more than one of `data/projects/`, `data/working-groups/`,
   `data/exclusions/`.
3. **Source-list coverage (SC-001)**: the count of projects + exclusions
   referencing the source Google Doc MUST equal the number of doc entries
   (verified by a one-time count assertion encoded in the lint script;
   updated when the source-doc entry count changes).
4. **`needs-review` discoverability (SC-005)**: the script supports a
   `--list-needs-review` flag that emits one line per `needs-review`
   classification across the corpus, in under one minute on a developer
   laptop.

## What the data layer deliberately does *not* model (yet)

- Audience-facing document outputs (covered by a later feature; Principle
  IV requires the audience set to be declared by the generator, not
  hard-coded into project records).
- Inter-project dependencies or tool-to-project usage edges.
- Time-series upstream status changes; we record only the current
  status with a `retrieved` date on the supporting citation.
- Maturity model criteria; out of scope.

Future features may extend the schemas with `$ref`-ed additional fields
or new record types without touching the existing ones, subject to the
schema-versioning rules in the constitution.
