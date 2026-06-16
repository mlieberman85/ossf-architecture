# Phase 0 Research — Categories, Relationships, and Artifact Records

Feature 005 has no NEEDS CLARIFICATION markers — the three clarify
questions resolved the high-impact UX unknowns (filter OR semantics,
artifact matrix placement, `#artifact/<id>` namespace). This document
captures decisions for the remaining implementation choices and the
external corpora consulted for the seed artifact set.

---

## Decision 1: Cycle detection for `superseded-by` and `extends`

**Decision**: Run a standard DFS-with-three-colour-marking cycle
detector once per verb at lint time, treating relationships of that verb
as directed edges between record ids. `superseded-by` cycles fail lint;
`extends` cycles produce a warning but do not fail.

**Rationale**:

- `superseded-by` is semantically anti-symmetric (X is replaced by Y
  implies Y was created after X); a cycle would mean X superseded by Y
  superseded by X, which is nonsensical. Hard fail is right.
- `extends` is closer to mathematical extension; weird cross-references
  do occasionally happen in real specifications (X extends Y, Y
  extends X with disjoint sections). A warning surfaces it without
  blocking merges.
- The corpus is small (≤60 records this feature, ≤200 long-term). DFS
  is O(V+E) and effectively instantaneous. No reason to over-engineer.

**Alternatives considered**:

- Tarjan's SCC algorithm — overkill for a corpus this size and harder
  for new contributors to read.
- No cycle detection (let humans catch it in review) — feature 003
  established that lint, not review, is the safety net for corpus
  invariants. Stay consistent.

---

## Decision 2: Reverse-edge index — precompute server-side vs. compute in JS

**Decision**: Precompute the reverse-edge (incoming-relationship) index
in `scripts/generators/site.py` and emit it into `data.json` as a
per-record `incoming: [{kind, source_id}]` array sorted by
`(kind, source_id)`.

**Rationale**:

- Generation is already deterministic and sorted; computing the reverse
  index here keeps the byte-stable property without any extra effort.
- Keeps the JS dumb: rendering a detail dialog is `for (const e of
  record.incoming)` rather than `for (const r of allRecords) for (const
  rel of r.relationships) if (rel.target === me) {...}`. Faster, fewer
  bugs, easier to read.
- The size cost is bounded — each edge appears twice in `data.json`
  (once as outgoing on its source, once as incoming on its target), so
  total payload growth is ~2× the edge count. With ~50 edges at launch,
  that's ~5 KB additional.

**Alternatives considered**:

- Compute incoming edges in JS at load time by scanning every record's
  `relationships` array. Works fine performance-wise, but each detail
  dialog open would re-scan or the JS would need a memoised index built
  on first load. The generator-side index is simpler and more
  deterministic.
- Emit a separate `relationships.json` file with the full edge list and
  let the JS join it against records. Adds a second fetch on page load
  for no win.

---

## Decision 3: Category enum values and rationale

**Decision**: Fix the v1 category enum at exactly these eight values:

| Value           | Meaning                                                                 | Example records       |
|-----------------|-------------------------------------------------------------------------|-----------------------|
| `specification` | A normative document defining an interface, format, or process.         | SLSA, Gemara, in-toto, SBOM specs (CycloneDX, SPDX), VEX |
| `tooling`       | An executable tool, library, or CLI that does work for a user.          | Scorecard, sigstore (cosign), GUAC, slsa-verifier, syft |
| `best-practices`| Curated guidance documents and frameworks for adoption (not specs).     | SLSA (also a spec), OpenSSF Best Practices Badge, Secure Software Development Framework |
| `framework`     | A coordinated bundle of guidance + tooling + processes (broader than a spec). | SSDF, Sigstore (as ecosystem) |
| `service`       | A hosted offering — a thing you connect to rather than install.         | npm/PyPI/Maven (registries — once curated), Sigstore public good infrastructure |
| `data-source`   | A maintained dataset other tooling consumes.                            | OSV, deps.dev, CVE list, GHSA |
| `education`     | Materials whose primary product is human learning.                      | OpenSSF Education WG outputs, courses, guides |
| `governance`    | Cross-cutting governance / risk / compliance / advocacy work.           | TAC, Governing Board, Global Cyber Policy WG, BEAR WG |

**Rationale**:

- These values come from auditing the existing 37 records and asking
  "what kind of thing is this?". Each existing record fits at least one
  value; SLSA legitimately fits two (spec + best-practices), which is
  why categories is multi-valued (FR-001).
- We deliberately separate `specification` (the document) from
  `framework` (the broader programme around it). SLSA is both, but
  SSDF is more framework than spec — important to keep them distinct.
- `governance` here is the *category* label and is independent of the
  unresolved `governance` SDLC enum value (still constitution-level
  TODO). The two will eventually rhyme but live in different schemas.
- The enum is intentionally small to keep curation tractable. New
  values require a MINOR schema bump per Principle III — exactly the
  discipline already in place for personas and SDLC stages.

**Alternatives considered**:

- An open string field. Rejected — Principle II's "classification data
  MUST be enumerable values validated by the schema, never free text"
  applies to all classification facets, not just the two-axis pair.
- Three values only (`specification`, `tooling`, `other`). Too coarse;
  loses the ability to distinguish a hosted service (Sigstore public
  good) from a tool (cosign) from a dataset (OSV) — readers ask those
  questions.
- Including `wg` or `working-group` as a category. Rejected — that's
  what `kind` already encodes. Categories describe *the work*, not
  *the corpus record type*.

