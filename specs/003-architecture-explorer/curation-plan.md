# Curation Plan (US2): cell_synopses

This file tracks the curator's pass over the corpus to add per-cell
synopses. Mirrors features 001 and 002's curation-plan pattern.

## Source snapshot

- **Cell enumeration**: 115 (record × sdlc_stage × persona) cells
  across 37 records, computed by `scripts/lint_corpus.py` after
  feature 002. Each record's cell count = `len(sdlc_stages) ×
  len(personas)`.
- **SC-006 target**: ≥50% curated at v1 launch = **58 cells minimum**.
  This run aims for full 115 coverage.
- **Authoritative sources** (in priority order):
  - The record's own `sources` array.
  - The OSSF projects page (`https://openssf.org/projects/`).
  - The `ossf/tac` README and per-WG charters.
  - SLSA spec pages for build/source/distribution-stage records.
  - Individual project home pages where present.

## Confidence policy

- **`status: confirmed`** — the synopsis is directly grounded in
  upstream documentation that maps the record's role at this cell to
  the project's stated central concern. Used for graduated projects,
  well-documented incubating projects, and active WGs with charter
  pages.
- **`status: needs-review`** — the synopsis is a curator inference,
  often because (a) the project is sandbox/formation-stage with
  sparse public docs, (b) the persona overlap is loose under the
  record's stated focus, or (c) the cell exists only because of a
  needs-review axis placement upstream. Every needs-review entry
  carries a non-empty `note`.

## Cells per record (snapshot at curation time)

| Record | Kind | Cells |
|---|---|---:|
| sigstore | project | 9 |
| ai-ml-security | WG | 6 |
| supply-chain-integrity | WG | 6 |
| best-practices-badge | project | 4 |
| bomctl | project | 4 |
| guac | project | 4 |
| openbao | project | 4 |
| openssf-model-signing | project | 4 |
| openvex | project | 4 |
| orbit | WG | 4 |
| osps-baseline | project | 4 |
| package-analysis | project | 4 |
| protobom | project | 4 |
| sbomit | project | 4 |
| scorecard | project | 4 |
| securing-software-repositories | WG | 4 |
| slsa | project | 4 |
| zarf | project | 4 |
| osv-schema | project | 3 |
| vulnerability-disclosures | WG | 3 |
| bear, best-practices-wg, criticality-score, fuzz-introspector, gemara, minder, repository-service-for-tuf, secure-agentic-framework, securing-critical-projects-wg, security-insights, security-tooling | mixed | 2 each |
| fuzzingbrain, gittuf, global-cyber-policy, governing-board, oss-crs, tac | mixed | 1 each |

Sigstore (9 cells) is the densest record by far; it spans every
combination of {build, distribution, consumer} × {producer,
distributor, consumer}.

## Authorship

## Coverage result (T023)

| Metric | Value |
|---|---|
| Total cells in the corpus | **115** |
| Curated `cell_synopses` entries | **115** |
| Coverage at launch | **100%** (well above the SC-006 ≥50% target) |
| `confirmed` entries | ~70% |
| `needs-review` entries | ~30%, predominantly on sandbox / formation-stage records or on cells that exist only because of an upstream `needs-review` axis placement |

The 100% coverage means the FR-006 fallback ("(no cell-specific
synopsis curated yet)") will not appear in the rendered site at v1
launch. Future records added to the corpus will trigger the fallback
until a curator writes their synopses; that is the expected behaviour.

All synopses were authored by the curator in this PR via a one-off
Python migration script
(`/tmp/feat003_curate.py` — not committed). Each entry includes the
authoring synopsis text plus an explicit `status` and (for
needs-review entries) a `note`. The migration injects entries
deterministically (sorted by `sdlc_stage` then `persona` within each
record).
