# Phase 1 Data Model — Categories, Relationships, and Artifact Records

This document defines the entity-level shapes for feature 005. The
ground truth is the JSON Schemas under `schemas/` once implemented; this
file is the human-readable companion.

> **Backward compatibility**: every existing project and working-group
> record continues to validate unmodified. All additions below are
> optional on existing kinds.

---

## 1. Shared definitions in `schemas/common.schema.json`

### 1.1 `$defs.category`

A single category value drawn from a closed enum.

| Field | Type    | Notes                                 |
|-------|---------|---------------------------------------|
| —     | string  | `enum: [specification, tooling, best-practices, framework, service, data-source, education, governance]` |

### 1.2 `$defs.relationship_kind`

The directed-edge verb.

| Field | Type   | Notes                                          |
|-------|--------|------------------------------------------------|
| —     | string | `enum: [implements, produces, consumes, extends, superseded-by]` |

### 1.3 `$defs.relationship`

A typed edge from the embedding record to another record in the corpus.

| Field    | Type     | Required | Notes                                                                 |
|----------|----------|----------|-----------------------------------------------------------------------|
| kind     | string   | yes      | `$ref: relationship_kind`                                             |
| target   | string   | yes      | `$ref: identifier` — must resolve to another record's `id` (lint).    |
| status   | string   | yes      | `$ref: classification_status` — `needs-review` or `confirmed`.        |
| sources  | array    | yes      | `minItems: 1`, each `$ref: source_citation`. Mirrors SDLC/persona rule.|
| note     | string   | no       | Optional free-form prose; 1–2 sentences.                              |

### 1.4 Identifier reservation

The identifier `artifact` is **reserved** and may not be used as either
a record `id` or a persona enum value. Lint enforces this.

---

## 2. Additions to the project schema (`schemas/project.schema.json`)

Title bumps from `(v1.1)` → `(v1.2)`. Two new optional properties:

| Property      | Type   | Required | Notes                                                              |
|---------------|--------|----------|--------------------------------------------------------------------|
| categories    | array  | no       | items `$ref: common#/$defs/category`. `uniqueItems: true`.        |
| relationships | array  | no       | items `$ref: common#/$defs/relationship`. `uniqueItems` not enforced by schema — duplicate (kind, target) handled by lint with a clearer error message. |

No properties removed. No types narrowed. No enum values removed.

## 3. Additions to the working-group schema (`schemas/working-group.schema.json`)

Identical additions to the project schema. Title bumps to `(v1.2)`.

---

## 4. New artifact schema (`schemas/artifact.schema.json`)

Title: `(v1.2)`. A full schema for the new record kind.

| Property            | Type    | Required | Notes                                                                |
|---------------------|---------|----------|----------------------------------------------------------------------|
| id                  | string  | yes      | `$ref: common#/$defs/identifier`. Globally unique across all kinds.  |
| name                | string  | yes      | Display name.                                                        |
| summary             | string  | yes      | 1–3 sentences.                                                       |
| sources             | array   | yes      | `minItems: 1`, each `$ref: common#/$defs/source_citation`.           |
| aliases             | array   | no       | List of strings.                                                     |
| categories          | array   | no       | items `$ref: common#/$defs/category`.                                |
| sdlc_stages         | array   | no       | items `$ref: common#/$defs/classified_sdlc_value`.                    |
| personas            | array   | no       | items `$ref: common#/$defs/classified_persona_value`.                |
| cell_synopses       | array   | no       | items `$ref: common#/$defs/cell_synopsis`. Same shape as project/WG. |
| relationships       | array   | no       | items `$ref: common#/$defs/relationship`.                            |

Notably absent (intentional):

- No `upstream_status`, `stewarded_by`, `stewarded_by_status`,
  `stewarded_by_note` — those are project-specific.
- No `type` — that's working-group-specific.

**Lint-enforced invariants on artifact records** (not expressible in
JSON Schema alone):

- If `sdlc_stages` is present, `personas` must also be present (and
  vice versa). Records that declare one without the other fail lint
  (FR-011).
- The anchored-placement invariant from feature 003 (its FR-007) applies:
  for any `cell_synopses[i]`, both `cell_synopses[i].sdlc_stage` ∈
  `sdlc_stages` and `cell_synopses[i].persona` ∈ `personas`.
- A `needs-review` cell_synopsis must carry a non-empty `note` (same
  invariant as project/WG).

---

## 5. Lint invariants added to `scripts/lint_corpus.py`

### 5.1 Relationship integrity (added across all kinds)

1. **Target resolution**: every `relationships[i].target` must equal
   the `id` of an existing record in the loaded corpus (project, WG,
   or artifact). Unresolved targets fail lint with the error format:
   `relationship target unresolved: <record-id>.relationships[<n>] → <target>`.
2. **No self-edges**: `relationships[i].target != record.id`. Failure
   format: `self-relationship: <record-id>.relationships[<n>]`.
3. **No duplicate (kind, target)**: within a single record's
   `relationships`, the tuple `(kind, target)` must be unique. Failure
   format: `duplicate relationship: <record-id> has multiple <kind> → <target>`.
4. **superseded-by acyclicity**: union of `kind: superseded-by` edges
   across all records must form a DAG. DFS cycle detection; failure
   format: `superseded-by cycle: <id1> → <id2> → ... → <id1>`.
5. **extends warning on cycle**: cycles among `kind: extends` edges
   warn but do not fail. Warning format: `extends cycle (warning): <id1> → ... → <id1>`.

### 5.2 Artifact placement consistency

