# Phase 0 Research: Audience-Driven Document and Diagram Generation

The spec has no `NEEDS CLARIFICATION` markers (the three from
`/speckit-clarify` are fully resolved). This file records the deliberate
design decisions made when filling Technical Context. Each decision
documents the chosen option, the rationale, and the alternatives rejected.

## Decision 1: Templating engine — Jinja2

**Decision**: Use Jinja2 for both Markdown and SVG generation. One
templating dependency for both output families.

**Rationale**:

- Jinja2 is the de-facto Python templating standard. Mature, sandboxed,
  predictable.
- The same engine produces both Markdown (`.md.j2` templates) and SVG
  (`.svg.j2` templates), so generators share filters, macros, and the
  loader. Lower cognitive cost than mixing engines per format.
- Jinja2 is byte-deterministic when given deterministic inputs (no
  randomness in the engine itself); combined with sorted iteration and
  no `datetime.now()` calls, output is reproducible.
- Already a transitive dependency of many Python ecosystems; adding it
  explicitly is a non-controversial 2 MB install.

**Alternatives considered**:

- **Mako**: less common, fewer maintainers, no ecosystem advantage.
  Rejected.
- **Plain string concatenation / f-strings**: works for tiny outputs;
  scales badly to the SLSA-threats SVG and the four pillar SVGs where
  the layout has dozens of templated coordinates and labels. Rejected.
- **Mustache / chevron**: logic-less by design; we need filters
  (`sort`, `groupby`, `selectattr`) for shaping the corpus, so a
  logic-less template engine adds friction. Rejected.

## Decision 2: SVG production — Jinja2 templates emitting raw SVG

**Decision**: Hand-author the diagram layouts as `.svg.j2` files that
emit raw SVG XML. No graph-layout binary (Graphviz / Mermaid / PlantUML)
participates in CI.

**Rationale**:

- Constitution Principle V requires reproducible generation from a clean
  checkout. Graph-layout libraries are notoriously environment-sensitive
  (font availability, version drift, locale) and their output is rarely
  byte-stable across machines. Hand-authored SVG is.
- The diagrams have small fixed structures: ~10 SLSA threats laid out in
  a known producer→build→package→consumer chain, and four pillar
  diagrams each laid out as an SDLC-stage column × records grid. These
  fit hand-authored layouts naturally and don't benefit from automatic
  graph layout.
- SVG is text — committed outputs can be diffed in PRs and reviewers can
  spot label or coordinate regressions visually.

**Alternatives considered**:

- **Mermaid → SVG via mermaid-cli**: requires Node.js + headless
  Chromium; rendering differs between versions; rejected for CI
  reproducibility.
- **PlantUML**: requires Java; rendering depends on bundled fonts;
  rejected.
- **Graphviz `dot` → SVG**: text input, but the auto-layout produces
  coordinates that change when input record names change length (label
  packing) — non-determinism in the geometry across record edits.
  Rejected for our specific use case.
- **drawSvg / svgwrite Python libs**: thin wrappers around SVG XML;
  add a dependency for marginal gain over a Jinja2 template. Rejected.

## Decision 3: Determinism mechanics

**Decision**: Generation is byte-deterministic by construction. Specific
rules:

1. **Sorted iteration**: All collection traversal sorts explicitly
   (`sorted(records, key=lambda r: r["id"])`). No `set` iteration
   without an intermediate sort. Jinja2 templates use the `|sort`
   filter when iterating loaded data.
2. **No clocks**: Templates do not call `datetime.now()`, `time.time()`,
   or anything time-dependent. Where a timestamp is desirable (e.g., a
   "generated from corpus snapshot of X" line), the value comes from
   the curated `retrieved` field on a source citation, not a clock.
3. **No randomness**: No `uuid4()`, no `random.shuffle()`, no
   hash-order-dependent dict iteration (Python 3.7+ insertion order is
   defined, but we still sort defensively).
4. **Stable identifiers**: Generated anchor names (Markdown headings,
   SVG element ids) derive from the record's stable `id` field, never
   from object addresses.
