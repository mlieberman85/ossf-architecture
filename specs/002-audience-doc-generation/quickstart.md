# Quickstart: Document and Diagram Generation

This quickstart shows how to regenerate every audience-targeted output,
how to add or edit threat-mapping records, and how the determinism gate
works. It assumes the implementation tasks have produced
`scripts/generate.py`, the `scripts/templates/` directory, and the
`docs/generated/` tree described in `plan.md`.

For corpus curation (project and working-group records), see the
feature-001 contributor guide at `../../../CONTRIBUTING.md` and
`../../../docs/quickstart.md`.

## Prerequisites

- The same toolchain feature 001 set up (Python 3.11+, the local venv).
- One additional dependency, `Jinja2`, installed via the updated
  `requirements-dev.txt`.

```bash
source .venv/bin/activate
pip install -r requirements-dev.txt   # picks up Jinja2 if missing
```

## Regenerate all outputs

```bash
make generate
```

Expected behaviour: writes seven files under `docs/generated/` (one
overview Markdown, one TAC/Board summary Markdown, one SLSA-aligned SVG,
four pillar SVGs). The command is byte-deterministic — a second run
produces an empty `git diff -- docs/generated/`.

To regenerate just one target during development:

```bash
python scripts/generate.py --target overview
python scripts/generate.py --target tac-summary
python scripts/generate.py --target slsa-threats
python scripts/generate.py --target pillars
```

## Verify the corpus and the committed outputs

The CI gate runs both halves; you should too before opening a PR:

```bash
make validate            # feature-001 schema + lint, now extended to threat-mappings
make verify-generated    # regenerate + git diff --exit-code -- docs/generated/
```

If `make verify-generated` exits non-zero, either:
- you (or someone) edited a record under `data/` and the committed
  outputs are stale — run `make generate` and commit the resulting
  diff; or
- you edited the generator or templates and the committed outputs are
  stale — same fix; or
- the working tree wasn't clean when you ran `make verify-generated` —
  commit or stash your changes first.

## Add or edit a threat-mapping record

The SLSA v1.2 taxonomy is pinned. The data layer contains exactly one
record per threat (records for uncovered threats have an empty
`mitigations` array — they're not missing files).

To add a new OSSF mitigation to an existing threat:

1. Open `data/threat-mappings/slsa-v1-2-<code>.yml`.
2. Append a new entry to the `mitigations` array:
   ```yaml
   - ref: <project-or-working-group-id>
     status: confirmed
     sources:
       - url: <upstream URL substantiating the mitigation>
         description: <what this source establishes>
   ```
3. Run `make validate`. The lint will fail if the `ref` doesn't match
   an existing record under `data/projects/` or `data/working-groups/`.
4. Run `make generate`. The SLSA-aligned diagram and any other affected
   outputs will pick up the new mitigation.
5. Run `make verify-generated` to confirm the committed outputs are
   now in sync.
6. Open a PR with the data record edit AND the regenerated outputs in
   the same commit set.

To pin to a later SLSA version (e.g., when SLSA v1.3 lands):

- Add a new batch of records (`slsa-v1-3-<code>.yml`), don't edit the
  v1.2 records.
- Update `SLSA_V1_2_THREAT_COUNT` / introduce `SLSA_V1_3_THREAT_COUNT`
  in `scripts/lint_corpus.py` as needed.
- Update the generator config to select which version it diagrams. (The
  spec pins v1 of this feature to v1.2; bumping is a deliberate
  follow-up.)

## How outputs declare their audiences

Every generated output declares its target audiences in
machine-readable metadata:

- Markdown files: YAML front matter at the top
  (`audiences: [end-user, community]`).
- SVG files: a `<metadata><audiences>...</audiences></metadata>` block
  as the first child of `<svg>`.

The current audience-routing convention (v1):

| Output | Audiences |
|---|---|
| `overview.md` | `end-user`, `community` |
| `tac_summary.md` | `tac`, `governing-board` |
| `slsa_threats.svg` | `end-user`, `community`, `tac`, `governing-board` |
| `pillars/*.svg` | `end-user`, `community`, `tac`, `governing-board` |

The SLSA and pillar diagrams serve all four audiences because their
content does not vary by audience (the constitution's Principle IV
forbids producing per-audience duplicates whose content is the same).
If a TAC-specific or end-user-specific diagram is ever needed, give it
its own output file; do not duplicate the existing ones.

## What this generation layer deliberately does not do

- Modify any file outside `docs/generated/` (FR-007).
- Fetch anything over the network at generation time (FR-015).
- Produce HTML, raster, or animated outputs (v1 is Markdown + SVG).
- Generate documents for audiences other than the four canonical ones.
  Adding a new audience requires a constitution amendment first.

## Troubleshooting

**`make verify-generated` fails with a non-empty diff** — see the
"Verify the corpus and the committed outputs" section above.

**`scripts/lint_corpus.py` rejects a threat-mapping record** — the
`mitigations[*].ref` value doesn't match any existing record under
`data/projects/` or `data/working-groups/`. Either the id is mistyped,
or the referenced project/WG record doesn't exist yet. The literal
`unknown` is NOT valid here; use an empty `mitigations: []` array for
"no current OSSF coverage".

**`SLSA_V1_2_THREAT_COUNT` mismatch** — the file count under
`data/threat-mappings/` no longer equals the pinned constant. Either a
threat record was added (bump the constant; document the addition in
`curation-plan.md`) or removed (likely a mistake — restore it).
