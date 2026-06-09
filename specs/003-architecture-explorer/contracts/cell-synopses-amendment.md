# Schema amendment: `cell_synopses` (feature 003)

Adds an optional `cell_synopses` array to project and working-group
records. The shared element type lives in
`schemas/common.schema.json` so both record types reference one
source of truth.

This document is the contract; the runtime schemas in `schemas/` are
the authoritative implementation.

## Additions to `schemas/common.schema.json` ($defs)

```json
{
  "cell_synopsis": {
    "type": "object",
    "additionalProperties": false,
    "required": ["sdlc_stage", "persona", "synopsis", "status"],
    "properties": {
      "sdlc_stage": { "$ref": "#/$defs/sdlc_stage" },
      "persona": { "$ref": "#/$defs/persona" },
      "synopsis": {
        "type": "string",
        "minLength": 1,
        "maxLength": 500
      },
      "status": { "$ref": "#/$defs/classification_status" },
      "note": {
        "type": "string",
        "minLength": 1,
        "maxLength": 500
      },
      "sources": {
        "type": "array",
        "items": { "$ref": "#/$defs/source_citation" }
      }
    },
    "allOf": [
      {
        "if": {
          "properties": { "status": { "const": "needs-review" } },
          "required": ["status"]
        },
        "then": { "required": ["note"] }
      }
    ]
  }
}
```

## Additions to `schemas/project.schema.json` (properties)

```json
{
  "cell_synopses": {
    "type": "array",
    "items": { "$ref": "common.schema.json#/$defs/cell_synopsis" }
  }
}
```

## Additions to `schemas/working-group.schema.json` (properties)

Same as the project schema addition. Identical element type via
`common.schema.json#/$defs/cell_synopsis`.

## Title bumps

Both runtime schemas' `title` strings bump from `(v1)` to `(v1.1)` to
mark the additive expansion. The schema set version is tracked in the
schemas themselves (as feature 002 established); no separate version
file exists.

## Cross-record invariants (enforced by `scripts/lint_corpus.py`)

JSON Schema cannot express these:

1. **Anchored placement** (FR-007): every `cell_synopses` entry's
   `sdlc_stage` MUST be in the record's own `sdlc_stages[*].value`,
   and its `persona` MUST be in `personas[*].value`. Detached
   synopses are rejected.
2. **No duplicate (stage, persona) pair within a record**: two
   `cell_synopses` entries on the same record with identical
   `(sdlc_stage, persona)` are rejected. Curators consolidate.
3. **Note required for needs-review**: defence-in-depth in case the
   schema's `allOf` is bypassed.

## Backwards compatibility

The `cell_synopses` array is optional on both record types. Records
without the array continue to validate and continue to render in the
site using the FR-006 fallback (record-level `summary` + "(no
cell-specific synopsis curated yet)" indicator). No existing record
files need editing.
