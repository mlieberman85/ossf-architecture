"""scripts/generators/overview.py

End-user / community OSSF tooling overview. Markdown output at
docs/generated/overview.md.

Audience: end-user, community.
"""

from __future__ import annotations

from typing import Any

from . import GENERATED_DIR, Output


def _wg_display_name_by_id(working_groups: list[dict[str, Any]]) -> dict[str, str]:
    return {w["id"]: w.get("name", w["id"]) for w in working_groups}


def _render_axis(values: list[dict[str, Any]]) -> str:
    """Render an axis cell (sdlc_stages or personas) as a Markdown list of values.

    Sorted alphabetically by value for determinism. Each `needs-review` entry
    is suffixed with ⚠ to satisfy FR-012.
    """
    if not values:
        return "—"
    parts = []
    for item in sorted(values, key=lambda x: x.get("value", "")):
        value = item.get("value", "?")
        if item.get("status") == "needs-review":
            parts.append(f"{value} ⚠")
        else:
            parts.append(value)
    return ", ".join(parts)


def _render_stewarded_by(project: dict[str, Any], wg_name_by_id: dict[str, str]) -> str:
    """Render the Stewarded By cell, handling `unknown` per FR-013 and ⚠ per FR-012."""
    ref = project.get("stewarded_by", "unknown")
    status = project.get("stewarded_by_status", "needs-review")
    if ref == "unknown":
        text = "unknown"
    else:
        text = wg_name_by_id.get(ref, ref)
    if status == "needs-review":
        return f"{text} ⚠"
    return text


def render(records: dict[str, list[dict[str, Any]]], env) -> list[Output]:
    projects = records["projects"]
    working_groups = records["working_groups"]
    wg_name_by_id = _wg_display_name_by_id(working_groups)

    template = env.get_template("overview.md.j2")
    # Bind helper callables into the template's render context so the
    # template can call render_axis / render_stewarded_by directly. Keeps
    # template logic minimal.
    body = template.render(
        projects=projects,
        working_groups=working_groups,
        render_axis=_render_axis,
        render_stewarded_by=lambda p: _render_stewarded_by(p, wg_name_by_id),
    )

    return [Output(
        path=GENERATED_DIR / "overview.md",
        body=body,
        audiences=("end-user", "community"),
        generated_by="scripts/generators/overview.py",
    )]
