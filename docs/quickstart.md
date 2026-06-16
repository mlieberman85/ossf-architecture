# Quickstart

This is the contributor-facing entry point. It walks you from a clean
checkout through your first valid record. For the bigger-picture
context (why two axes? why machine-readable?), read the
[`README.md`](../README.md) and
[`.specify/memory/constitution.md`](../.specify/memory/constitution.md).

For curator workflow, review expectations, and the `needs-review`
flow, read [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## Prerequisites

- Python 3.11+ on `$PATH`
- `pip` available
- A clone of this repository

## One-time setup

```bash
# From the repo root
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

That is the entire toolchain. There is no compile step, no language
runtime other than Python, and no service to start.

## Validate the whole corpus

```bash
make validate
```

Expected output on success (counts will grow as the corpus does):

```
[validate] projects: 25 record(s)
ok -- validation done
[validate] working-groups: 12 record(s)
ok -- validation done
[validate] exclusions: no records yet (skipping schema check)
[validate] schema checks passed; running corpus lint...
[lint] OK (25 project(s), 12 working-group(s), 0 exclusion(s))
[validate] OK
```

Expected behaviour on failure: a precise JSON Pointer to the offending
field in the offending file, and exit code 1. CI runs this same
script.

## Add a new project record

1. Pick a stable identifier (`kebab-case`, e.g. `scorecard`).
2. Copy an existing record as a starting point:
   ```bash
   cp data/projects/scorecard.yml data/projects/<your-id>.yml
   ```
3. Edit `id`, `name`, `upstream_status`, `summary`.
4. Update the `sdlc_stages` and `personas` arrays. For each:
   - `value` from the schema enum.
   - `status: confirmed` if directly supported by upstream, with
     `sources` pointing at the supporting page.
   - `status: needs-review` if it's your inference, with a `note`
     explaining the reasoning.
5. Set `stewarded_by` to a working-group id from
   `data/working-groups/` (e.g. `supply-chain-integrity`) or the
   literal string `unknown`. Set `stewarded_by_status` accordingly;
   add `stewarded_by_note` if `needs-review`.
6. Add at least one record-level `sources` entry.
7. Run `make validate`. Fix any errors. Open a PR.

## Add a new working-group / committee record

Same flow under `data/working-groups/`. The `type` field is one of
`working-group`, `committee`, `sig`, or `other`.

## Add a new artifact record

Artifact records live under `data/artifacts/` (feature 005). They
model output formats — SLSA Provenance, SBOM, in-toto attestation,
VEX, SARIF, OSV record — distinct from the projects that produce or
consume them. Required fields: `id`, `name`, `summary`, `sources`.
Optional fields: `aliases`, `categories`, `sdlc_stages`, `personas`,
`cell_synopses`, `relationships`. If you declare `sdlc_stages` or
`personas`, you MUST declare both (lint enforces the both-or-neither
rule); unplaced artifacts surface only via their detail panel and
relationship edges, routed via `#artifact/<id>`.

## Edit categories and relationships

Two optional facets on every record kind (feature 005):

- **`categories`** — multi-valued enum drawn from `specification`,
  `tooling`, `best-practices`, `framework`, `service`, `data-source`,
  `education`, `governance`. Drives the explorer's chip filter and
  the gap report's spec/tooling detection. Multi-category records are
  fine (e.g., SLSA is `[specification, best-practices]`).
- **`relationships`** — typed directed edges from this record to
  another, using one of five verbs: `implements`, `produces`,
  `consumes`, `extends`, `superseded-by`. Each edge carries `target`
  (another record's id), `status` (`confirmed` / `needs-review`),
  `sources` (≥1 citation per Principle V), and an optional `note`.
  You edit only the outgoing end of an edge; the explorer
  precomputes the incoming reverse-edge index from the corpus.

The longer curator workflow (lint failures, gap interpretation, smoke
tests) lives at
[`specs/005-categories-relationships/quickstart.md`](../specs/005-categories-relationships/quickstart.md).

## List the review backlog

```bash
python scripts/lint_corpus.py --list-needs-review
```

One line per `needs-review` classification anywhere in the corpus, in
the form `<file>:<json-pointer><TAB><note>`. Use this to find PRs
worth opening (citing an upstream source to flip the entry to
`confirmed`).

## Refresh the source-doc snapshot

```bash
python scripts/fetch_source_doc.py
```

Pulls the published-text export of the OSSF Security Architecture
notes Google Doc to `.cache/source-doc/projects-YYYY-MM-DD.txt`. The
file is local-only (gitignored). The doc id is hard-coded; pass
`--doc-id <id>` to override.

## What the CI gate enforces

- Every YAML under `data/{projects,working-groups,exclusions}/`
  validates against its schema.
- Cross-record invariants pass:
  - `stewarded_by` referential integrity (every non-`unknown`
    reference resolves to a working-group record).
  - Identifier uniqueness across record types.
  - SC-001 source-list coverage (project count + exclusion count
    matches the pinned `SOURCE_DOC_ENUM_COUNT`).
- The lint script exits zero.

A PR cannot merge if any of these fail.

## Troubleshooting

**`check-jsonschema: command not found`** — your venv isn't active.
Run `source .venv/bin/activate`, or invoke directly via
`.venv/bin/check-jsonschema`.

**`Failure resolving $ref within schema`** — almost always means a
schema's `$id` has been changed to a URL that isn't locally
resolvable. The runtime schemas in `schemas/` are intentionally
`$id`-free so refs resolve from the file system; don't add `$id` URLs
back without also fixing the validation invocation.

**`SC-001 coverage: ... expected NN`** — the project + exclusion
count drifted from `SOURCE_DOC_ENUM_COUNT` in `scripts/lint_corpus.py`.
Either you added a project without an entry in the upstream source
doc (write an `ExclusionRecord` instead, or bump the constant if the
upstream doc grew), or you removed one (bump the constant down with
a note in `curation-plan.md`).

**`stewarded_by '...' does not match any working-group record`** —
the project's `stewarded_by` value doesn't equal `unknown` and
doesn't match any file under `data/working-groups/`. Either the WG
id is mistyped, or the WG record doesn't exist yet (add it under
`data/working-groups/<id>.yml`).

## Generating outputs

The repo includes a generator that turns the curated data into twelve
audience-targeted artefacts under [`docs/generated/`](./generated/):

```bash
make generate          # regenerates all seven outputs (~0.1 second)
make verify-generated  # what CI runs; fails on any drift
```

The committed outputs are:

| File | Audiences | Content |
|---|---|---|
| `docs/generated/overview.md` | end-user, community | OSSF tooling overview placing each project on both axes |
| `docs/generated/tac_summary.md` | tac, governing-board | Maturity counts + axis coverage + needs-review backlog |
| `docs/generated/slsa_threats.svg` | all four | SLSA v1.2 threats overlaid with OSSF coverage |
| `docs/generated/pillars/secure-production.svg` | all four | `software-producer` persona transpose |
| `docs/generated/pillars/secure-distribution.svg` | all four | `software-distributor` persona transpose |
| `docs/generated/pillars/secure-consumption.svg` | all four | `software-consumer` persona transpose |
| `docs/generated/pillars/stewardship.svg` | all four | `other` persona transpose |
| `docs/generated/site/index.html` (+ `style.css`, `script.js`, `data.json`, `no-js.html`) | all four | Interactive explorer — persona switcher + per-cell synopses + record-detail view |

### Open the interactive explorer

```bash
cd docs/generated/site
python -m http.server 8000
# then open http://localhost:8000 in any modern browser
```

A reader who lands without JavaScript is redirected to
`docs/generated/site/no-js.html`, which links to the static
per-persona pillar SVGs and the Markdown outputs above (per feature
003 FR-016).

After any change to `data/`, `scripts/generators/`, or
`scripts/templates/`, you MUST run `make generate` and commit the
regenerated outputs in the same PR — `make verify-generated` (which
CI runs) will fail otherwise.

The full generator reference (including the threat-mapping flow, the
audience-routing convention, and how to add a new generator) lives at
[`specs/002-audience-doc-generation/quickstart.md`](../specs/002-audience-doc-generation/quickstart.md).
