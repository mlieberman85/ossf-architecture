---
audiences: [end-user, community]
generated_by: scripts/generators/overview.py
---

# OSSF Tooling Overview

This page is **generated** from the YAML records under `data/`. Do not
edit it by hand — change the upstream record and run `make generate`.

It is the single entry point for two audiences:

- **End users** — anyone evaluating what the OpenSSF offers and where each
  tool fits in the supply-chain lifecycle.
- **Community contributors** — anyone deciding which OSSF project to
  follow, contribute to, or integrate.

Each row places a project on both architecture axes
(see the [project constitution](../../.specify/memory/constitution.md)):

- **SDLC** — one or more of: `producer`, `source`, `build`,
  `distribution`, `consumer`, `dependencies`.
- **Personas** — one or more of: `software-producer`,
  `software-distributor`, `software-consumer`, `other` (governance,
  policy, advocacy).

Entries marked with ⚠ are flagged `needs-review` in the source data —
the curator's classification has not been independently confirmed
against the upstream documentation.

## OSSF Projects

| Project | Status | SDLC Stages | Personas | Stewarded By |
|---|---|---|---|---|
| **Best Practices Badge** | `graduated` | producer, source | software-consumer ⚠, software-producer | Best Practices for Open Source Developers |
| **Bomctl** | `sandbox` | dependencies, distribution ⚠ | software-consumer, software-producer | Security Tooling |
| **Criticality Score** | `sandbox` | dependencies | other ⚠, software-consumer | Vulnerability Disclosures |
| **Fuzz Introspector** | `sandbox` | build ⚠, source | software-producer | Security Tooling |
| **FuzzingBrain** | `unknown` | source ⚠ | software-producer ⚠ | unknown ⚠ |
| **Gemara** | `sandbox` | source ⚠ | other, software-producer ⚠ | unknown ⚠ |
| **gittuf** | `incubating` | source | software-producer | Supply Chain Integrity |
| **GUAC** | `incubating` | consumer ⚠, dependencies | software-consumer, software-producer ⚠ | Supply Chain Integrity |
| **in-toto** | `unknown` | build ⚠ | software-producer ⚠ | unknown ⚠ |
| **Minder** | `sandbox` | source | other ⚠, software-producer | ORBIT (Open Resources for Baselines, Interoperability, and Tooling) |
| **OpenBao** | `sandbox` | build ⚠, consumer | software-consumer, software-producer | unknown ⚠ |
| **OpenSSF Model Signing** | `sandbox` | build, distribution | software-consumer, software-producer | AI/ML Security |
| **OpenVEX** | `sandbox` | consumer ⚠, dependencies | software-consumer, software-producer | Vulnerability Disclosures |
| **OSPS Baseline** | `incubating` | producer, source | other ⚠, software-producer | ORBIT (Open Resources for Baselines, Interoperability, and Tooling) |
| **OSS-CRS** | `sandbox` | source | software-producer | unknown ⚠ |
| **OSV Schema** | `sandbox` | dependencies | software-consumer, software-distributor, software-producer ⚠ | Vulnerability Disclosures |
| **Package Analysis** | `sandbox` | dependencies, distribution | software-consumer, software-distributor | Securing Software Repositories |
| **Protobom** | `sandbox` | build, distribution ⚠ | software-consumer, software-producer | Security Tooling |
| **Repository Service for TUF** | `incubating` | distribution | software-consumer, software-distributor | Securing Software Repositories |
| **SBOMit** | `sandbox` | build, distribution ⚠ | software-consumer, software-producer | Security Tooling |
| **OpenSSF Scorecard** | `incubating` | build ⚠, source | software-consumer, software-producer | Best Practices for Open Source Developers |
| **Secure Agentic Framework** | `unknown` | producer ⚠ | other ⚠, software-producer ⚠ | AI/ML Security |
| **Security Insights** | `sandbox` | source | software-consumer, software-producer | ORBIT (Open Resources for Baselines, Interoperability, and Tooling) |
| **Sigstore** | `graduated` | build, consumer ⚠, distribution | software-consumer, software-distributor, software-producer | OpenSSF Technical Advisory Council |
| **SLSA** | `graduated` | build, distribution ⚠ | software-consumer, software-producer | Supply Chain Integrity |
| **slsa-github-generator** | `unknown` | build ⚠ | software-producer ⚠ | unknown ⚠ |
| **slsa-verifier** | `unknown` | build ⚠, distribution ⚠ | software-consumer ⚠, software-producer ⚠ | unknown ⚠ |
| **Zarf** | `sandbox` | consumer, distribution | software-consumer, software-distributor ⚠ | Supply Chain Integrity |

## OSSF Working Groups, Committees, and SIGs

Working groups and committees provide the organisational structure that
stewards the projects above. Each entry includes its own SDLC and
persona placements (a working group may itself span multiple stages and
personas — for example, the Best Practices WG steers source-stage tools
and targets the producer persona).

| Group | Type | SDLC Stages | Personas |
|---|---|---|---|
| **AI/ML Security** | `working-group` | build, consumer ⚠, distribution ⚠ | software-consumer, software-producer |
| **BEAR (Belonging, Empowerment, Allyship, and Representation)** | `working-group` | producer ⚠ | other, software-producer ⚠ |
| **Best Practices for Open Source Developers** | `working-group` | producer, source | software-producer |
| **Global Cyber Policy** | `working-group` | producer ⚠ | other |
| **OpenSSF Governing Board** | `committee` | producer ⚠ | other |
| **ORBIT (Open Resources for Baselines, Interoperability, and Tooling)** | `working-group` | producer, source | other, software-producer |
| **Securing Critical Projects** | `working-group` | producer ⚠ | other ⚠, software-producer |
| **Securing Software Repositories** | `working-group` | distribution, source ⚠ | software-distributor, software-producer ⚠ |
| **Security Tooling** | `working-group` | build, source ⚠ | software-producer |
| **Supply Chain Integrity** | `working-group` | build, consumer ⚠, distribution | software-consumer, software-producer |
| **OpenSSF Technical Advisory Council** | `committee` | producer ⚠ | other |
| **Vulnerability Disclosures** | `working-group` | dependencies | software-consumer, software-distributor, software-producer |

## Where to go next

- For governance roll-ups (maturity counts, coverage gaps, the
  needs-review backlog), see
  [`docs/generated/tac_summary.md`](./tac_summary.md).
- For curator workflow (how to add or correct an entry), see
  [`CONTRIBUTING.md`](../../CONTRIBUTING.md).
- For the data behind any row, open the corresponding file under
  [`data/projects/`](../../data/projects/) or
  [`data/working-groups/`](../../data/working-groups/).
