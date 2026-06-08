"""scripts/generators/pillars.py

Four-pillar diagrams. SVG outputs under docs/generated/pillars/.

Audiences: end-user, community, tac, governing-board.

Each pillar is a strict transpose of the persona axis: a record appears
on a pillar if and only if its `personas` array contains the
corresponding persona-axis value (per Session 2026-06-08 clarification
recorded in spec.md). Within a pillar, records are organised into
columns by SDLC stage; records spanning multiple stages appear in
multiple columns.
"""

from __future__ import annotations

from typing import Any

from . import GENERATED_DIR, Output

PILLARS = [
    ("secure-production", "Secure Production", "software-producer"),
    ("secure-distribution", "Secure Distribution", "software-distributor"),
    ("secure-consumption", "Secure Consumption", "software-consumer"),
    ("stewardship", "Stewardship", "other"),
]

# Canonical SDLC stage order (matches the constitution + feature-001 enum).
SDLC_STAGE_ORDER = (
    "producer", "source", "build", "distribution", "consumer", "dependencies",
)

# Layout constants (px) — kept here so determinism lives in code.
WIDTH = 1500
HEADER_HEIGHT = 110
COLUMN_HEADER_HEIGHT = 40
RECORD_ROW_HEIGHT = 22
COLUMN_PADDING = 20
LEFT_MARGIN = 30
BOTTOM_MARGIN = 50

# Pillar cells are narrow (~213 px usable). Names longer than ~30 chars
# overflow visually unless shortened. We prefer the longest alias that
# fits naturally; truncate only as a last resort (the <title> tooltip
# in the SVG preserves the full name for hover discovery).
MAX_DISPLAY_CHARS = 30


def _short_display(record: dict[str, Any]) -> str:
    """Pick the most informative display string that fits a pillar cell.

    Strategy:
    - Candidates = [name] + aliases.
    - Prefer the longest candidate that is ≤ MAX_DISPLAY_CHARS (most
      informative while still fitting).
    - Otherwise truncate the shortest candidate with an ellipsis.
    """
    name = record.get("name", record.get("id", "?"))
    aliases = list(record.get("aliases", []) or [])
    candidates = [name] + aliases
    fitting = [c for c in candidates if len(c) <= MAX_DISPLAY_CHARS]
    if fitting:
        return max(fitting, key=len)
    shortest = min(candidates, key=len)
    return shortest[: MAX_DISPLAY_CHARS - 1].rstrip() + "…"


def _record_has_persona(record: dict[str, Any], persona_value: str) -> bool:
    for p in record.get("personas", []) or []:
        if isinstance(p, dict) and p.get("value") == persona_value:
            return True
    return False


def _record_has_stage(record: dict[str, Any], stage_value: str) -> bool:
    for s in record.get("sdlc_stages", []) or []:
        if isinstance(s, dict) and s.get("value") == stage_value:
            return True
    return False


def _record_needs_review_on_persona(record: dict[str, Any], persona_value: str) -> bool:
    for p in record.get("personas", []) or []:
        if isinstance(p, dict) and p.get("value") == persona_value:
            return p.get("status") == "needs-review"
    return False


def _record_needs_review_on_stage(record: dict[str, Any], stage_value: str) -> bool:
    for s in record.get("sdlc_stages", []) or []:
        if isinstance(s, dict) and s.get("value") == stage_value:
            return s.get("status") == "needs-review"
    return False


def _column_records(
    pool: list[dict[str, Any]], persona_value: str, stage_value: str
) -> list[dict[str, Any]]:
    """Records belonging to one (pillar, stage) cell.

    A record appears here if its `personas` includes `persona_value` AND
    its `sdlc_stages` includes `stage_value`. Records are sorted by id
    for determinism. Each rendered row carries a `needs_review` flag
    that is True if EITHER the matching persona classification OR the
    matching stage classification is needs-review (FR-012).
    """
    items = []
    for r in pool:
        if not _record_has_persona(r, persona_value):
            continue
        if not _record_has_stage(r, stage_value):
            continue
        nr = (_record_needs_review_on_persona(r, persona_value)
              or _record_needs_review_on_stage(r, stage_value))
        items.append({
            "id": r["id"],
            "name": r.get("name", r["id"]),
            "kind": "project" if r in items else "?",  # filled by caller
            "needs_review": nr,
            "upstream_status": r.get("upstream_status"),  # only present on projects
        })
    return sorted(items, key=lambda x: x["id"])


def _build_pillar(
    pillar_id: str,
    pillar_display: str,
    persona_value: str,
    projects: list[dict[str, Any]],
    working_groups: list[dict[str, Any]],
):
    """Return (columns, total_height) for one pillar's diagram."""
    pool = []
    for p in projects:
        pool.append(dict(p, _kind="project"))
    for w in working_groups:
        pool.append(dict(w, _kind="working-group"))

    columns = []
    max_rows = 0
    for stage in SDLC_STAGE_ORDER:
        cell_records = []
        for r in pool:
            if not _record_has_persona(r, persona_value):
                continue
            if not _record_has_stage(r, stage):
                continue
            nr = (_record_needs_review_on_persona(r, persona_value)
                  or _record_needs_review_on_stage(r, stage))
            full_name = r.get("name", r["id"])
            cell_records.append({
                "id": r["id"],
                "name": full_name,
                "display": _short_display(r),
                "kind": r["_kind"],
                "needs_review": nr,
                "upstream_status": r.get("upstream_status"),
            })
        cell_records.sort(key=lambda x: x["id"])
        columns.append({"stage": stage, "records": cell_records})
        max_rows = max(max_rows, len(cell_records))

    body_height = COLUMN_HEADER_HEIGHT + max_rows * RECORD_ROW_HEIGHT
    total_height = HEADER_HEIGHT + body_height + BOTTOM_MARGIN

    # Compute total records on this pillar (deduped — a record in 3
    # stage cells still counts once).
    pillar_records = set()
    for col in columns:
        for r in col["records"]:
            pillar_records.add(r["id"])
    return columns, total_height, len(pillar_records)


def render(records: dict[str, list[dict[str, Any]]], env) -> list[Output]:
    projects = records["projects"]
    working_groups = records["working_groups"]
    template = env.get_template("pillar.svg.j2")

    outputs = []
    for pillar_id, pillar_display, persona_value in PILLARS:
        columns, total_height, record_count = _build_pillar(
            pillar_id, pillar_display, persona_value, projects, working_groups
        )

        column_width = (WIDTH - 2 * LEFT_MARGIN
                        - (len(SDLC_STAGE_ORDER) - 1) * COLUMN_PADDING) // len(SDLC_STAGE_ORDER)

        body = template.render(
            pillar_id=pillar_id,
            pillar_display=pillar_display,
            persona_value=persona_value,
            columns=columns,
            column_width=column_width,
            left_margin=LEFT_MARGIN,
            column_padding=COLUMN_PADDING,
            header_height=HEADER_HEIGHT,
            column_header_height=COLUMN_HEADER_HEIGHT,
            row_height=RECORD_ROW_HEIGHT,
            width=WIDTH,
            total_height=total_height,
            record_count=record_count,
        )

        outputs.append(Output(
            path=GENERATED_DIR / "pillars" / f"{pillar_id}.svg",
            body=body,
            audiences=("end-user", "community", "tac", "governing-board"),
            generated_by="scripts/generators/pillars.py",
        ))

    return outputs
