# Quickstart: Initial OSSF Architecture Data Corpus

This quickstart shows how a new contributor sets up the validation toolchain,
adds or edits a record, and verifies the corpus is healthy. It assumes the
implementation tasks have produced the `data/`, `schemas/`, and `scripts/`
directories described in `plan.md`.

## Prerequisites

- Python 3.11+ on `$PATH`
- `pip` available
- A clone of this repository

## One-time setup

```bash
# From the repo root
pip install --user check-jsonschema pyyaml
```

That is the entire toolchain. There is no compile step, no language runtime
other than Python, and no service to start.

## Validate the whole corpus

```bash
./scripts/validate.sh
# or
make validate
```

Expected output on success: a single line per record file with a `✓`, and
exit code `0`. Expected behaviour on failure: a precise JSON Pointer to the
offending field in the offending file, and exit code `1`. CI runs this same
script.

## Add a new project record

1. Pick a stable identifier (`kebab-case`, e.g. `scorecard`).
2. Create `data/projects/<id>.yml`. Start by copying the example from
   `data-model.md`.
3. Fill `id`, `name`, `upstream_status`, `summary`.
4. Add at least one `sdlc_stages` entry and one `personas` entry. Cite
   sources. If you cannot find an upstream statement supporting a
   classification, mark `status: needs-review` and write a `note`.
5. Set `stewarded_by` to a working-group `id` (e.g.
   `working-group-best-practices`) or the literal string `unknown`. Set
   `stewarded_by_status` accordingly.
6. Add at least one record-level `sources` entry pointing to the project
   repo or its OSSF page.
7. Run `make validate`. Fix any errors. Open a PR.

## List everything that needs human review

```bash
python scripts/lint_corpus.py --list-needs-review
```

Outputs one line per `needs-review` classification across the corpus, in
the form `<file>:<json-pointer>  <note>`. This is how reviewers (and the
TAC) generate a maturity backlog without reading prose.

## What the CI gate enforces

- Every YAML in `data/projects/`, `data/working-groups/`, and
  `data/exclusions/` validates against its schema in `schemas/`.
- Cross-record invariants pass (referential integrity of `stewarded_by`,
  identifier uniqueness across types).
- The lint script exits zero.

A PR cannot merge if any of these fail.

## What this corpus deliberately does *not* do (yet)

- Generate documents or diagrams for end users, the community, the TAC, or
  the Governing Board. That is a separate feature (Constitution Principle
  IV is satisfied by *enabling* generation; emitting docs is downstream).
- Sync with upstream sources automatically. This is a point-in-time seed;
  refresh cadence is a future feature.
- Track inter-project dependencies, tool-to-project usage edges, or
  upstream-status history. Those are extensions of the schema, not part of
  v1.
