# Phase 0 Research: Initial OSSF Architecture Data Corpus

The spec contains zero `NEEDS CLARIFICATION` markers, so this file records
the deliberate design decisions made when filling in Technical Context.
Each decision documents the chosen option, the rationale, and the
alternatives rejected.

## Decision 1: Serialization format for records — YAML

**Decision**: All data records are YAML files (`.yml`), one record per
file, with the canonical schema $id referenced via a `# yaml-language-server:
$schema=...` comment at the top.

**Rationale**:

- Constitution Principle I requires "machine-readable" and Principle III
  requires "human-readable" schemas. YAML is the best fit on both axes:
  curators can write it by hand and reviewers can diff it cleanly.
- YAML supports inline comments, which lets curators record short
  rationale notes (e.g., on a `needs-review` classification) inside the
  record without separate metadata fields.
- JSON Schema validates YAML losslessly via `check-jsonschema`, so the
  choice of YAML for data does not preclude JSON-based contracts.

**Alternatives considered**:

- **JSON**: rejected for human-curation ergonomics (no comments, quoting
  noise). Acceptable for the schemas themselves, where the audience is
  tooling, not curators.
- **TOML**: rejected because nested structures (multi-axis arrays, source
  citation lists) are awkward in TOML's table-array model.
- **Markdown with frontmatter**: rejected because the prose body would
  encourage facts to live outside structured fields, violating Principle I.

## Decision 2: Schema language — JSON Schema (draft 2020-12)

**Decision**: Use JSON Schema draft 2020-12 to describe every record type.
Schemas live in `schemas/` at the repository root. Shared definitions
(axis enums, source citation shape, classification status) live in
`common.schema.json` and are `$ref`-ed from the per-type schemas.

**Rationale**:

- JSON Schema is the de-facto standard for declarative data validation,
  has stable tooling across languages, and is already the format every
  downstream generator (whether Python, Node, or Go) will most easily
  consume.
- Draft 2020-12 supports `$dynamicRef` and modern composition, which we
  do not strictly need today but want available as the schema evolves.
- A single shared schema (`common`) lets us bind axis enums to one
  canonical source — the constitution-defined value lists — and changes
  to those enums propagate by `$ref`.

**Alternatives considered**:

- **OpenAPI schemas**: rejected because OpenAPI is structured for HTTP
  APIs, not standalone data, and would add unused machinery.
- **CUE**: powerful but requires the CUE toolchain on every contributor's
  machine; rejected for cost-of-entry vs. value.
- **No schema, README conventions**: rejected outright; directly violates
  Principle III.

## Decision 3: Validator — `check-jsonschema`

**Decision**: Use the Python-based `check-jsonschema` CLI to validate
every YAML file in `data/` against the appropriate schema in `schemas/`.
Invoked from `scripts/validate.sh` and from `.github/workflows/validate.yml`.

**Rationale**:

- `check-jsonschema` reads YAML natively, supports draft 2020-12, and is
  installable via `pip install check-jsonschema` — one dependency, no
  build step.
- It exits non-zero on failure with a precise pointer (`/path/in/file`)
  to the offending field, which is exactly what reviewers want in a PR
  comment.
- The corpus also needs cross-record invariants (e.g., every
  `stewarded_by` must reference an existing working-group id or be the
  literal `unknown`). These are not expressible in JSON Schema and live
  in a separate `scripts/lint_corpus.py` invoked by the same
  `validate.sh` entry point.

**Alternatives considered**:

- **`ajv` (Node)**: a strong validator, but it adds a Node.js dependency
  to a project that otherwise needs none. Rejected for footprint.
- **`jsonschema` (Python lib only, no CLI)**: would require us to author
  our own CLI wrapper; rejected as duplicate work when `check-jsonschema`
  exists.
- **Custom Python validator**: rejected; rolling our own when a maintained
  CLI exists violates the spirit of "simple and reviewable."

## Decision 4: One file per record (vs. one big file per type)

**Decision**: Each Project, WorkingGroup/Committee/SIG, and ExclusionRecord
is a separate YAML file under its type-specific directory
(`data/projects/<id>.yml`, etc.).

**Rationale**:

