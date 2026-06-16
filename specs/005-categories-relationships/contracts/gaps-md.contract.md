# Contract — `gaps.md` Output Shape

This contract specifies the byte-stable shape of
`docs/generated/gaps.md`. Implementation MUST match this exactly to
keep the determinism gate green.

## File header

```markdown
# Structural gaps in the OSSF architecture corpus

<!-- generated_by: scripts/generators/gaps.py -->
<!-- audiences: tac, governing-board, community -->

This document is derived from the relationship graph in `data/`. It
lists structural gaps the corpus currently exposes; it is not curated,
and any change here reflects a change in the data.

Sections always render in the same order, even when empty, to keep
diffs informative.
```

## Sections

In fixed order, with fixed headings:

### `## Specifications without implementing tooling`

For every record whose `categories` includes `specification` and that
has no other record declaring `implements` with the spec's `id` as
`target`:

```markdown
- **<display-name>** — no record declares `implements` for this specification. Source: [<id>.yml](../../data/<kind>/<id>.yml) · Detail: [explorer](./site/index.html#<persona-or-artifact>/<id>)
```

Sort by record `id`. If empty:

```markdown
_No gaps detected._
```

### `## Artifacts with producers but no consumers`

For every artifact record with at least one inbound `produces` edge and
zero inbound `consumes` edges:

```markdown
- **<display-name>** — artifact has producers (<producer-count>) but zero consumers. Source: [<id>.yml](../../data/artifacts/<id>.yml) · Detail: [explorer](./site/index.html#<persona-or-artifact>/<id>)
```

Sort by artifact `id`. If empty: `_No gaps detected._`

### `## Artifacts with consumers but no producers`

For every artifact record with at least one inbound `consumes` edge and
zero inbound `produces` edges:

```markdown
- **<display-name>** — artifact has consumers (<consumer-count>) but zero producers. Source: [<id>.yml](../../data/artifacts/<id>.yml) · Detail: [explorer](./site/index.html#<persona-or-artifact>/<id>)
```

Sort by artifact `id`. If empty: `_No gaps detected._`

### `## Tools with no modelled artifact flow`

For every record whose `categories` includes `tooling` and that has
zero outgoing `produces` or `consumes` edges:

```markdown
- **<display-name>** — tool declares no produces/consumes edges; what does it operate on? Source: [<id>.yml](../../data/<kind>/<id>.yml) · Detail: [explorer](./site/index.html#<persona-or-artifact>/<id>)
```

Sort by record `id`. If empty: `_No gaps detected._`

## Hash-route selection rules in links

For each link's `<persona-or-artifact>` placeholder:

1. If the record `kind == "artifact"` and the record has no
   `personas`, use the literal string `artifact`.
2. Otherwise, use the first persona value in the record's `personas`
   list, sorted alphabetically. This makes the link byte-stable across
   regenerations regardless of YAML ordering.

## Footer

```markdown
---

Generated from `data/` by `scripts/generators/gaps.py`. To update the
report, edit the relevant YAML records and run `make generate`.
```

## Determinism

- Sections always present, in the order above, with the same headings.
- Empty sections render the literal `_No gaps detected._` (not omitted).
- Sort order specified per section.
- No timestamps, no random ordering, no environment-dependent paths.
