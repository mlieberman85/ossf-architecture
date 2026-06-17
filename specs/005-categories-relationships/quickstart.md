# Quickstart — Categories, Relationships, and Artifact Records

Once the feature ships, here's how a curator and a reader work with
the new facets.

## For curators

### Categorize an existing record

Open the YAML file under `data/projects/` or `data/working-groups/` and
add a `categories` key (multi-valued):

```yaml
id: slsa
# ... existing fields ...
categories: [specification, best-practices]
```

Allowed values: `specification`, `tooling`, `best-practices`,
`framework`, `service`, `data-source`, `education`, `governance`.

### Add a relationship

Edit the *outgoing* end of the edge — the record doing the producing /
consuming / implementing:

```yaml
relationships:
  - kind: produces            # or: consumes, implements, extends, superseded-by
    target: slsa-provenance   # the id of the related record
    status: needs-review      # or: confirmed
    sources:
      - title: SLSA provenance specification
        url: https://slsa.dev/spec/v1.0/provenance
    note: |                   # optional 1-2 sentence rationale
      Conforming SLSA build-track implementations produce SLSA
      Provenance attestations.
```

The reverse direction is auto-computed; you do **not** edit both ends.

### Add a new artifact

Create `data/artifacts/<id>.yml`:

```yaml
id: my-new-artifact
name: Display Name
summary: |
  One- to three-sentence description.
sources:
  - title: Authoritative reference
    url: https://example.org/spec
categories: [specification]   # optional
# Optional placement on the matrix; both keys or neither.
sdlc_stages:
  - value: build
    status: needs-review
    sources:
      - title: ...
        url: ...
personas:
  - value: software-producer
    status: needs-review
    sources:
      - title: ...
        url: ...
```

### Validate and regenerate

```sh
make validate                 # JSON Schema validation across all records
python scripts/lint_corpus.py # Cross-record invariants + counts
make generate                 # Regenerate docs/generated/* (incl. gaps.md and site)
make verify-generated         # Confirm regeneration is byte-stable
```

Lint output now includes artifact and relationship counts:

```
OK: 25 projects, 12 working-groups, 6 artifacts, 25 sources, 54 threat-mappings, 115 cell-synopses, 47 relationships, 36 categories
```

### Common lint failures

| Message | Fix |
|---|---|
| `relationship target unresolved: <id>.relationships[<n>] → <target>` | The target id doesn't match any record. Check spelling, or add the target record first. |
| `self-relationship: <id>.relationships[<n>]` | The record references itself. Remove the edge. |
| `duplicate relationship: <id> has multiple <kind> → <target>` | Two edges with the same `(kind, target)`. Merge or remove one. |
| `superseded-by cycle: <id1> → <id2> → ... → <id1>` | An impossible loop. Decide which direction is correct and drop the wrong edge. |
| `artifact placement incomplete: <id> has sdlc_stages but not personas` | Add the matching `personas` array (or remove the `sdlc_stages` to make it relationship-only). |
| `artifact id collision: <id> already used by project` | Rename the artifact to a unique id. |

## For readers

### Filter the matrix by category

The interactive explorer now has a chip row alongside the persona
switcher. Click one or more chips to narrow the matrix to records
whose `categories` include any selected chip (OR / any-of semantics).
The persona switcher continues to operate independently — change
persona while a category filter is active, and your filter sticks.

The "All" chip clears the filter.

### See how records connect

Open any record's detail dialog. Two new sections appear when the
record participates in edges:

- **Outgoing** — what this record produces, consumes, implements,
  extends, or is superseded by.
- **Incoming** — what other records say about this record (produced by,
  consumed by, implemented by, extended by, supersedes).

Each entry is a link — click to open the related record's detail
dialog.

### Find the structural gaps

Open `docs/generated/gaps.md` (linked from the explorer footer and the
no-JS fallback page). The report lists, in four sections:

1. Specifications that have no implementing tooling in the corpus.
2. Artifacts that have producers but no consumers.
3. Artifacts that have consumers but no producers.
4. Tools that declare no `produces` or `consumes` edges.

This is the **curator + TAC worklist**. Empty sections render
`_No gaps detected._`.

## Smoke test — SC-004

1. From a clean checkout: `make generate && open docs/generated/site/index.html`
2. Switch persona to "Producer".
3. Click the **SLSA** cell entry under the `build` stage.
4. The detail dialog should show:
   - "Categories: Specification · Best Practices"
   - Outgoing: "produces SLSA Provenance"
   - Incoming: "implemented by slsa-github-generator", "implemented by slsa-verifier"
5. Click "SLSA Provenance" in the outgoing list.
6. The dialog should swap to the artifact detail panel, showing
   incoming edges from slsa, slsa-github-generator, slsa-verifier, and
   guac.

If the dialog opens and lists the expected edges, SC-004 passes.