- PR review benefits enormously: a change touching one project surfaces a
  one-file diff, not a 30-record file with merge-conflict potential.
- Stable identifiers become filenames, making greps and cross-references
  trivial (`grep -r "stewarded_by: securecn" data/`).
- Git blame and `git log -- data/projects/<id>.yml` give per-project
  history without filtering noise.

**Alternatives considered**:

- **One file per type** (e.g., `data/projects.yml` listing all projects):
  rejected because diffs become noisy and merge conflicts likely.
- **Database (SQLite checked in)**: rejected; opaque to PR review,
  violates Principle I's spirit even if technically machine-readable.

## Decision 5: Identifier convention — kebab-case derived from canonical name

**Decision**: Stable identifiers are lowercase kebab-case strings derived
from the project's canonical name at first ingestion (e.g.,
`scorecard`, `oss-vulnerability-guide`, `working-group-best-practices`).
Renames upstream are absorbed via the `aliases` array; the identifier
itself never changes.

**Rationale**:

- Filenames cannot contain spaces or punctuation portably; kebab-case is
  the de-facto convention for URL-safe identifiers and reads well in
  prose.
- Pinning the identifier to first-ingestion shape (rather than to the
  current name) satisfies FR-003 (stable identifiers) without forcing the
  curator to invent abstract IDs.

**Alternatives considered**:

- **UUIDs**: stable but opaque; nobody can read `data/projects/0f3a-...yml`
  and know what it is. Rejected for review ergonomics.
- **Slugify from current name on every change**: rejected because that
  is exactly what stability is meant to prevent.

## Decision 6: Source-document ingestion — manual curation, optional helper

**Decision**: Curators read the OSSF projects Google Doc and the
relevant OSSF repositories and create records by hand (or with copy-paste
assistance). A small optional helper script `scripts/fetch_source_doc.py`
downloads the doc's published-text export to a local file so the curator
has a stable working copy, but it does not auto-create records.

**Rationale**:

- The spec (Assumptions) explicitly designates this as a human-curated
  effort. Auto-ingestion is tempting but would lock in misclassifications
  silently; the corpus's value is the deliberate two-axis placement,
  which a parser cannot make safely.
- Fetching as a local text snapshot is reproducible and avoids
  curators copying out of a browser, which loses formatting cues.

**Alternatives considered**:

- **Full auto-ingestion (parse doc → emit records)**: rejected as out of
  scope and risky for classification quality.
- **No fetcher at all**: rejected as a small ergonomics win for curators
  for negligible cost.

## Decision 7: Validation entry point — single `scripts/validate.sh`

**Decision**: A single shell script `scripts/validate.sh` runs (1)
`check-jsonschema` against each `data/<type>/*.yml`, then (2)
`scripts/lint_corpus.py` for cross-record invariants. CI calls only this
script. A Makefile target `make validate` wraps it for developers.

**Rationale**:

- Constitution Principle V requires reproducible generation runnable from
  a clean checkout via a single documented command. One entry point, one
  command, no hidden multi-step recipes.
- Future generators (audience documents) can hook into the same script or
  add `make generate`, but `validate` remains the contract gate.

**Alternatives considered**:

- **CI-only validation (no local script)**: rejected; contributors need
  the same gate locally to avoid round-tripping through CI.
- **Per-record validation invoked directly**: rejected; contributors
  shouldn't need to remember which schema validates which directory.

## Validation runtime (US3 / SC-005)

Measured on a developer laptop (Apple Silicon, Python 3.14.5,
PyYAML 6.0.3) against the post-US2 corpus (25 project records + 12
working-group records, 44 needs-review entries):

```
python scripts/lint_corpus.py --list-needs-review
  user  0.05s  sys 0.01s  wall ~0.06s
```

Three consecutive runs land at 0.06s ± noise — three orders of
magnitude under SC-005's 60-second target. The bottleneck is YAML
parsing, which scales linearly with corpus size; even at 10× the
current record count the lint flag would still be sub-second.

The full `make validate` (schema validation across all 37 records
plus the lint pass) completes in well under 5 seconds on the same
hardware, comfortably inside the plan's "under 10 seconds" target.
