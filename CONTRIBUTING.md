# Contributing to OSSF Architecture

This repo is a machine-readable map of the OpenSSF ecosystem. Every
change passes through a PR, validates against the schemas in
[`schemas/`](schemas/), and follows the principles in
[`.specify/memory/constitution.md`](.specify/memory/constitution.md).
Read the constitution first — it's short, and it answers most of the
"why does it work this way?" questions you'll have.

## One-time setup

```bash
git clone <this repo>
cd ossf-architecture
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
make validate   # should exit 0 on a clean checkout
```

`make validate` runs JSON Schema validation across every YAML record
under [`data/`](data/) plus a cross-record lint
([`scripts/lint_corpus.py`](scripts/lint_corpus.py)) that enforces
invariants JSON Schema cannot express. The same command runs in CI on
every PR.

`make verify-generated` regenerates the seven audience-targeted
artefacts under [`docs/generated/`](docs/generated/) and asserts that
the committed outputs match a fresh regeneration byte-for-byte. CI
runs both targets; for the gate to pass, your PR MUST include the
regenerated outputs alongside any data or generator changes (see
"Generating outputs" below).

There is no separate test suite — the determinism gate IS the test.

## Adding a new project record

1. Pick a stable kebab-case identifier (e.g. `scorecard`,
   `oss-vulnerability-guide`). Once minted, this id never changes;
   prior names go into the `aliases` array.
2. Create `data/projects/<id>.yml`. Use an existing record as a
   template — `data/projects/scorecard.yml` is a solid example.
3. Fill the required fields: `id`, `name`, `upstream_status`,
   `summary`, ≥1 `sdlc_stages`, ≥1 `personas`, `stewarded_by` (use
   `unknown` if you don't know yet — see below), `stewarded_by_status`,
   ≥1 `sources`.
4. For every classification (axis placement, stewardship reference),
   set `status` to either:
   - `confirmed` — directly supported by an upstream statement.
     Include ≥1 `sources` entry pointing at that statement.
   - `needs-review` — your inference. Add a `note` field that explains
     the inference in enough detail that a reviewer can verify or
     challenge it.
5. Run `make validate`. Fix any schema errors. Open a PR.

## Adding a new working group / committee / SIG record

Same pattern under [`data/working-groups/`](data/working-groups/). The
`type` field is one of `working-group`, `committee`, `sig`, or `other`.
The TAC and Governing Board are catalogued as committees with persona
`other` (governance).

## The `needs-review` workflow

`needs-review` is a first-class state, not a failure. A record can be
`confirmed`-correct overall and still carry individual `needs-review`
classifications inside it — that's healthy data, not broken data.

To see the current review backlog:

```bash
python scripts/lint_corpus.py --list-needs-review
```

Output is `<file>:<json-pointer><TAB><note>`, one line per
`needs-review` classification. The list is the basis for follow-up PRs
that flip `needs-review` to `confirmed` (with sources) or change the
classification entirely.

**Who can flip `needs-review` to `confirmed`?** Anyone with a credible
upstream citation that supports the classification. A reviewer who is
also a maintainer of the relevant project or working group should
indicate that in the PR description so other reviewers can weigh in.

## Source citations

Every record requires at least one record-level `sources` entry, and
each `confirmed` classification should carry its own per-classification
`sources` entry where practical. "Authoritative" upstream sources are:

- OSSF-controlled pages (`openssf.org`, `openssf.org/about/*`,
  `openssf.org/community/*`, `openssf.org/projects/*`).
- OSSF-recognised repositories (`github.com/ossf/*`, plus
  project-specific repos under `github.com/sigstore/`,
  `github.com/guacsec/`, etc.).
- Project home pages and documentation that the project itself
  links from its OSSF-side entry.

Cite the most specific upstream artifact that supports the claim. The
ossf/tac README is the authoritative source for project-to-working-group
stewardship mappings.

## Excluding source-list entries

If a source-doc entry shouldn't become a project record (e.g. it's a
section heading, broken link, or non-OSSF item), record the decision
under `data/exclusions/<id>.yml` with the verbatim excerpt, the source
URL, the rationale, and the date of the decision. Don't silently drop
entries — exclusions exist so future curators can audit the call.

## Generating outputs

Every change that touches `data/` or `scripts/generators/` (or
`scripts/templates/`) MUST regenerate the affected outputs under
`docs/generated/` in the same PR. The CI determinism gate will fail
otherwise.

```bash
make generate          # regenerate all seven outputs (~0.1 second)
make verify-generated  # what CI runs; fails on any drift
```

If `make verify-generated` flags drift you didn't expect, it usually
means one of:

