# Contract — `data.json` Additions

This contract specifies the **diff** to the runtime payload emitted by
`scripts/generators/site.py` into `docs/generated/site/data.json`. The
existing feature 003 shape (keys: `manifest`, `personas`, `sdlc_stages`,
`records`) is preserved unchanged; this feature adds two top-level keys
and three per-record keys.

JSON emission rules from feature 003 still apply: `sort_keys=True`,
`indent=2`, `ensure_ascii=False`, deterministic across runs.

## 1. New top-level keys

### 1.1 `categories`

A sorted list of the 8 category enum values with display labels,
parallel to the existing `personas` key.

```json
{
  "categories": [
    {"value": "best-practices", "display": "Best Practices"},
    {"value": "data-source",    "display": "Data Source"},
    {"value": "education",      "display": "Education"},
    {"value": "framework",      "display": "Framework"},
    {"value": "governance",     "display": "Governance"},
    {"value": "service",        "display": "Service"},
    {"value": "specification",  "display": "Specification"},
    {"value": "tooling",        "display": "Tooling"}
  ]
}
```

Sorted by `value` ascending. The runtime filter chip row iterates over
this list to render chips.

### 1.2 `relationship_kinds`

A sorted list of the 5 verbs with outgoing and incoming display strings.

```json
{
  "relationship_kinds": [
    {"kind": "consumes",      "outgoing_display": "consumes",      "incoming_display": "consumed by"},
    {"kind": "extends",       "outgoing_display": "extends",       "incoming_display": "extended by"},
    {"kind": "implements",    "outgoing_display": "implements",    "incoming_display": "implemented by"},
    {"kind": "produces",      "outgoing_display": "produces",      "incoming_display": "produced by"},
    {"kind": "superseded-by", "outgoing_display": "superseded by", "incoming_display": "supersedes"}
  ]
}
```

Sorted by `kind` ascending.

## 2. Per-record additions

Each entry in `records[]` gains up to three new keys. Records are still
sorted by `id`; this feature adds artifact records to the same array
(keyed by `kind: "artifact"`).

### 2.1 `categories`

Optional. If present in the source YAML, emitted as a sorted list of
strings:

```json
{ "categories": ["best-practices", "specification"] }
```

If absent from the YAML, omitted from `data.json`.

### 2.2 `relationships`

Optional. The record's **outgoing** edges, sorted by `(kind, target)`:

```json
{
  "relationships": [
    {
      "kind": "produces",
      "target": "slsa-provenance",
      "status": "confirmed",
      "sources": [
        {"title": "SLSA provenance specification", "url": "https://slsa.dev/spec/v1.0/provenance"}
      ],
      "note": "Conforming SLSA build-track implementations…"
    }
  ]
}
```

`note` is omitted from the JSON if absent in the source YAML.

### 2.3 `incoming` (precomputed)

Optional. The record's **incoming** edges, computed by the generator
from every other record's `relationships`. One entry per inbound edge,
sorted by `(kind, source_id)`:

```json
{
  "incoming": [
    {
      "kind": "consumes",
      "source_id": "guac",
      "status": "needs-review",
      "sources": [
        {"title": "GUAC docs", "url": "https://docs.guac.sh/"}
      ]
    }
  ]
}
```

Records that have zero incoming edges omit the key entirely.

## 3. Artifact records in `records[]`

Artifact records appear alongside projects and working groups in the
same `records[]` array. Distinguished by `kind: "artifact"`:

```json
{
  "id": "slsa-provenance",
  "name": "SLSA Provenance",
  "kind": "artifact",
  "summary": "Cryptographically attested record of how a software artifact was built…",
  "sources": [
    {"title": "SLSA provenance specification", "url": "https://slsa.dev/spec/v1.0/provenance"}
  ],
  "categories": ["specification"],
  "sdlc_stages": ["build"],
  "personas": ["software-producer"]
}
```

Artifact records that omit `sdlc_stages` and `personas` will not have
those keys in `data.json` and are not rendered in the matrix (per FR-022a).
They remain reachable via relationship links and `#artifact/<id>`.

## 4. Determinism rules

- `categories` and `relationship_kinds` top-level lists sorted by their
  primary key (`value` / `kind`).
- Per-record `categories` sorted alphabetically.
- Per-record `relationships` sorted by `(kind, target)`.
- Per-record `incoming` sorted by `(kind, source_id)`.
- Records still sorted by `id` across the whole `records[]` array.
- Source ordering inside `sources` arrays preserves the order from the
  YAML (curator intent).
