---
audiences: [tac, governing-board]
generated_by: scripts/generators/tac_summary.py
---

# OSSF Architecture: Coverage and Review-Debt Summary

This page is **generated** from the YAML records under `data/`. Do not
edit it by hand — change the upstream record and run `make generate`.

Audiences:

- **Technical Advisory Council** — for periodic ecosystem reviews and
  steering decisions about WG scope, project lifecycle, and resourcing.
- **Governing Board** — for strategic visibility into where the
  foundation has coverage versus where gaps remain.

Corpus snapshot: **28 project records**,
**12 working-group / committee records**.

## Maturity-level counts

| upstream_status | count |
|---|---:|
| `sandbox` | 15 |
| `incubating` | 5 |
| `graduated` | 3 |
| `archived` | 0 |
| `unknown` | 5 |

## SDLC-axis coverage

Number of records (projects + working groups) carrying each SDLC value.
Multi-stage records contribute to every stage they include.

| SDLC stage | record count |
|---|---:|
| `producer` | 10 |
| `source` | 14 |
| `build` | 14 |
| `distribution` | 13 |
| `consumer` | 7 |
| `dependencies` | 7 |

## Persona-axis coverage

Number of records carrying each persona value. Multi-persona records
contribute to every persona they include.

| Persona | record count |
|---|---:|
| `software-producer` | 33 |
| `software-distributor` | 7 |
| `software-consumer` | 21 |
| `other` | 11 |

## Review-debt backlog

The full set of `needs-review` classifications across the corpus
(52 entries). Each row shows the file and JSON
pointer where the classification lives, the inferred value, and the
curator's note explaining the inference. A reviewer with a credible
upstream citation can open the file, flip `status` to `confirmed`, and
remove the note.

### SDLC-axis entries (`sdlc_stages`)

| File and pointer | Value | Curator note |
|---|---|---|
| `data/projects/bomctl.yml/sdlc_stages/0` | `distribution` *(needs-review)* | Bomctl operates on SBOMs that ship alongside distributed artifacts; tag pending upstream scoping clarification. |
| `data/projects/fuzz-introspector.yml/sdlc_stages/1` | `build` *(needs-review)* | Fuzzing happens in CI/build pipelines; confirm whether the project formally scopes the build stage. |
| `data/projects/fuzzingbrain.yml/sdlc_stages/0` | `source` *(needs-review)* | Provisional; "fuzzing" projects historically span source and build stages. Awaiting public docs to refine. |
| `data/projects/gemara.yml/sdlc_stages/0` | `source` *(needs-review)* | Governance controls often live at the source-repo level; confirm with upstream docs. |
| `data/projects/guac.yml/sdlc_stages/1` | `consumer` *(needs-review)* | Consumers query GUAC for supply-chain insights at evaluation time; confirm formal stage scoping with upstream docs. |
| `data/projects/in-toto.yml/sdlc_stages/0` | `build` *(needs-review)* | in-toto's primary concern is recording and verifying build-time steps; the spec is implemented by build platforms emitting attestations. |
| `data/projects/openbao.yml/sdlc_stages/0` | `build` *(needs-review)* | Build pipelines consume secrets from OpenBao at build time; confirm whether the project formally scopes the build stage. |
| `data/projects/openvex.yml/sdlc_stages/1` | `consumer` *(needs-review)* | Consumers ingest VEX documents during evaluation; confirm formal stage scoping. |
| `data/projects/protobom.yml/sdlc_stages/1` | `distribution` *(needs-review)* | SBOMs travel with artifacts through distribution; confirm whether the project formally scopes the distribution stage. |
| `data/projects/sbomit.yml/sdlc_stages/1` | `distribution` *(needs-review)* | Attested SBOMs travel with artifacts; confirm distribution-stage scope. |
| `data/projects/scorecard.yml/sdlc_stages/1` | `build` *(needs-review)* | Some checks (signed releases, packaging) touch the build/release stage; confirm whether to also tag `build`. |
| `data/projects/secure-agentic-framework.yml/sdlc_stages/0` | `producer` *(needs-review)* | Provisional; "agentic framework" naming suggests developer/producer tooling (likely AI-assisted). Awaiting public docs. |
| `data/projects/sigstore.yml/sdlc_stages/2` | `consumer` *(needs-review)* | Sigstore's verification flows are exercised by consumers at install time; confirm with upstream verification docs. |
| `data/projects/slsa-github-generator.yml/sdlc_stages/0` | `build` *(needs-review)* | Tool runs at build time inside CI to emit SLSA Provenance for the produced artefact. |
| `data/projects/slsa-verifier.yml/sdlc_stages/0` | `build` *(needs-review)* | Producer-side use case — building pipelines run the verifier on their inputs (e.g., reusable workflows) to enforce SLSA constraints. |
| `data/projects/slsa-verifier.yml/sdlc_stages/1` | `distribution` *(needs-review)* | Consumer-side use case — downstream distributors and end users run the verifier on artefacts pulled from registries before installing them. |
| `data/projects/slsa.yml/sdlc_stages/1` | `distribution` *(needs-review)* | SLSA provenance flows through distribution channels; confirm whether the framework formally scopes distribution-stage controls. |
| `data/working-groups/ai-ml-security.yml/sdlc_stages/1` | `distribution` *(needs-review)* | AI-model distribution practices overlap with general distribution; confirm explicit WG scoping. |
| `data/working-groups/ai-ml-security.yml/sdlc_stages/2` | `consumer` *(needs-review)* | AI-consumer verification flows are within scope; confirm explicit WG framing. |
| `data/working-groups/bear.yml/sdlc_stages/0` | `producer` *(needs-review)* | BEAR primarily targets community and workforce development rather than a specific SDLC stage; confirm whether `producer` is the appropriate placement or if a broader classification is needed. |
| `data/working-groups/global-cyber-policy.yml/sdlc_stages/0` | `producer` *(needs-review)* | Policy work indirectly shapes producer-side practices; confirm whether the WG self-identifies with a primary SDLC stage. |
| `data/working-groups/governing-board.yml/sdlc_stages/0` | `producer` *(needs-review)* | Governance shapes producer-side priorities indirectly; confirm whether a broader SDLC placement is appropriate for a Board. |
| `data/working-groups/securing-critical-projects-wg.yml/sdlc_stages/0` | `producer` *(needs-review)* | Historical scope spanned producer-side support for critical projects; confirm if the archived WG had a more specific stage focus before sunset. |
| `data/working-groups/securing-software-repositories.yml/sdlc_stages/1` | `source` *(needs-review)* | Source repositories also fall under this WG's remit per the OSSF page; confirm explicit stage scoping. |
| `data/working-groups/security-tooling.yml/sdlc_stages/0` | `source` *(needs-review)* | Security tooling spans multiple SDLC stages; many of its projects (Bomctl, Protobom, SBOMit, Fuzz Introspector) sit closer to build than source. Confirm primary stage scoping with WG charter. |
| `data/working-groups/supply-chain-integrity.yml/sdlc_stages/2` | `consumer` *(needs-review)* | Consumer-side provenance verification is in scope per stewarded projects; confirm explicit WG framing. |
| `data/working-groups/tac.yml/sdlc_stages/0` | `producer` *(needs-review)* | TAC's primary role is governance of producer-side initiatives; confirm whether a broader SDLC placement is preferred. |

