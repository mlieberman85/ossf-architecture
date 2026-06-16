# Structural gaps in the OSSF architecture corpus

<!-- generated_by: scripts/generators/gaps.py -->
<!-- audiences: tac, governing-board, community -->

This document is derived from the relationship graph in `data/`. It
lists structural gaps the corpus currently exposes; it is not curated,
and any change here reflects a change in the data.

Sections always render in the same order, even when empty, to keep
diffs informative.

## Specifications without implementing tooling

- **in-toto Attestation** — no record declares `implements` for this specification. Source: [in-toto-attestation.yml](../../data/artifacts/in-toto-attestation.yml) · Detail: [explorer](./site/index.html#artifact/in-toto-attestation)
- **OSV Record (vulnerability record format)** — no record declares `implements` for this specification. Source: [osv-record.yml](../../data/artifacts/osv-record.yml) · Detail: [explorer](./site/index.html#software-consumer/osv-record)
- **SARIF** — no record declares `implements` for this specification. Source: [sarif.yml](../../data/artifacts/sarif.yml) · Detail: [explorer](./site/index.html#software-producer/sarif)
- **Software Bill of Materials** — no record declares `implements` for this specification. Source: [sbom.yml](../../data/artifacts/sbom.yml) · Detail: [explorer](./site/index.html#software-consumer/sbom)
- **SLSA Provenance** — no record declares `implements` for this specification. Source: [slsa-provenance.yml](../../data/artifacts/slsa-provenance.yml) · Detail: [explorer](./site/index.html#software-producer/slsa-provenance)
- **Vulnerability Exploitability eXchange** — no record declares `implements` for this specification. Source: [vex.yml](../../data/artifacts/vex.yml) · Detail: [explorer](./site/index.html#software-consumer/vex)

## Artifacts with producers but no consumers

- **in-toto Attestation** — artifact has producers (1) but zero consumers. Source: [in-toto-attestation.yml](../../data/artifacts/in-toto-attestation.yml) · Detail: [explorer](./site/index.html#artifact/in-toto-attestation)
- **SARIF** — artifact has producers (1) but zero consumers. Source: [sarif.yml](../../data/artifacts/sarif.yml) · Detail: [explorer](./site/index.html#software-producer/sarif)

## Artifacts with consumers but no producers

- **OSV Record (vulnerability record format)** — artifact has consumers (1) but zero producers. Source: [osv-record.yml](../../data/artifacts/osv-record.yml) · Detail: [explorer](./site/index.html#software-consumer/osv-record)
- **Software Bill of Materials** — artifact has consumers (1) but zero producers. Source: [sbom.yml](../../data/artifacts/sbom.yml) · Detail: [explorer](./site/index.html#software-consumer/sbom)

## Tools with no modelled artifact flow

_No gaps detected._

---

Generated from `data/` by `scripts/generators/gaps.py`. To update the
report, edit the relevant YAML records and run `make generate`.
