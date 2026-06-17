# Structural gaps in the OSSF architecture corpus

<!-- generated_by: scripts/generators/gaps.py -->
<!-- audiences: tac, governing-board, community -->

This document is derived from the relationship graph in `data/`. It
lists structural gaps the corpus currently exposes; it is not curated,
and any change here reflects a change in the data.

Sections always render in the same order, even when empty, to keep
diffs informative.

## Specifications without implementing tooling

- **Gemara** — no record declares `implements` for this specification. Source: [gemara.yml](../../data/projects/gemara.yml) · Detail: [explorer](./site/index.html#other/gemara)
- **gittuf** — no record declares `implements` for this specification. Source: [gittuf.yml](../../data/projects/gittuf.yml) · Detail: [explorer](./site/index.html#software-producer/gittuf)
- **in-toto** — no record declares `implements` for this specification. Source: [in-toto.yml](../../data/projects/in-toto.yml) · Detail: [explorer](./site/index.html#software-producer/in-toto)
- **in-toto Attestation** — no record declares `implements` for this specification. Source: [in-toto-attestation.yml](../../data/artifacts/in-toto-attestation.yml) · Detail: [explorer](./site/index.html#artifact/in-toto-attestation)
- **OpenSSF Model Signing** — no record declares `implements` for this specification. Source: [openssf-model-signing.yml](../../data/projects/openssf-model-signing.yml) · Detail: [explorer](./site/index.html#software-consumer/openssf-model-signing)
- **OpenVEX** — no record declares `implements` for this specification. Source: [openvex.yml](../../data/projects/openvex.yml) · Detail: [explorer](./site/index.html#software-consumer/openvex)
- **OSPS Baseline** — no record declares `implements` for this specification. Source: [osps-baseline.yml](../../data/projects/osps-baseline.yml) · Detail: [explorer](./site/index.html#other/osps-baseline)
- **OSS-CRS** — no record declares `implements` for this specification. Source: [oss-crs.yml](../../data/projects/oss-crs.yml) · Detail: [explorer](./site/index.html#software-producer/oss-crs)
- **OSV Record (vulnerability record format)** — no record declares `implements` for this specification. Source: [osv-record.yml](../../data/artifacts/osv-record.yml) · Detail: [explorer](./site/index.html#software-consumer/osv-record)
- **OSV Schema** — no record declares `implements` for this specification. Source: [osv-schema.yml](../../data/projects/osv-schema.yml) · Detail: [explorer](./site/index.html#software-consumer/osv-schema)
- **Protobom** — no record declares `implements` for this specification. Source: [protobom.yml](../../data/projects/protobom.yml) · Detail: [explorer](./site/index.html#software-consumer/protobom)
- **SARIF** — no record declares `implements` for this specification. Source: [sarif.yml](../../data/artifacts/sarif.yml) · Detail: [explorer](./site/index.html#software-producer/sarif)
- **Software Bill of Materials** — no record declares `implements` for this specification. Source: [sbom.yml](../../data/artifacts/sbom.yml) · Detail: [explorer](./site/index.html#software-consumer/sbom)
- **Security Insights** — no record declares `implements` for this specification. Source: [security-insights.yml](../../data/projects/security-insights.yml) · Detail: [explorer](./site/index.html#software-consumer/security-insights)
- **SLSA Provenance** — no record declares `implements` for this specification. Source: [slsa-provenance.yml](../../data/artifacts/slsa-provenance.yml) · Detail: [explorer](./site/index.html#software-producer/slsa-provenance)
- **Vulnerability Exploitability eXchange** — no record declares `implements` for this specification. Source: [vex.yml](../../data/artifacts/vex.yml) · Detail: [explorer](./site/index.html#software-consumer/vex)

## Artifacts with producers but no consumers

- **in-toto Attestation** — artifact has producers (1) but zero consumers. Source: [in-toto-attestation.yml](../../data/artifacts/in-toto-attestation.yml) · Detail: [explorer](./site/index.html#artifact/in-toto-attestation)
- **SARIF** — artifact has producers (1) but zero consumers. Source: [sarif.yml](../../data/artifacts/sarif.yml) · Detail: [explorer](./site/index.html#software-producer/sarif)

## Artifacts with consumers but no producers

- **OSV Record (vulnerability record format)** — artifact has consumers (1) but zero producers. Source: [osv-record.yml](../../data/artifacts/osv-record.yml) · Detail: [explorer](./site/index.html#software-consumer/osv-record)
- **Software Bill of Materials** — artifact has consumers (1) but zero producers. Source: [sbom.yml](../../data/artifacts/sbom.yml) · Detail: [explorer](./site/index.html#software-consumer/sbom)

## Tools with no modelled artifact flow

- **Bomctl** — tool declares no produces/consumes edges; what does it operate on?. Source: [bomctl.yml](../../data/projects/bomctl.yml) · Detail: [explorer](./site/index.html#software-consumer/bomctl)
- **Criticality Score** — tool declares no produces/consumes edges; what does it operate on?. Source: [criticality-score.yml](../../data/projects/criticality-score.yml) · Detail: [explorer](./site/index.html#other/criticality-score)
- **Fuzz Introspector** — tool declares no produces/consumes edges; what does it operate on?. Source: [fuzz-introspector.yml](../../data/projects/fuzz-introspector.yml) · Detail: [explorer](./site/index.html#software-producer/fuzz-introspector)
- **FuzzingBrain** — tool declares no produces/consumes edges; what does it operate on?. Source: [fuzzingbrain.yml](../../data/projects/fuzzingbrain.yml) · Detail: [explorer](./site/index.html#software-producer/fuzzingbrain)
- **Minder** — tool declares no produces/consumes edges; what does it operate on?. Source: [minder.yml](../../data/projects/minder.yml) · Detail: [explorer](./site/index.html#other/minder)
- **OpenBao** — tool declares no produces/consumes edges; what does it operate on?. Source: [openbao.yml](../../data/projects/openbao.yml) · Detail: [explorer](./site/index.html#software-consumer/openbao)
- **Package Analysis** — tool declares no produces/consumes edges; what does it operate on?. Source: [package-analysis.yml](../../data/projects/package-analysis.yml) · Detail: [explorer](./site/index.html#software-consumer/package-analysis)
- **Protobom** — tool declares no produces/consumes edges; what does it operate on?. Source: [protobom.yml](../../data/projects/protobom.yml) · Detail: [explorer](./site/index.html#software-consumer/protobom)
- **Repository Service for TUF** — tool declares no produces/consumes edges; what does it operate on?. Source: [repository-service-for-tuf.yml](../../data/projects/repository-service-for-tuf.yml) · Detail: [explorer](./site/index.html#software-consumer/repository-service-for-tuf)
- **SBOMit** — tool declares no produces/consumes edges; what does it operate on?. Source: [sbomit.yml](../../data/projects/sbomit.yml) · Detail: [explorer](./site/index.html#software-consumer/sbomit)
- **Security Tooling** — tool declares no produces/consumes edges; what does it operate on?. Source: [security-tooling.yml](../../data/working-groups/security-tooling.yml) · Detail: [explorer](./site/index.html#software-producer/security-tooling)
- **Zarf** — tool declares no produces/consumes edges; what does it operate on?. Source: [zarf.yml](../../data/projects/zarf.yml) · Detail: [explorer](./site/index.html#software-consumer/zarf)

---

Generated from `data/` by `scripts/generators/gaps.py`. To update the
report, edit the relevant YAML records and run `make generate`.
