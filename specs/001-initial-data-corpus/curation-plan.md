# Curation Plan (US1)

This file is the curator's working log for the initial corpus seeding. It
records which source-doc entries became which kind of record, with the
rationale where the call wasn't obvious. It complements the per-record
files under `data/`.

## Source snapshot

- **Source doc**: *OpenSSF Security Architecture Meeting Notes* — Google Doc
  id `1OxjsWHO2v8SfzG4KkqyJEAy8yn1GA1yjgN7QCm6q85Q`
  ([open](https://docs.google.com/document/d/1OxjsWHO2v8SfzG4KkqyJEAy8yn1GA1yjgN7QCm6q85Q/edit))
- **Snapshot retrieved**: 2026-06-03 via `scripts/fetch_source_doc.py`
- **Snapshot file**: `.cache/source-doc/projects-2026-06-03.txt`
  (20,555 bytes, 760 lines)
- **Authoritative project enumeration**: lines 154–177 of the snapshot
  ("Projects" bullet list under "Creating data shapes"). 23 currently
  active projects + a note about two more approved by the TAC and in LF
  legal formation (FuzzingBrain, Secure Agentic Framework) = **25 total**.
- **Authoritative status / summary source**: OSSF projects page
  <https://openssf.org/projects/> (retrieved 2026-06-03). Used to assign
  `upstream_status` and the `summary` field for the 23 listed projects.

> The original URL provided to the maintainer turned out to be a different
> meeting-notes document (SBOMit weekly); the corrected URL above is the
> Security Architecture group's working notes and is the canonical source
> for this seed. `scripts/fetch_source_doc.py` defaults to the corrected
> id.

## Inclusion / exclusion decisions

All 25 enumerated projects become `data/projects/<id>.yml` records:

| Source-doc entry | Record id | upstream_status | Notes |
|---|---|---|---|
| Best Practices Badge | `best-practices-badge` | graduated | |
| Bomctl | `bomctl` | sandbox | |
| Criticality Score | `criticality-score` | sandbox | |
| Fuzz Introspector | `fuzz-introspector` | sandbox | |
| Gemara | `gemara` | sandbox | |
| gittuf | `gittuf` | incubating | |
| GUAC | `guac` | incubating | |
| Minder | `minder` | sandbox | |
| OpenBao | `openbao` | sandbox | |
| OpenSSF Model Signing | `openssf-model-signing` | sandbox | OMS for short |
| OpenSSF Scorecard | `scorecard` | incubating | canonical short name |
| OpenVEX | `openvex` | sandbox | |
| OSPS Baseline | `osps-baseline` | incubating | |
| OSS-CRS | `oss-crs` | sandbox | |
| OSV Schema | `osv-schema` | sandbox | |
| Package Analysis | `package-analysis` | sandbox | |
| Protobom | `protobom` | sandbox | |
| Repository Service for TUF | `repository-service-for-tuf` | incubating | also known as RSTUF |
| SBOMit | `sbomit` | sandbox | |
| Security Insights | `security-insights` | sandbox | |
| Sigstore | `sigstore` | graduated | |
| SLSA | `slsa` | graduated | |
| Zarf | `zarf` | sandbox | |
| FuzzingBrain | `fuzzingbrain` | unknown | TAC-approved, LF legal in progress; not yet on public projects page |
| Secure Agentic Framework | `secure-agentic-framework` | unknown | same |

No source-doc entries are excluded in this seed: the source doc's project
bullet list is exactly 23 + 2 known proper-project entries; nothing else
in the bullet list is a section heading, link, or non-project artifact
that needs an ExclusionRecord. `data/exclusions/` therefore stays empty
at v1; the directory keeps its `.gitkeep`.

## Classification confidence

- **High confidence** (will be marked `confirmed` for most axes):
  graduated projects (Best Practices Badge, Sigstore, SLSA) where the
  upstream documentation is extensive.
- **Medium confidence** (mix of `confirmed` and `needs-review`):
  incubating projects (gittuf, GUAC, Scorecard, OSPS Baseline, RSTUF)
  whose docs cover purpose clearly but where the SDLC-axis placement
  involves judgment.
- **Low confidence** (lean `needs-review`): most sandbox projects, and
  both formation-stage projects (FuzzingBrain, Secure Agentic Framework)
  whose scope is not yet publicly documented.

## Stewardship in US1

All project records leave `stewarded_by` as `unknown` with
`stewarded_by_status: needs-review` and a note pointing to US2 (which
will create the working-group records and reconcile stewardship). This
is intentional and matches the task plan's checkpoint structure.

## US2 — working groups, committees, and stewardship

### Authoritative sources

- `https://github.com/ossf/tac` (README, retrieved 2026-06-04) — primary
  source for the project→WG stewardship mapping.
- `https://openssf.org/community/openssf-working-groups/` (retrieved
  2026-06-04) — authoritative WG list and scope statements.
- `https://openssf.org/about/tac/` and
  `https://openssf.org/about/board/` — TAC and Governing Board scope.

### Working groups catalogued (10)

| WG record id | Display name | Status |
|---|---|---|
| `ai-ml-security` | AI/ML Security | active |
| `bear` | BEAR (Belonging, Empowerment, Allyship, Representation) | active |
| `best-practices-wg` | Best Practices for Open Source Developers | active |
| `global-cyber-policy` | Global Cyber Policy | active |
| `orbit` | ORBIT (Open Resources for Baselines, Interoperability, Tooling) | active |
| `securing-critical-projects-wg` | Securing Critical Projects | archived |
| `securing-software-repositories` | Securing Software Repositories | active |
| `security-tooling` | Security Tooling | active |
| `supply-chain-integrity` | Supply Chain Integrity | active |
| `vulnerability-disclosures` | Vulnerability Disclosures | active |

### Committees catalogued (2)

| Record id | Display name | Notes |
|---|---|---|
| `tac` | OpenSSF Technical Advisory Council | technical oversight; stewards Sigstore directly |
| `governing-board` | OpenSSF Governing Board | strategic and resourcing oversight |

### SIGs — deferred

The `ossf/tac` survey identified ~9 OSSF Special Interest Groups (CVD
Guides, Education, Memory Safety, C/C++ Compiler Options, Python
Hardening, Security Baseline, SBOM Everywhere, OSS Fuzzing — plus
OpenVEX SIG, which is the same name as the project record). SIGs are
sub-organisational units within working groups; their content overlaps
with the parent WG at the architecture-map level. T027 explicitly
permits zero SIG records in v1 with a recorded rationale; we use that
escape valve and catalogue only the 10 WGs + 2 committees in v1. A
follow-up feature may add SIG records when the architecture demands
that granularity.

### Stewardship mapping applied to project records

Per `ossf/tac` README (retrieved 2026-06-04):

| Project record | Stewarded by | Status |
|---|---|---|
| best-practices-badge | best-practices-wg | confirmed |
| bomctl | security-tooling | confirmed |
| criticality-score | vulnerability-disclosures | confirmed |
| fuzz-introspector | security-tooling | confirmed |
| gittuf | supply-chain-integrity | confirmed |
| guac | supply-chain-integrity | confirmed |
| minder | orbit | confirmed |
| openssf-model-signing | ai-ml-security | confirmed |
| openvex | vulnerability-disclosures | confirmed |
| osps-baseline | orbit | confirmed (matches Security Baseline SIG under ORBIT) |
| osv-schema | vulnerability-disclosures | confirmed |
| package-analysis | securing-software-repositories | confirmed |
| protobom | security-tooling | confirmed |
| repository-service-for-tuf | securing-software-repositories | confirmed |
| sbomit | security-tooling | confirmed |
| scorecard | best-practices-wg | confirmed |
| security-insights | orbit | confirmed (Security Insights Spec → ORBIT in README) |
| sigstore | tac | confirmed (stewarded directly by TAC) |
| slsa | supply-chain-integrity | confirmed |
| zarf | supply-chain-integrity | confirmed |
| secure-agentic-framework | ai-ml-security | confirmed (SAFE-Framework → AI/ML Security in README) |
| **gemara** | unknown | needs-review (no WG mapping in `ossf/tac` README at retrieval) |
| **openbao** | unknown | needs-review (no WG mapping in `ossf/tac` README at retrieval) |
| **oss-crs** | unknown | needs-review (no WG mapping in `ossf/tac` README at retrieval) |
| **fuzzingbrain** | unknown | needs-review (project still in LF formation; WG not yet assigned) |

**Resolution rate**: 21/25 projects have a confirmed stewarding WG/committee = **84%** (well above the SC-006 ≥60% target).

## SDLC mapping conventions used

The constitution's SDLC enum (`producer`, `source`, `build`,
`distribution`, `consumer`, `dependencies`) was applied as follows when
the upstream doc didn't explicitly state placement:

- Tools acting on the source repository → `source`
- Build-system, signing, attestation-generation tools → `build`
- Registry, packaging, release-distribution tools → `distribution`
- Tools consumed by downstream users at install/runtime → `consumer`
- Tools whose *central concern* is dependency management
  (vulnerability data, dependency analysis, SBOM analysis,
  dependency verification) → `dependencies` (per the clarification
  recorded in `spec.md` §Clarifications)
- Tools targeting developer workstations / training / contributor
  enablement → `producer`

These rules are documented as the v1 curator policy in
`specs/001-initial-data-corpus/data-model.md`.
