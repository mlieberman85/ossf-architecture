# OSSF Architecture

A machine-readable map of the OpenSSF ecosystem, organised along two axes:

1. **SDLC axis** — `producer` → `source` → `build` → `distribution` →
   `consumer`, with `dependencies` as the recursive loop.
2. **Persona axis** — `software-producer`, `software-distributor`,
   `software-consumer`, and `other` (governance, risk, compliance,
   advocacy, policy).

Every OSSF project, working group, and committee in scope is catalogued
as a YAML record under [`data/`](data/), classified on both axes, and
linked back to authoritative upstream sources. The records validate
against versioned JSON Schemas in [`schemas/`](schemas/); the corpus is
the source of truth from which audience-targeted artefacts under
[`docs/generated/`](docs/generated/) are produced deterministically.

## Why two axes?

End users, contributors, the TAC, and the Governing Board all need
different views of the same ecosystem. Treating the underlying facts
as data — not prose — makes the views reproducible and the gaps
visible. See [`./.specify/memory/constitution.md`](./.specify/memory/constitution.md)
for the principles this project is governed by.

## Quick start

```bash
# Install the validation toolchain (Python 3.11+)
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt

# Validate the whole corpus (CI runs the same command)
source .venv/bin/activate
make validate
```

A clean run looks like:

```
[validate] projects: 25 record(s)
ok -- validation done
[validate] working-groups: 12 record(s)
ok -- validation done
[validate] exclusions: no records yet (skipping schema check)
[validate] threat-mappings: 54 record(s)
ok -- validation done
[validate] schema checks passed; running corpus lint...
[lint] OK (25 project(s), 12 working-group(s), 0 exclusion(s), 54 threat-mapping(s))
[validate] OK
```

To regenerate the audience-targeted outputs from the data (Markdown
overview, TAC/Board summary, SLSA threats diagram, four pillar
diagrams):

```bash
make generate          # 7 outputs, ~0.1 second
make verify-generated  # what CI runs; asserts committed outputs match a fresh regen
```

Full setup details, troubleshooting, and how to add records live in
[`docs/quickstart.md`](docs/quickstart.md). Curator workflow,
review expectations, and how `needs-review` flows live in
[`CONTRIBUTING.md`](CONTRIBUTING.md).

## Repository layout

```
data/
  projects/         # One YAML record per OSSF project
  working-groups/   # One YAML record per WG / committee / SIG
  exclusions/       # Source-list entries deliberately not catalogued
  threat-mappings/  # One YAML record per SLSA v1.2 supply-chain threat

schemas/            # JSON Schemas; the contract for data/
scripts/            # validate.sh, lint_corpus.py, fetch_source_doc.py,
                    #   generate.py + generators/ + templates/
.github/workflows/  # CI gate (runs `make validate` + `make verify-generated` on every PR)

docs/
  quickstart.md     # Human-authored contributor entry point
  generated/        # Audience-targeted outputs (regenerable from data/)
    overview.md         # End-user + community OSSF tooling overview
    tac_summary.md      # TAC + Governing-Board coverage and review-debt summary
    slsa_threats.svg    # SLSA v1.2 threats overlaid with OSSF coverage
    pillars/            # Four persona-axis pillar diagrams

specs/              # Spec Kit feature workflow (spec/plan/tasks/research)
.specify/           # Spec Kit configuration and templates
```

## Current corpus (v1 seed)

- **25 project records**: 3 graduated, 5 incubating, 15 sandbox, 2 in
  LF formation.
- **12 working-group / committee records**: 9 active WGs, 1 archived WG,
  the OpenSSF TAC, and the OpenSSF Governing Board.
- **0 exclusions** (the source-doc enumeration has no non-project
  entries that warrant exclusion in v1).
- **84%** of project records carry a confirmed stewarding WG; the
  remaining 16% are explicitly `unknown` with notes citing the
  ossf/tac README retrieval as evidence of absence.
- **54 threat-mapping records** spanning the SLSA v1.2 supply-chain
  threats taxonomy: 37 with at least one OSSF mitigation, 17 with
  `mitigations: []` (first-class gap representation).
- **7 generated outputs** under [`docs/generated/`](docs/generated/):
  one end-user/community Markdown overview, one TAC/Board Markdown
  summary, one SLSA-aligned threats SVG, and four pillar SVGs (Secure
  Production / Distribution / Consumption / Stewardship).

To see what still needs human review:

```bash
python scripts/lint_corpus.py --list-needs-review
```

## What this repo deliberately doesn't do yet

- Synchronise automatically with upstream OSSF sources (the seed is
  point-in-time).
- Catalogue OSSF deliverables (e.g. Concise Guide) as records; they
  appear only as source citations on other records.
- Catalogue SIGs (sub-units within working groups) — deferred to a
  follow-up feature.
- Generate HTML or raster output formats; v1 ships Markdown + SVG only.

## Contributing

PRs that add or modify records must pass `make validate` locally and
in CI. Open `CONTRIBUTING.md` for the full curator workflow.

## Licence

(TBD — to be set by the OSSF / Linux Foundation before any public
release.)