5. **Trailing-newline policy**: Every generated file ends with exactly
   one trailing newline. Templates use a final `\n`; generators write
   without `\r\n` translation.
6. **Encoding**: All output written as UTF-8 with no BOM.

**Rationale**: Byte-equality is what the CI gate (Decision 4) compares.
Any source of non-determinism makes the gate fail intermittently.

## Decision 4: CI determinism gate — regenerate and `git diff --exit-code`

**Decision**: A new `make verify-generated` target regenerates every
output into the working tree, then runs `git diff --exit-code -- docs/generated/`.
If anything differs, the target exits non-zero and CI fails. The
generator does not need to support a "dry run to temp dir" mode for
this; the working tree itself is the temp dir.

**Rationale**:

- Cheapest possible implementation: rely on `git`'s built-in diff. No
  bespoke comparison logic.
- Works locally identically to CI: a contributor runs `make verify-generated`
  before committing, sees any drift, and either commits the regenerated
  outputs or fixes the generator/template.
- The clean-tree assumption is easy to satisfy in CI (fresh checkout)
  and self-correcting locally (commit your changes first).

**Alternatives considered**:

- **Regenerate to a temp dir + custom Python diff**: adds complexity;
  `git diff` already handles binary, whitespace, and large files.
  Rejected.
- **Hash-based manifest comparison**: less informative diff output for
  reviewers debugging a CI failure. Rejected.

## Decision 5: "No facts outside data" enforcement (FR-006 / SC-002)

**Decision**: In v1, FR-006 is enforced *by construction*, not by a
separate lint. The generator's templates render only string-typed values
pulled from records loaded from `data/`; the loader is a small,
auditable surface (~50 lines of Python). No prose copy lives in the
templates beyond a small handful of structural labels (column headers,
section titles) that describe the schema itself, not the OSSF corpus.

**Rationale**:

- A robust "scan output for unsanctioned strings" lint is a research
  project in its own right (false positives on common English words,
  false negatives on rephrased facts). The cost-benefit at v1 is poor.
- The constitution's reproducibility gate (Decision 4) catches the
  most likely violation: a contributor hard-coding a fact in a
  template would have to also commit the regenerated output, which is
  visible in the PR diff.
- Reviewers can read the generator source and templates as part of any
  PR that changes them.

**Alternatives considered**:

- **String-presence lint**: described above; rejected as more work than
  value at v1.
- **Provenance manifests**: each output ships a JSON manifest listing
  which record ids contributed; lint checks manifest matches scanned
  content. Powerful but expensive to implement correctly. Deferred to
  a follow-up feature if FR-006 violations actually occur.

## Decision 6: Threat-mapping count assertion (FR-014 / SC-007)

**Decision**: Extend `scripts/lint_corpus.py` with two threat-mapping
invariants:

1. **Count**: `len(glob("data/threat-mappings/*.yml")) ==
   SLSA_V1_2_THREAT_COUNT`. The constant is pinned in the same file
   where `SOURCE_DOC_ENUM_COUNT` lives, mirroring the SC-001 pattern.
2. **Mitigation referential integrity**: every entry in any threat
   mapping's `mitigations[*].ref` must equal an existing
   `data/projects/<id>.yml` or `data/working-groups/<id>.yml`. The
   `unknown` literal is NOT valid here (unlike `stewarded_by` on
   projects) — if a threat has no OSSF coverage, the `mitigations`
   array is simply empty.

**Rationale**:

- Mirrors the proven SC-001 count assertion from feature 001's lint.
- Empty-array-vs-absent-file is the spec's explicit rule (FR-014 + Q3
  clarification). The lint enforces it.

**Alternatives considered**:

- **`stewarded_by`-style "unknown" allowed in mitigations**: rejected
  because the spec clarification was explicit that gaps live in the
  empty-array form, not a sentinel value.

## Decision 7: Generator CLI surface