- You forgot `make generate` after a data edit. Run it and commit the
  regenerated `docs/generated/` files.
- A generator or template changed and the committed outputs are stale.
  Same fix.
- Your working tree wasn't clean when you ran `verify-generated` (the
  target uses `git status --porcelain`, which considers untracked
  files in `docs/generated/` to be drift). Commit or stash first.

### Adding a new threat-mapping mitigation

When you find an upstream citation that an OSSF project or working
group addresses a SLSA v1.2 threat we currently mark as a gap:

1. Open `data/threat-mappings/slsa-v1-2-<code>.yml`.
2. Append to the `mitigations` array:
   ```yaml
   - ref: <project-or-working-group-id>
     status: confirmed
     sources:
       - url: <URL substantiating the mitigation>
         description: <short description>
   ```
3. `make validate` — lint checks `ref` resolves to an existing record.
4. `make generate` — the SLSA diagram picks up the new mitigation.
5. `make verify-generated` — confirms the regenerated SVG matches.
6. Commit both the data edit and the regenerated SVG.

### Adding a record that changes pillar membership

Editing a project or working group's `personas` array changes which
pillar diagram(s) the record appears on. After the edit:

```bash
make generate          # regenerates the four pillar SVGs
make verify-generated  # confirms the diff
```

The pillar membership rule is a strict transpose of the persona axis
(per the Session 2026-06-08 clarification on feature 002): a record
appears on a pillar if and only if its `personas` array includes the
pillar's corresponding persona-axis value. There are no curator
overrides or keyword heuristics.

### Adding or editing a `cell_synopses` entry

Per-cell synopses describe how a record applies to one specific
(SDLC stage, persona) intersection. The interactive explorer (feature
003) renders them on cell expand. Each entry MUST anchor to a cell
the record actually inhabits (FR-007); the lint rejects mismatches.

1. Open `data/projects/<id>.yml` or `data/working-groups/<id>.yml`.
2. Confirm the record's `sdlc_stages` includes the stage you want to
   add a synopsis for, and its `personas` includes the persona.
3. Append (or create) the `cell_synopses` array:
   ```yaml
   cell_synopses:
     - sdlc_stage: build
       persona: software-producer
       synopsis: >-
         How this record applies to the build × software-producer cell,
         in one to three sentences. Plain text; the site renders it as
         a paragraph.
       status: confirmed
       sources:
         - url: <upstream URL substantiating the synopsis>
           description: <short description>
   ```
4. `make validate` — lint rejects:
   - Entries whose `(sdlc_stage, persona)` is not in the record's own
     axes (FR-007).
   - Two entries with the same `(sdlc_stage, persona)` on one record.
   - `status: needs-review` entries without a `note`.
5. `make generate` — the explorer picks up the new synopsis on next
   page open.
6. `make verify-generated` — commit the data edit and the
   regenerated `docs/generated/site/data.json` (the only site file
   that changes when synopses change) in the same PR.

## What goes in a PR description

- One-sentence summary of what the PR changes (which records, which
  fields).
- For changes that flip `needs-review` to `confirmed`: the upstream
  citation supporting the flip.
- For new records: the source(s) you used to populate the
  classifications.
- For records you remove: why (e.g. project sunset upstream).

Reviewers should:
- Confirm `make validate` passes (CI gates this, but eyeballing the
  diff catches things like a wrong WG id that schema validation
  alone won't catch).
- Spot-check two or three claimed citations to make sure they
  substantiate the classification.
- For non-trivial changes to scope (new WG, new persona category,
  new SDLC stage value), note that a constitution amendment is
  required first — these changes should not slip through a data-only
  PR.

## What's deliberately out of scope

- Auto-synchronising with upstream OSSF sources. The corpus is
  point-in-time; a future feature will define refresh cadence.
- Cataloguing OSSF deliverables (e.g. Concise Guide) as records — they
  appear only as source citations on other records.
- Cataloguing SIGs as records (their architectural value at this
  layer is captured by their parent working group).
- HTML and raster (PNG/JPEG) output formats — Markdown and SVG only.
- Threat models other than SLSA v1.2 (e.g., NIST SSDF, OWASP). Adding
  another taxonomy would require its own record type and schema.

## Constitution amendments

Adding a new SDLC stage value, persona category, audience type, or
removing a principle requires a constitution amendment. See the
Governance section of
[`.specify/memory/constitution.md`](.specify/memory/constitution.md)
for the amendment procedure.

## Where to ask questions

(TBD — set the OSSF Security Architecture meeting + Slack channel
references here once the repo has a public home.)
