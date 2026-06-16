# Contract — Schema Amendments

This contract specifies the **schema diff** that lands in `schemas/`
under this feature. Implementation MUST match this shape; deviations
require updating this document.

## 1. `schemas/common.schema.json` — additive `$defs`

Title bumps from `(v1.1)` → `(v1.2)`.

```json
{
  "$defs": {
    "category": {
      "type": "string",
      "enum": [
        "specification",
        "tooling",
        "best-practices",
        "framework",
        "service",
        "data-source",
        "education",
        "governance"
      ]
    },
    "relationship_kind": {
      "type": "string",
      "enum": [
        "implements",
        "produces",
        "consumes",
        "extends",
        "superseded-by"
      ]
    },
    "relationship": {
      "type": "object",
      "additionalProperties": false,
      "required": ["kind", "target", "status", "sources"],
      "properties": {
        "kind": { "$ref": "common.schema.json#/$defs/relationship_kind" },
        "target": { "$ref": "common.schema.json#/$defs/identifier" },
        "status": { "$ref": "common.schema.json#/$defs/classification_status" },
        "sources": {
          "type": "array",
          "minItems": 1,
          "items": { "$ref": "common.schema.json#/$defs/source_citation" }
        },
        "note": { "type": "string", "minLength": 1 }
      }
    }
  }
}
```

The existing `$defs.identifier`, `$defs.classification_status`,
`$defs.source_citation`, `$defs.classified_sdlc_value`,
`$defs.classified_persona_value`, and `$defs.cell_synopsis` are
**unchanged**.

## 2. `schemas/project.schema.json` — additive properties

Title bumps from `(v1.1)` → `(v1.2)`. Two new optional properties:

```json
{
  "properties": {
    "categories": {
      "type": "array",
      "uniqueItems": true,
      "items": { "$ref": "common.schema.json#/$defs/category" }
    },
    "relationships": {
      "type": "array",
      "items": { "$ref": "common.schema.json#/$defs/relationship" }
    }
  }
}
```

No `required` change. All existing properties keep their current
shapes.

## 3. `schemas/working-group.schema.json` — identical additions

Same diff as the project schema. Title bumps to `(v1.2)`.

## 4. `schemas/artifact.schema.json` — new schema

Full file. Title `OSSF Architecture Artifact (v1.2)`.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "OSSF Architecture Artifact (v1.2)",
  "type": "object",
  "additionalProperties": false,
  "required": ["id", "name", "summary", "sources"],
  "properties": {
    "id": { "$ref": "common.schema.json#/$defs/identifier" },
    "name": { "type": "string", "minLength": 1 },
    "summary": { "type": "string", "minLength": 1 },
    "aliases": {
      "type": "array",
      "items": { "type": "string", "minLength": 1 }
    },
    "sources": {
      "type": "array",
      "minItems": 1,
      "items": { "$ref": "common.schema.json#/$defs/source_citation" }
    },
    "categories": {
      "type": "array",
      "uniqueItems": true,
      "items": { "$ref": "common.schema.json#/$defs/category" }
    },
    "sdlc_stages": {
      "type": "array",
      "items": { "$ref": "common.schema.json#/$defs/classified_sdlc_value" }
    },
    "personas": {
      "type": "array",
      "items": { "$ref": "common.schema.json#/$defs/classified_persona_value" }
    },
    "cell_synopses": {
      "type": "array",
      "items": { "$ref": "common.schema.json#/$defs/cell_synopsis" }
    },
    "relationships": {
      "type": "array",
      "items": { "$ref": "common.schema.json#/$defs/relationship" }
    }
  }
}
```

Explicitly absent: `upstream_status`, `stewarded_by`,
`stewarded_by_status`, `stewarded_by_note`, `type`.

## 5. Validation pipeline change in `scripts/validate.sh`

Add one new loop after the existing project / WG / threat-mapping
loops:

```sh
# Validate artifact records
if [ -d "${DATA_DIR}/artifacts" ]; then
  find "${DATA_DIR}/artifacts" -name '*.yml' -print0 |
    xargs -0 check-jsonschema --schemafile "${SCHEMA_DIR}/artifact.schema.json"
fi
```

The directory may not exist on a fresh branch, so the `-d` guard keeps
validate idempotent. (`data/artifacts/` ships in this feature.)

## 6. Migration note

This is a **MINOR** schema bump per Principle III. All existing 37
records validate without modification — `categories` and
`relationships` are optional everywhere. No existing data needs to
change to land the schema diff. The migration is purely additive: new
records may use the new fields starting with this feature.
