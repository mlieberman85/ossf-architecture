# Quickstart: Architecture Explorer

This quickstart shows how to regenerate the explorer site, open it
locally, add or edit a `cell_synopses` entry, and trace what the
determinism gate enforces. It assumes the implementation tasks have
produced `scripts/generators/site.py`, the `scripts/templates/site/`
directory, and `docs/generated/site/` described in `plan.md`.

For the broader generator workflow (Markdown overview, TAC summary,
SLSA threats SVG, pillar SVGs), see
[`../002-audience-doc-generation/quickstart.md`](../002-audience-doc-generation/quickstart.md).

For corpus curation (records under `data/projects/` and
`data/working-groups/`), see
[`../001-initial-data-corpus/quickstart.md`](../001-initial-data-corpus/quickstart.md)
and the repo-root [`CONTRIBUTING.md`](../../CONTRIBUTING.md).

## Prerequisites

- The toolchain already set up by features 001 and 002 (Python 3.11+,
  the local `.venv`, the same `requirements-dev.txt`).
- A modern browser (Chromium, Firefox, Safari current major versions).

No new dependencies are introduced by this feature.

## Regenerate the site

```bash
source .venv/bin/activate
make generate
```

This regenerates every output, including the explorer site under
`docs/generated/site/`. To regenerate only the site during
development:

```bash
python scripts/generate.py --target site
```

## Open the site locally

```bash
cd docs/generated/site
python -m http.server 8000
# then open http://localhost:8000 in a browser
```

Or open `docs/generated/site/index.html` directly with
`file://`. URL-hash routing works on `file://`; only fetches of
`data.json` require a server (the browser's `file://` fetch
restrictions vary). For consistent local development, prefer
`python -m http.server`.

## Verify the corpus and the committed outputs

The CI gate is unchanged from feature 002 but now covers the site:

```bash
make validate            # schema + lint, now extended to cell_synopses
make verify-generated    # regenerate + git diff drift check for docs/generated/
```

If `make verify-generated` exits non-zero, either:

- you edited a record under `data/` (including its `cell_synopses`)
  and the committed site/Markdown/SVG outputs are stale — run
  `make generate` and commit the resulting diff; or
- you edited a generator / template / static site file and the
  committed outputs are stale — same fix; or
- the working tree wasn't clean when you ran `make verify-generated` —
  commit or stash your local changes first.

## Add or edit a `cell_synopses` entry

Per-cell synopses describe how a record applies to a specific
(SDLC stage, persona) intersection. They MUST anchor to a cell the
record actually inhabits (FR-007 in the spec).

1. Open `data/projects/<id>.yml` or `data/working-groups/<id>.yml`.
2. Confirm the record's `sdlc_stages` includes the stage you want to
   add a synopsis for, and its `personas` includes the persona.
3. Append (or create) the `cell_synopses` array:
   ```yaml
   cell_synopses:
     - sdlc_stage: build
       persona: software-producer
       synopsis: >-
         How this record applies to the build × software-producer cell, in
         one to three sentences. Plain text; the site renders it as a
         paragraph.
       status: confirmed
       sources:
         - url: <upstream URL substantiating the synopsis>
           description: <short description>
   ```
4. Run `make validate`. The lint rejects:
   - Entries whose `(sdlc_stage, persona)` is NOT in the record's own
     axes (FR-007).
   - Two entries with the same `(sdlc_stage, persona)` on one record.
   - `status: needs-review` entries without a `note`.
5. Run `make generate`. The site picks up the new synopsis.
6. Run `make verify-generated`. Commit the data edit, the regenerated
   `data.json`, and any incidentally regenerated outputs in the same
   PR. (Adding a `cell_synopses` entry typically only changes
   `docs/generated/site/data.json`.)

## How a reader uses the site

1. The site opens with **Producer** selected by default.
2. The reader clicks **Distributor**, **Consumer**, or **Other** to
   change the persona. The six SDLC columns repopulate immediately
   (no page reload) with records whose `personas` includes that value.
3. Inside any column, the reader clicks a record's cell-entry button.
   An inline synopsis expands beneath it carrying the per-cell text
   from `cell_synopses` (or the documented fallback if no synopsis is
   curated for that cell yet).
4. Clicking the record's name (a separate affordance from the
   cell-entry expand control) opens a `<dialog>` carrying the full
   record-level detail: summary, all axis placements (with
   `needs-review` flags), stewarding working group, source citations.
5. Escape closes the dialog; the persona view is preserved.
6. Tab/Shift+Tab move focus across the persona switcher → cell
   entries → currently-expanded synopsis → detail dialog (per
   FR-017, SC-010).

## JavaScript-disabled fallback

Per FR-016, readers with JavaScript disabled land on
`docs/generated/site/no-js.html`. The stub explains that JavaScript
is required for the interactive view and links to the already-
generated static artefacts:

- The four pillar SVGs from feature 002
  (`docs/generated/pillars/secure-*.svg`,
  `docs/generated/pillars/stewardship.svg`)
- The Markdown overview (`docs/generated/overview.md`)
- The TAC/Board summary (`docs/generated/tac_summary.md`)

The site does NOT generate per-persona static HTML pages; the pillar
SVGs already cover that ground.

## Troubleshooting

**`make verify-generated` fails with a non-empty diff** — see the
"Verify the corpus and the committed outputs" section above.

**`make validate` rejects a `cell_synopses` entry with
"sdlc_stage X not in record's sdlc_stages"** — the entry references
a stage the record doesn't claim to inhabit. Either add the stage to
the record's `sdlc_stages` array first (if the placement is real
and you can cite it), or correct the synopsis to reference an
existing stage.

**The site loads but the persona switcher does nothing** — open the
browser console. Most likely cause: `data.json` failed to fetch (a
CORS or `file://` restriction). Serve the site via
`python -m http.server` and reload from `http://localhost:8000`.

**A cell shows "(no cell-specific synopsis curated yet)"** —
expected when a record exists in a cell (its axes include both that
stage and that persona) but no `cell_synopses` entry has been
curated for that exact triple. Adding one is a contributor PR; see
"Add or edit a `cell_synopses` entry" above.