1. **Both-or-neither placement**: if an artifact has any of
   {`sdlc_stages`, `personas`} non-empty, the other must also be
   non-empty. Failure format:
   `artifact placement incomplete: <id> has <sdlc_stages|personas> but not the other`.
2. **Global id uniqueness**: artifact ids must not collide with any
   project, working-group, exclusion, or threat-mapping id. Failure
   format: `artifact id collision: <id> already used by <other-kind>`.

### 5.3 Lint OK-line counts

Lint's success summary line grows from:

```
OK: 25 projects, 12 working-groups, 25 sources, 54 threat-mappings, 115 cell-synopses
```

to (numbers indicative):

```
OK: 25 projects, 12 working-groups, 6 artifacts, 25 sources, 54 threat-mappings, 115 cell-synopses, 47 relationships, 36 categories
```

The new counts (`artifacts`, `relationships`, `categories`) come from
aggregating across all record kinds.

---

## 6. Site runtime data shape additions (`data.json`)

The `data.json` payload from feature 003 has three top-level keys:
`manifest`, `personas`, `sdlc_stages`, `records`. This feature adds two
keys at top level and three per-record keys.

### 6.1 Top-level additions

| Key          | Type  | Notes                                                                 |
|--------------|-------|-----------------------------------------------------------------------|
| categories   | array | The 8 enum values with display labels. Same shape as `personas`: `[{value, display}, ...]` sorted by `value`. |
| relationship_kinds | array | The 5 verbs with reader-facing display strings (outgoing + incoming forms — see §6.3). Sorted by `kind`. |

### 6.2 Per-record additions (on every record in `records[]`)

| Key            | Type  | Notes                                                                |
|----------------|-------|----------------------------------------------------------------------|
| categories     | array | The record's `categories` (omitted if absent from YAML).             |
| relationships  | array | The record's outgoing edges, sorted by `(kind, target)`. Each entry: `{kind, target, status, sources, note?}`. |
| incoming       | array | **Precomputed** reverse-edge index — one entry per inbound edge from another record. Each entry: `{kind, source_id, status, sources, note?}`. Sorted by `(kind, source_id)`. |

For records of kind `artifact` (records also gain `kind: "artifact"` in
addition to the existing `project` / `working-group`).

### 6.3 Verb display strings

To keep the JS dumb, the generator emits both the outgoing and incoming
display forms in `relationship_kinds`:

| kind            | outgoing_display    | incoming_display     |
|-----------------|---------------------|----------------------|
| implements      | "implements"        | "implemented by"     |
| produces        | "produces"          | "produced by"        |
| consumes        | "consumes"          | "consumed by"        |
| extends         | "extends"           | "extended by"        |
| superseded-by   | "superseded by"     | "supersedes"         |

---

## 7. Gap report `docs/generated/gaps.md`

A derived document. Not curated; never edited by hand. Sections in
fixed order:

1. **Specifications without implementing tooling** — records with
   `categories` including `specification`, where no other record has
   an `implements` edge whose `target` equals the spec's id. One entry
   per missing implementation, sorted by spec id.
2. **Artifacts with producers but no consumers** — artifact records
   where ≥1 record `produces` them but 0 records `consume` them.
   Sorted by artifact id.
3. **Artifacts with consumers but no producers** — symmetric. Sorted
   by artifact id.
4. **Tools with no modelled artifact flow** — records with `categories`
   including `tooling`, where the record itself has zero `produces` or
   `consumes` edges. Sorted by record id.

Each entry is a Markdown bullet of the form:

```
- **<display-name>** — <one-line "why flagged" hint>. Source: [<id>.yml](../../data/<kind>/<id>.yml) · Detail: [explorer](./site/index.html#<persona>/<id>)
```

For artifacts without placement, the explorer link uses
`#artifact/<id>` per FR-022b.

Sections with zero entries render `_No gaps detected._` to keep the
document shape stable for diffability (FR-025).

---

## 8. Example records (illustrative)

### 8.1 An artifact with placement

```yaml
id: slsa-provenance
name: SLSA Provenance
summary: |
  Cryptographically attested record of how a software artifact was
  built, including the build platform, source revision, and build
  parameters.
sources:
  - title: SLSA provenance specification
    url: https://slsa.dev/spec/v1.0/provenance
categories: [specification]
sdlc_stages:
  - value: build
    status: needs-review
    sources:
      - title: SLSA build track
        url: https://slsa.dev/spec/v1.0/build-track
personas:
  - value: software-producer
    status: needs-review
    sources:
      - title: SLSA build track
        url: https://slsa.dev/spec/v1.0/build-track
```

### 8.2 An existing project gaining relationships and categories

```yaml
id: slsa
name: SLSA
# ...existing fields unchanged...
categories: [specification, best-practices]
relationships:
  - kind: produces
    target: slsa-provenance
    status: confirmed
    sources:
      - title: SLSA provenance specification
        url: https://slsa.dev/spec/v1.0/provenance
    note: |
      Conforming SLSA build-track implementations produce SLSA
      Provenance attestations.
```

### 8.3 An artifact without placement (relationship-only)

```yaml
id: in-toto-attestation
name: in-toto Attestation
summary: |
  The signed-envelope format SLSA Provenance and other supply-chain
  attestations ship in.
sources:
  - title: in-toto attestation framework
    url: https://github.com/in-toto/attestation
categories: [specification]
# No sdlc_stages / personas — relationship-only artifact (FR-022a case b)
# Reachable via #artifact/in-toto-attestation
```
