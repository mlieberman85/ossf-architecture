# Phase 1 Data Model: Audience-Driven Document and Diagram Generation

This document is the human-readable companion to the new JSON Schema in
`contracts/`. It also describes the in-memory entities the generator
materialises but does not persist (Output, Pillar) — these have no
schema because they live only in Python during generation.

Field-name conventions: lowercase `snake_case`. Identifier conventions:
kebab-case, matching the existing record types.

## New on-disk type: ThreatMapping (`threat-mapping.schema.json`)

Lives in `data/threat-mappings/<id>.yml`. One record per SLSA threat in
the pinned taxonomy version.

| Field | Type | Required | Notes |
|---|---|---|---|
| `id` | string (kebab-case) | yes | Stable identifier; equals the filename stem. Convention: `slsa-<version>-<code>`, e.g. `slsa-v1-2-a1`. |
| `slsa_version` | enum | yes | Currently `"v1.2"`. Adding a future version means a new batch of records, not editing existing ones. |
| `threat_code` | string | yes | The threat letter+number from SLSA, e.g. `A1`, `B3`, `C`, `D`. Free-form within a string to accommodate SLSA's mixed letter/letter+number scheme. |
| `label` | string | yes | Short, human-readable name (≤ 120 chars). E.g. "Submit unauthorized change". |
| `description` | string | yes | One-paragraph description of the threat (≤ 1000 chars). Quoted or paraphrased from SLSA spec; cite. |
| `mitigations` | array of `mitigation_ref` | yes (may be `[]`) | OSSF records that address the threat. Empty array = zero current OSSF coverage (a first-class fact per the spec's Session 2026-06-08 clarification, not implicit absence). |
| `sources` | array of `source_citation` | yes, ≥ 1 | At least the SLSA spec URL anchoring this threat code. Other sources may justify specific mitigations. |

### `mitigation_ref` (object)

```yaml
ref: string           # required; an `id` from data/projects/ or data/working-groups/
status: enum          # required; "confirmed" | "needs-review"
note: string          # required if status: needs-review; explains the inference
sources: array        # optional; per-mitigation citations beyond the record-level sources
```

`ref` MUST resolve to an existing project or working-group record. The
literal string `unknown` is NOT permitted here (unlike `stewarded_by` on
project records); if a threat has no OSSF mitigation, the entire
`mitigations` array is empty.

### Cross-record invariants (enforced by `scripts/lint_corpus.py`)

1. **Count assertion** (mirrors SC-001 from feature 001):
   `len(data/threat-mappings/*.yml) == SLSA_V1_2_THREAT_COUNT`. The
   constant is pinned in `scripts/lint_corpus.py` alongside
   `SOURCE_DOC_ENUM_COUNT`. Bump only when intentionally re-pinning.

2. **Referential integrity**: every `mitigations[*].ref` value MUST
   match exactly one file under `data/projects/<ref>.yml` or
   `data/working-groups/<ref>.yml`.

3. **No `unknown` mitigation refs**: the lint rejects records that
   list `mitigations[*].ref: unknown`. Use an empty array instead.

4. **No duplicate `threat_code` within a `slsa_version`**: two records
   with `slsa_version: v1.2` and identical `threat_code` are
   disallowed.

### Example

```yaml
# yaml-language-server: $schema=../../schemas/threat-mapping.schema.json
id: slsa-v1-2-a1
slsa_version: v1.2
threat_code: A1
label: Submit unauthorized change
description: >-
  An attacker introduces a malicious change to the source repository,
  either by compromising a maintainer account or by exploiting a missing
  code review gate.
mitigations:
  - ref: scorecard
    status: confirmed
    sources:
      - url: https://scorecard.dev/
        description: Scorecard's Branch-Protection and Code-Review checks
          directly target this threat.
  - ref: best-practices-badge
    status: needs-review
    note: Badge criteria around review and contributor management address
      parts of A1; mapping not directly stated upstream.
  - ref: gittuf
    status: confirmed
    sources:
      - url: https://gittuf.dev/
        description: TUF-style signatures on Git refs prevent unauthorized
          ref updates.
sources:
  - url: https://slsa.dev/spec/v1.2/threats
    description: SLSA v1.2 supply-chain threats taxonomy; canonical
      enumeration of A1.
    retrieved: '2026-06-08'
```

## In-memory entities (no schema; generator-internal)

These are materialised by the generator from on-disk records; they do
not live as YAML and are not validated by JSON Schema.

### Output

A single generated artefact about to be written under `docs/generated/`.

| Field | Type | Notes |
|---|---|---|
| `path` | string | Relative to repo root, e.g. `docs/generated/overview.md` |
| `audiences` | set of canonical audience strings | One or more of `end-user`, `community`, `tac`, `governing-board` |
| `generated_by` | string | Module identifier, e.g. `scripts/generators/overview.py` |
| `format` | enum | `markdown` or `svg` |
| `body` | string | The fully-rendered file contents |
| `front_matter` | dict | Audiences + provenance; serialised into the body |

### Pillar

Static configuration for the four pillar diagrams.

| Pillar id | Display name | Persona-axis value | Member rule |
|---|---|---|---|
| `secure-production` | Secure Production | `software-producer` | Records whose `personas[*].value` includes `software-producer` |
| `secure-distribution` | Secure Distribution | `software-distributor` | Records whose `personas[*].value` includes `software-distributor` |
| `secure-consumption` | Secure Consumption | `software-consumer` | Records whose `personas[*].value` includes `software-consumer` |
| `stewardship` | Stewardship | `other` | Records whose `personas[*].value` includes `other` |

This mapping is constants in `scripts/generators/pillars.py`. Adding a
fifth pillar is impossible without first amending the constitution's
persona-axis enum (Principle II, MAJOR bump).

### Generator

A Python callable in `scripts/generators/<name>.py` exposing a single
`render(records) -> list[Output]` function. The dispatcher in
`scripts/generate.py` loads records once, then invokes each generator
selected by `--target`.

## Audience declaration in generated outputs

Both Markdown and SVG outputs declare their target audiences in
machine-readable metadata (FR-004):

**Markdown** (YAML front matter at the top of the file):

```markdown
---
audiences: [end-user, community]
generated_by: scripts/generators/overview.py
---

# OSSF Tooling Overview
…
```

**SVG** (`<metadata>` block as the first child of `<svg>`):

```xml
<svg xmlns="http://www.w3.org/2000/svg" …>
  <metadata>
    <audiences>end-user community tac governing-board</audiences>
    <generated_by>scripts/generators/slsa_threats.py</generated_by>
    <slsa_version>v1.2</slsa_version>
  </metadata>
  …
</svg>
```

A small assertion in the verify-generated path checks that every
committed output declares at least one canonical audience.

## What this data layer deliberately does *not* model (yet)

- HTML or raster outputs (FR-001 mandates markdown + SVG only in v1).
- Per-record-per-threat coverage matrices beyond the SLSA taxonomy.
  Other threat models (NIST SSDF, OWASP, etc.) would each need their
  own record type if and when added.
- Cross-output linking (e.g., the overview pointing into the SLSA
  diagram). Adding it is a generator-template concern that doesn't
  affect the data layer.
- Time-series of threat-mapping changes; we record only current state
  with a `retrieved` date on the supporting citation.

Future features may extend the schema with additional fields or new
record types without touching the existing ones, subject to the
schema-versioning rules in the constitution.