### Persona-axis entries (`personas`)

| File and pointer | Value | Curator note |
|---|---|---|
| `data/projects/best-practices-badge.yml/personas/1` | `software-consumer` *(needs-review)* | Consumers reportedly use the badge as a heuristic when evaluating dependencies; confirm with upstream documentation. |
| `data/projects/criticality-score.yml/personas/1` | `other` *(needs-review)* | Funders and policy orgs reportedly use criticality scores to direct support; confirm with upstream documentation. |
| `data/projects/fuzzingbrain.yml/personas/0` | `software-producer` *(needs-review)* | Provisional; fuzzing tools typically target producers (maintainers running fuzzers). Awaiting public docs. |
| `data/projects/gemara.yml/personas/1` | `software-producer` *(needs-review)* | Maintainers may use Gemara to express their controls; confirm with upstream documentation. |
| `data/projects/guac.yml/personas/1` | `software-producer` *(needs-review)* | Producers may also publish/consume their own metadata via GUAC; confirm with upstream guidance. |
| `data/projects/in-toto.yml/personas/0` | `software-producer` *(needs-review)* | Producers integrate in-toto into their build platforms to emit attestations; consumers verify the same attestations downstream. |
| `data/projects/minder.yml/personas/1` | `other` *(needs-review)* | Compliance teams reportedly use Minder; confirm formal persona scope. |
| `data/projects/osps-baseline.yml/personas/1` | `other` *(needs-review)* | Compliance/risk reviewers may treat the baseline as a checklist; confirm formal persona scope. |
| `data/projects/osv-schema.yml/personas/2` | `software-producer` *(needs-review)* | Producers may publish OSV records for vulnerabilities in their software; confirm formal persona scope. |
| `data/projects/secure-agentic-framework.yml/personas/0` | `software-producer` *(needs-review)* | Provisional; agentic-AI security tooling typically targets producers. Awaiting public docs. |
| `data/projects/secure-agentic-framework.yml/personas/1` | `other` *(needs-review)* | Governance/policy aspects may apply if the framework addresses AI safety; awaiting public docs. |
| `data/projects/slsa-github-generator.yml/personas/0` | `software-producer` *(needs-review)* | Producers (maintainers, CI authors) install the generator into their build workflows; consumers do not run it. |
| `data/projects/slsa-verifier.yml/personas/0` | `software-producer` *(needs-review)* | Producers verify SLSA artefacts they depend on (e.g., transitive build tools) before incorporating them into their own builds. |
| `data/projects/slsa-verifier.yml/personas/1` | `software-consumer` *(needs-review)* | Consumers (manufacturers, end users) run the verifier on artefacts they install to confirm SLSA build expectations. |
| `data/projects/zarf.yml/personas/1` | `software-distributor` *(needs-review)* | Zarf reshapes the distribution model; confirm whether to classify the project as a distributor itself or a tool used by distributors. |
| `data/working-groups/bear.yml/personas/1` | `software-producer` *(needs-review)* | BEAR's work shapes the producer community indirectly via DEI initiatives; confirm scope. |
| `data/working-groups/securing-critical-projects-wg.yml/personas/1` | `other` *(needs-review)* | Funding/policy aspects may have been in scope (e.g., Alpha-Omega coordination); confirm with historical charter. |
| `data/working-groups/securing-software-repositories.yml/personas/1` | `software-producer` *(needs-review)* | Producers benefit indirectly via more-secure registries hosting their packages; confirm formal persona scope. |