**Decision**: One Python entry point, `scripts/generate.py`, with a
single `--target` flag accepting `overview | tac-summary | slsa-threats
| pillars | all` (default `all`). The Makefile target `make generate`
calls `--target all`.

**Rationale**:

- One entry point matches Constitution Principle V's "single documented
  command" requirement.
- The `--target` flag is useful in development (regenerate just the
  diagram you're editing without rebuilding everything) and harmless in
  CI (CI uses the default).
- Per-target modules (`scripts/generators/<name>.py`) keep
  responsibilities small and unit-testable in the future, even though
  feature 002 itself does not add a test suite (the determinism gate is
  the test).

**Alternatives considered**:

- **Per-target standalone scripts** (`scripts/generate_overview.py`,
  etc.): forces the Makefile to enumerate them and means each script
  duplicates the data-loader. Rejected.
- **Subcommands instead of `--target`**: cosmetic, equivalent semantics.
  Rejected for consistency with the rest of the project's flag style.

## Decision 8: Generated-output front-matter convention

**Decision**: Markdown outputs declare audience(s) in YAML front matter
at the top of the file:

```yaml
---
audiences: [end-user, community]
generated_by: scripts/generators/overview.py
slsa_version: "v1.2"   # only on outputs derived from threat-mappings
---
```

SVG outputs declare audiences via a `<metadata>` block embedded as the
first child of `<svg>`:

```xml
<metadata>
  <audiences>end-user community tac governing-board</audiences>
  <generated_by>scripts/generators/slsa_threats.py</generated_by>
</metadata>
```

**Rationale**:

- FR-004 requires every output declare audience(s) in machine-readable
  metadata. Markdown front matter is the de-facto Markdown standard.
- SVG `<metadata>` is the canonical SVG-spec way to attach
  machine-readable provenance to a diagram. It's invisible to viewers
  and round-trips through SVG editors.
- Auditing (does every committed output declare audiences?) becomes a
  trivial grep, which lint_corpus.py can do as a v1 generator-output
  invariant if needed.

**Alternatives considered**:

- **Adjacent `.audiences.json` files**: doubles the file count and
  decouples the metadata from the asset. Rejected.
- **HTML comments in Markdown / SVG**: less standard than front
  matter / `<metadata>`. Rejected.

## Generation runtime (SC-004)

Measured on a developer laptop (Apple Silicon, Python 3.14.5, Jinja2
3.1, PyYAML 6.0.3) against the post-US3+US4 corpus (25 project records
+ 12 working-group records + 54 threat-mapping records, producing 7
generated outputs):

```
make generate    # python scripts/generate.py --target all
  user  0.09s  sys 0.01s  wall ~0.11s   (3 consecutive runs)
```

Three orders of magnitude under SC-004's 30-second budget. The full CI
gate (`make validate && make verify-generated` chain) completes in
~0.8s including JSON Schema validation across 91 records, cross-record
lint, full regeneration, and the `git status` drift check.

Output sizes:

| File | Bytes | Notes |
|---|---|---|
| `docs/generated/overview.md` | ~5.1 KB | 25 project rows + 12 WG rows + introductory text |
| `docs/generated/tac_summary.md` | ~9.3 KB | Maturity + axis coverage + 44-entry needs-review backlog |
| `docs/generated/slsa_threats.svg` | ~25 KB | 54 threat rows × ~470 lines of SVG; 3510 px tall |
| `docs/generated/pillars/secure-production.svg` | ~7.6 KB | 30 records across 6 SDLC columns |
| `docs/generated/pillars/secure-consumption.svg` | ~6.3 KB | 20 records |
| `docs/generated/pillars/stewardship.svg` | ~5.2 KB | 11 records (the deliberately sparse pillar) |
| `docs/generated/pillars/secure-distribution.svg` | ~4.7 KB | 7 records |

Generated SVGs are intentionally tall rather than wide; the SLSA
threats SVG is 3510 px because 54 threat rows × ~50 px each grew the
height beyond a typical viewport. This is acceptable for SVGs viewed in
GitHub (which scrolls them) or for embedded display in audience docs.