---

## Decision 4: Seed artifact records and confirmed relationships

**Decision**: Launch with six artifact records and at least ten
`confirmed`-status relationships spanning the SLSA / in-toto / SBOM
neighbourhood. The minimum seed list:

| Artifact id              | Display name                | Why it's first |
|--------------------------|-----------------------------|----------------|
| `slsa-provenance`        | SLSA Provenance             | Drives the user's worked example. |
| `in-toto-attestation`    | in-toto Attestation         | The envelope SLSA Provenance ships in; foundational. |
| `sbom`                   | Software Bill of Materials  | Spans both producer and consumer; necessary for VEX/OSV linkage. |
| `vex`                    | Vulnerability Exploitability eXchange | Pairs with SBOM and OSV; central to consumer flows. |
| `sarif`                  | SARIF                       | Output of static analysis / Scorecard checks. |
| `osv-record`             | OSV Record                  | The data shape OSV publishes; central to vuln tooling. |

Plus ≥10 confirmed edges:

1. SLSA `produces` slsa-provenance
2. in-toto `extends` (no — `extends` is for specs extending specs; use)
   in-toto `produces` in-toto-attestation
3. slsa-github-generator `implements` SLSA (new project record)
4. slsa-github-generator `produces` slsa-provenance
5. slsa-verifier `implements` SLSA
6. slsa-verifier `consumes` slsa-provenance
7. guac `consumes` slsa-provenance
8. guac `consumes` sbom
9. cyclonedx-spec or spdx-spec — pick one — `extends`/relates to `sbom`
10. scorecard `produces` sarif

This list is in `data-model.md` for the implementation phase to follow.

**Rationale**:

- The user's worked example (SLSA Generator / SLSA Verifier / GUAC /
  SLSA Provenance) is explicitly modeled.
- in-toto is the foundation underneath SLSA — modeling it first lets
  later contributors hang Sigstore attestations off the same vertex.
- SBOM + VEX + OSV is the second neighbourhood — distribution and
  consumer flows.
- SARIF is the artifact form of Scorecard's output, closing the loop
  on a tool we already have.

**Alternatives considered**:

- Seed with only one artifact (slsa-provenance) and one relationship
  pattern. Too thin to make `gaps.md` interesting on day one (SC-005
  needs 3 distinct gaps; that's hard with a tiny graph).
- Seed exhaustively (every artifact mentioned anywhere in the OSSF
  ecosystem). Outside the scope of this feature; curation work that
  belongs to the post-launch review-debt burn-down.

---

## Decision 5: Hash-route reservation and `script.js` parsing

**Decision**: The first hash segment is parsed as:

1. If it equals the literal string `artifact`, the route is
   `#artifact/<id>` (FR-022b case b). Open the detail panel for
   `<id>` regardless of the active persona; do not change the active
   persona.
2. Otherwise, if it matches one of the four canonical persona enum
   values (`software-producer`, `software-distributor`,
   `software-consumer`, `other`), set that as the active persona and
   open the detail panel for `<id>` (FR-022b case a).
3. Otherwise the route is invalid; show the explorer with no detail
   panel open and the default persona (`software-producer`).

The token `artifact` is **reserved** — no persona enum value may equal
`artifact`, and lint enforces this with a static assertion in
`scripts/generators/site.py`.

**Rationale**:

- Two prefixes (`<persona>` and `artifact`) cleanly partition the
  detail-panel-routable record space.
- Keeping the reservation enforced in code (not just convention)
  prevents a future Principle II expansion (e.g., adding a `governance`
  persona) from accidentally colliding with `artifact`.

**Alternatives considered**:

- Always use `#detail/<id>` regardless of placement. Loses the
  active-persona context for matrix records, which feature 003
  intentionally encoded in the URL so a refresh round-trips the view.
- Use a query string instead of hash. Doesn't survive the
  `file://` open-locally case and adds CORS complexity for fetch-based
  navigation. Hash works everywhere.

---

## Decision 6: Empty-filter UX (deferred-low from clarify)

**Decision**: When the active category filter yields zero records under
the current persona, render a single `<p class="empty-state">No records
match the current filter. Toggle a chip to see more.</p>` in the matrix
area. No animation, no toast. The chip row remains visible and
interactive.

**Rationale**:

- Matches the existing "loading corpus…" empty-state idiom in feature
  003's templates. Same component, different message.
- A toast or modal would draw too much attention to a low-stakes
  no-match. The text message is sufficient, and screen-reader users
  benefit from it being in the same live region as the matrix.

---

## Decision 7: Artifact badge visual treatment

**Decision**: Cell entries for artifact records render with:

1. `<em>` wrapping the record name (italic), **and**
2. A trailing inline `<span class="artifact-badge">artifact</span>` with
   small uppercase styling.

The badge text is plain English (no emoji) for screen-reader
friendliness. The colour comes from a new CSS variable
`--artifact-accent` set to a muted purple distinct from the existing
needs-review yellow.

**Rationale**:

- Italic alone is too subtle when scanning a long column; the textual
  badge makes the kind obvious at a glance.
- Two affordances (italic + badge) means the kind survives both colour
  blindness and screen readers.
- The badge text is sortable and copy-pasteable, unlike an icon.

**Alternatives considered**:

- An emoji glyph (📄, ⚙️). Rejected — emojis ship inconsistent
  per-platform glyphs and add a11y noise.
- Background tint on the whole cell entry. Rejected — too loud; the
  matrix already uses background to indicate hover/focus.