### Stewardship entries (`stewarded_by`)

| File and pointer | stewarded_by value | Curator note |
|---|---|---|
| `data/projects/fuzzingbrain.yml/stewarded_by` | `unknown` *(needs-review)* | Project still in LF formation; stewarding WG not yet assigned in ossf/tac README at the 2026-06-04 retrieval. |
| `data/projects/gemara.yml/stewarded_by` | `unknown` *(needs-review)* | No WG mapping found in the ossf/tac README at the 2026-06-04 retrieval; needs upstream confirmation. |
| `data/projects/in-toto.yml/stewarded_by` | `unknown` *(needs-review)* | in-toto is a CNCF incubating project, not directly OSSF-stewarded.
Cross-foundation collaboration via the SLSA project; confirm whether
any OSSF WG formally tracks the relationship.
 |
| `data/projects/openbao.yml/stewarded_by` | `unknown` *(needs-review)* | No WG mapping found in the ossf/tac README at the 2026-06-04 retrieval; needs upstream confirmation. |
| `data/projects/oss-crs.yml/stewarded_by` | `unknown` *(needs-review)* | No WG mapping found in the ossf/tac README at the 2026-06-04 retrieval; needs upstream confirmation. |
| `data/projects/slsa-github-generator.yml/stewarded_by` | `unknown` *(needs-review)* | Lives under the slsa-framework GitHub org; OSSF stewardship not yet
researched. Likely shares stewardship with the SLSA project itself.
 |
| `data/projects/slsa-verifier.yml/stewarded_by` | `unknown` *(needs-review)* | Lives under the slsa-framework GitHub org; OSSF stewardship not yet
researched. Likely shares stewardship with the SLSA project itself.
 |

## Unknown-stewardship list

Projects whose stewarding working group cannot be determined from the
ossf/tac README at the most recent retrieval. These warrant explicit
follow-up: either an upstream PR to record the stewardship, or a record
update once the relationship is established.

| Project | File | Curator note |
|---|---|---|
| **FuzzingBrain** (`fuzzingbrain`) | `data/projects/fuzzingbrain.yml` | Project still in LF formation; stewarding WG not yet assigned in ossf/tac README at the 2026-06-04 retrieval. |
| **Gemara** (`gemara`) | `data/projects/gemara.yml` | No WG mapping found in the ossf/tac README at the 2026-06-04 retrieval; needs upstream confirmation. |
| **in-toto** (`in-toto`) | `data/projects/in-toto.yml` | in-toto is a CNCF incubating project, not directly OSSF-stewarded.
Cross-foundation collaboration via the SLSA project; confirm whether
any OSSF WG formally tracks the relationship.
 |
| **OpenBao** (`openbao`) | `data/projects/openbao.yml` | No WG mapping found in the ossf/tac README at the 2026-06-04 retrieval; needs upstream confirmation. |
| **OSS-CRS** (`oss-crs`) | `data/projects/oss-crs.yml` | No WG mapping found in the ossf/tac README at the 2026-06-04 retrieval; needs upstream confirmation. |
| **slsa-github-generator** (`slsa-github-generator`) | `data/projects/slsa-github-generator.yml` | Lives under the slsa-framework GitHub org; OSSF stewardship not yet
researched. Likely shares stewardship with the SLSA project itself.
 |
| **slsa-verifier** (`slsa-verifier`) | `data/projects/slsa-verifier.yml` | Lives under the slsa-framework GitHub org; OSSF stewardship not yet
researched. Likely shares stewardship with the SLSA project itself.
 |

## Where to go next

- For the public-facing tooling overview, see
  [`docs/generated/overview.md`](./overview.md).
- For the underlying records, see
  [`data/projects/`](../../data/projects/) and
  [`data/working-groups/`](../../data/working-groups/).
- For the project's principles and amendment procedure, see the
  [project constitution](../../.specify/memory/constitution.md).
