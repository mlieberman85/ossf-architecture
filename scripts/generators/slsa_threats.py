"""scripts/generators/slsa_threats.py

SLSA v1.2-aligned threats diagram. SVG output at
docs/generated/slsa_threats.svg.

Audiences: end-user, community, tac, governing-board.

Renders every SLSA v1.2 threat as a row grouped by category, overlaying
the OSSF projects and working groups that mitigate each one. Threats
with zero OSSF coverage (mitigations: []) are visually distinguished
per FR-010 and rendered with a "(no current OSSF coverage)" annotation.
"""

from __future__ import annotations

from typing import Any

from . import GENERATED_DIR, Output

# Category names follow the SLSA v1.2 threats taxonomy structure
# (https://slsa.dev/spec/v1.2/threats, retrieved 2026-06-08).
CATEGORY_TITLES = {
    "A": "Producer",
    "B": "Modifying the Source",
    "C": "Source Code Management",
    "D": "External Build Parameters",
    "E": "Build Process",
    "F": "Artifact Publication",
    "G": "Distribution Channel",
    "H": "Package Selection",
    "I": "Usage",
    "J": "Dependencies",
    "K": "Availability",
    "L": "Verification",
}

# Layout constants (px). Keep these as data, not magic numbers in the
# template, so determinism is owned by the generator.
WIDTH = 1400
LEFT_MARGIN = 30
HEADER_HEIGHT = 100
LEGEND_HEIGHT = 70
CATEGORY_HEADER_HEIGHT = 50
THREAT_ROW_HEIGHT = 50
BOTTOM_MARGIN = 40


def _threat_sort_key(t: dict[str, Any]) -> tuple[str, int]:
    """Sort threats first by category letter, then numerically within (A1 < A2 < ... < A10)."""
    code = t.get("threat_code", "")
    letter = code[:1]
    digits = code[1:]
    return (letter, int(digits) if digits.isdigit() else 0)


def _format_mitigation(mit: dict[str, Any], display_name_by_id: dict[str, str]) -> str:
    """Compact mitigation chip: 'sigstore' or 'sigstore?' for needs-review."""
    ref = mit.get("ref", "?")
    # Use the record id (kebab-case) for compactness; display name shows in legend.
    suffix = "?" if mit.get("status") == "needs-review" else ""
    return f"{ref}{suffix}"


def _layout(threats: list[dict[str, Any]]):
    """Compute Y positions for every group header and threat row. Returns:
    (layout_items, total_height) where each layout item is a dict with type,
    y, and the relevant payload.
    """
    items = []
    y = HEADER_HEIGHT + LEGEND_HEIGHT

    # Group threats by first letter, preserving category order from CATEGORY_TITLES
    by_letter: dict[str, list[dict[str, Any]]] = {}
    for t in threats:
        letter = t.get("threat_code", "?")[:1]
        by_letter.setdefault(letter, []).append(t)

    for letter, title in CATEGORY_TITLES.items():
        group = by_letter.get(letter, [])
        if not group:
            continue
        items.append({"type": "category", "y": y, "letter": letter, "title": title,
                      "threat_count": len(group)})
        y += CATEGORY_HEADER_HEIGHT
        for threat in sorted(group, key=_threat_sort_key):
            items.append({"type": "threat", "y": y, "threat": threat})
            y += THREAT_ROW_HEIGHT

    total_height = y + BOTTOM_MARGIN
    return items, total_height


def render(records: dict[str, list[dict[str, Any]]], env) -> list[Output]:
    threats = sorted(records["threat_mappings"], key=_threat_sort_key)
    projects = records["projects"]
    working_groups = records["working_groups"]

    # Display name lookup. Threats reference records by id; we use the
    # id (kebab-case) directly on the diagram for compactness, but
    # rendering the name in tooltips would be a future improvement.
    display_name_by_id: dict[str, str] = {}
    for p in projects:
        display_name_by_id[p["id"]] = p.get("name", p["id"])
    for w in working_groups:
        display_name_by_id[w["id"]] = w.get("name", w["id"])

    # Pre-format each threat's mitigation strings so the template doesn't
    # have to do Python in Jinja syntax.
    enriched: list[dict[str, Any]] = []
    for t in threats:
        mits = t.get("mitigations") or []
        formatted = sorted(
            [_format_mitigation(m, display_name_by_id) for m in mits if isinstance(m, dict)]
        )
        enriched.append({
            "code": t.get("threat_code", "?"),
            "label": t.get("label", "?"),
            "mitigations_str": " · ".join(formatted) if formatted else "",
            "covered": len(formatted) > 0,
        })

    items, total_height = _layout(threats)

    # Rebuild items with the enriched-threat payload (replaces the raw record).
    enriched_by_code = {e["code"]: e for e in enriched}
    final_items = []
    for it in items:
        if it["type"] == "threat":
            code = it["threat"].get("threat_code", "?")
            final_items.append({"type": "threat", "y": it["y"], "data": enriched_by_code[code]})
        else:
            final_items.append(it)

    template = env.get_template("slsa_threats.svg.j2")
    body = template.render(
        items=final_items,
        total_height=total_height,
        width=WIDTH,
        threat_count=len(threats),
        covered_count=sum(1 for e in enriched if e["covered"]),
    )

    return [Output(
        path=GENERATED_DIR / "slsa_threats.svg",
        body=body,
        audiences=("end-user", "community", "tac", "governing-board"),
        generated_by="scripts/generators/slsa_threats.py",
    )]
