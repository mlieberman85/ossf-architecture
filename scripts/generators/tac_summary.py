"""scripts/generators/tac_summary.py

TAC / Governing-Board coverage and review-debt summary. Markdown output
at docs/generated/tac_summary.md.

Audiences: tac, governing-board.

Aggregates the project + working-group records into:
- Maturity-level counts (upstream_status histogram)
- SDLC and persona axis coverage (records-per-value histograms)
- needs-review backlog grouped by axis with file:pointer references
- Unknown-stewardship list
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from . import GENERATED_DIR, Output, REPO_ROOT

# Canonical orderings (mirrored from the constitution); used so the
# generated tables present consistent column order independent of which
# values happen to appear in the data.
SDLC_AXIS_ORDER = (
    "producer", "source", "build", "distribution", "consumer", "dependencies",
)
PERSONA_AXIS_ORDER = (
    "software-producer", "software-distributor", "software-consumer", "other",
)
MATURITY_ORDER = ("sandbox", "incubating", "graduated", "archived", "unknown")


def _rel(path: Path) -> str:
    return str(path.relative_to(REPO_ROOT))


def _maturity_counts(projects: list[dict[str, Any]]) -> list[tuple[str, int]]:
    counts: Counter[str] = Counter()
    for p in projects:
        counts[p.get("upstream_status", "unknown")] += 1
    return [(m, counts.get(m, 0)) for m in MATURITY_ORDER]


def _axis_coverage(
    records: list[dict[str, Any]], axis_field: str, value_order: tuple[str, ...]
) -> list[tuple[str, int]]:
    counts: Counter[str] = Counter()
    for r in records:
        for item in r.get(axis_field, []) or []:
            if isinstance(item, dict):
                counts[item.get("value", "?")] += 1
    return [(v, counts.get(v, 0)) for v in value_order]


def _needs_review_rows(records_with_paths: list[tuple[Path, dict[str, Any], str]]):
    """Yield (file_pointer, value, note) for every needs-review classification."""
    rows: list[dict[str, str]] = []
    for path, record, kind in records_with_paths:
        for axis_field in ("sdlc_stages", "personas"):
            for i, item in enumerate(record.get(axis_field, []) or []):
                if not isinstance(item, dict):
                    continue
                if item.get("status") == "needs-review":
                    rows.append({
                        "axis": axis_field,
                        "file_pointer": f"{_rel(path)}/{axis_field}/{i}",
                        "value": item.get("value", "?"),
                        "note": item.get("note", "(no note)"),
                        "record_kind": kind,
                    })
        if kind == "project" and record.get("stewarded_by_status") == "needs-review":
            rows.append({
                "axis": "stewarded_by",
                "file_pointer": f"{_rel(path)}/stewarded_by",
                "value": record.get("stewarded_by", "?"),
                "note": record.get("stewarded_by_note", "(no note)"),
                "record_kind": "project",
            })
    return rows


def _unknown_stewardship(projects_with_paths: list[tuple[Path, dict[str, Any]]]):
    """Projects whose stewarded_by is literally `unknown`."""
    return [
        {
            "id": p.get("id", "?"),
            "name": p.get("name", "?"),
            "file": _rel(path),
            "note": p.get("stewarded_by_note", "(no note)"),
        }
        for path, p in projects_with_paths
        if p.get("stewarded_by") == "unknown"
    ]


def _records_with_paths(records: list[dict[str, Any]], directory: str, kind: str):
    base = REPO_ROOT / "data" / directory
    out = []
    for r in records:
        rid = r.get("id")
        if rid:
            out.append((base / f"{rid}.yml", r, kind))
    return out


def render(records: dict[str, list[dict[str, Any]]], env) -> list[Output]:
    projects = records["projects"]
    working_groups = records["working_groups"]

    project_paths = [(p, r) for p, r, _ in _records_with_paths(projects, "projects", "project")]
    all_with_paths = (
        _records_with_paths(projects, "projects", "project")
        + _records_with_paths(working_groups, "working-groups", "working-group")
    )

    needs_review = _needs_review_rows(all_with_paths)
    # Group by axis for the rendered Markdown
    needs_review_by_axis = {
        axis: [r for r in needs_review if r["axis"] == axis]
        for axis in ("sdlc_stages", "personas", "stewarded_by")
    }

    template = env.get_template("tac_summary.md.j2")
    body = template.render(
        maturity_counts=_maturity_counts(projects),
        sdlc_coverage=_axis_coverage(
            projects + working_groups, "sdlc_stages", SDLC_AXIS_ORDER
        ),
        persona_coverage=_axis_coverage(
            projects + working_groups, "personas", PERSONA_AXIS_ORDER
        ),
        needs_review_by_axis=needs_review_by_axis,
        needs_review_total=len(needs_review),
        unknown_stewardship=_unknown_stewardship(project_paths),
        project_count=len(projects),
        working_group_count=len(working_groups),
    )

    return [Output(
        path=GENERATED_DIR / "tac_summary.md",
        body=body,
        audiences=("tac", "governing-board"),
        generated_by="scripts/generators/tac_summary.py",
    )]
