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
every PR — there is no separate test suite, so passing locally is
necessary and sufficient.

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
- Generating audience-facing documents (end users, community, TAC,
  Governing Board). The data layer enables this; emission is a
  separate feature.
- Cataloguing OSSF deliverables (e.g. SLSA spec) as records — they
  appear only as source citations on other records.
- Cataloguing SIGs as records in v1 (their architectural value at
  this layer is captured by their parent working group).

## Constitution amendments

Adding a new SDLC stage value, persona category, audience type, or
removing a principle requires a constitution amendment. See the
Governance section of
[`.specify/memory/constitution.md`](.specify/memory/constitution.md)
for the amendment procedure.

## Where to ask questions

(TBD — set the OSSF Security Architecture meeting + Slack channel
references here once the repo has a public home.)
