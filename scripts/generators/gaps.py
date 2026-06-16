"""scripts/generators/gaps.py

Derived structural-gap report (feature 005 US3). Reads the relationship
graph from data/ and emits docs/generated/gaps.md.

Four fixed sections, always rendered in the same order even when empty,
so the file's diff shape is stable across regenerations (FR-025).

Sections:
  1. Specifications without implementing tooling
  2. Artifacts with producers but no consumers
  3. Artifacts with consumers but no producers
  4. Tools with no modelled artifact flow

Audiences: tac, governing-board, community (FR-026 — end-users do not
need the curator-side gap view).
"""

from __future__ import annotations

from typing import Any, Callable

from . import GENERATED_DIR, Output


def _records_producing_edge(
    records: list[dict[str, Any]], target_id: str, kind: str
) -> list[dict[str, Any]]:
    """Records whose outgoing `relationships` include `(kind, target_id)`."""
    out: list[dict[str, Any]] = []
    for r in records:
        for rel in r.get("relationships") or []:
            if rel.get("kind") == kind and rel.get("target") == target_id:
                out.append(r)
                break
    return out


def _route_for_record(record: dict[str, Any]) -> str:
    """Hash route used by gap entries; mirrors script.js routeForRecord.

    Placed records (incl. matrix-placed artifacts) use `<persona>/<id>`
    with the first persona alphabetically for byte-stability. Unplaced
    artifacts use the reserved `artifact/<id>` namespace per FR-022b.
    """
    personas = sorted(
        p.get("value", "") for p in record.get("personas") or []
    )
    if personas and personas[0]:
        return f"{personas[0]}/{record['id']}"
    return f"artifact/{record['id']}"


def _format_entry(
    record: dict[str, Any], dir_name: str, hint: str
) -> str:
    """One Markdown bullet for the gap report.

    FR-024: name + YAML source path relative to docs/generated/gaps.md +
    explorer detail link + one-line "why flagged" hint.
    """
    name = record.get("name", record["id"])
    yaml_path = f"../../data/{dir_name}/{record['id']}.yml"
    explorer_url = f"./site/index.html#{_route_for_record(record)}"
    return (
        f"- **{name}** — {hint}. "
        f"Source: [{record['id']}.yml]({yaml_path}) · "
        f"Detail: [explorer]({explorer_url})"
    )


def _build_bullets(
    records_with_dir: list[tuple[dict[str, Any], str]],
    hint_for: Callable[[dict[str, Any]], str],
) -> list[str]:
    """Build sorted-by-id bullet list from a (record, dir-name) list."""
    sorted_pairs = sorted(records_with_dir, key=lambda p: p[0]["id"])
    return [_format_entry(rec, d, hint_for(rec)) for rec, d in sorted_pairs]


def render(records: dict[str, list[dict[str, Any]]], env) -> list[Output]:
    projects = records["projects"]
    working_groups = records["working_groups"]
    artifacts = records.get("artifacts", [])

    edge_sources = projects + working_groups + artifacts

    # ---------- Section 1: Specifications without implementing tooling ----------
    spec_with_dir: list[tuple[dict[str, Any], str]] = []
    for r in projects:
        if "specification" in (r.get("categories") or []):
            spec_with_dir.append((r, "projects"))
    for r in working_groups:
        if "specification" in (r.get("categories") or []):
            spec_with_dir.append((r, "working-groups"))
    for r in artifacts:
        if "specification" in (r.get("categories") or []):
            spec_with_dir.append((r, "artifacts"))

    specs_without_tooling = [
        (rec, d) for rec, d in spec_with_dir
        if not _records_producing_edge(edge_sources, rec["id"], "implements")
    ]
    specs_without_tooling_bullets = _build_bullets(
        specs_without_tooling,
        lambda _r: "no record declares `implements` for this specification",
    )

    # ---------- Sections 2 & 3: producer/consumer asymmetry on artifacts -----
    artifacts_p_no_c: list[tuple[dict[str, Any], str]] = []
    artifacts_c_no_p: list[tuple[dict[str, Any], str]] = []
    producer_counts: dict[str, int] = {}
    consumer_counts: dict[str, int] = {}

    for a in artifacts:
        producers = _records_producing_edge(edge_sources, a["id"], "produces")
        consumers = _records_producing_edge(edge_sources, a["id"], "consumes")
        producer_counts[a["id"]] = len(producers)
        consumer_counts[a["id"]] = len(consumers)
        if producers and not consumers:
            artifacts_p_no_c.append((a, "artifacts"))
        if consumers and not producers:
            artifacts_c_no_p.append((a, "artifacts"))

    artifacts_p_no_c_bullets = _build_bullets(
        artifacts_p_no_c,
        lambda rec: (
            f"artifact has producers ({producer_counts[rec['id']]}) but "
            f"zero consumers"
        ),
    )
    artifacts_c_no_p_bullets = _build_bullets(
        artifacts_c_no_p,
        lambda rec: (
            f"artifact has consumers ({consumer_counts[rec['id']]}) but "
            f"zero producers"
        ),
    )

    # ---------- Section 4: Tools with no modelled artifact flow ----------
    tool_with_dir: list[tuple[dict[str, Any], str]] = []
    for r in projects:
        if "tooling" in (r.get("categories") or []):
            tool_with_dir.append((r, "projects"))
    for r in working_groups:
        if "tooling" in (r.get("categories") or []):
            tool_with_dir.append((r, "working-groups"))
    for r in artifacts:
        if "tooling" in (r.get("categories") or []):
            tool_with_dir.append((r, "artifacts"))

    tools_no_flow = [
        (rec, d) for rec, d in tool_with_dir
        if not any(
            rel.get("kind") in ("produces", "consumes")
            for rel in (rec.get("relationships") or [])
        )
    ]
    tools_no_flow_bullets = _build_bullets(
        tools_no_flow,
        lambda _r: (
            "tool declares no produces/consumes edges; what does it "
            "operate on?"
        ),
    )

    template = env.get_template("gaps.md.j2")
    body = template.render(
        specs_without_tooling_bullets=specs_without_tooling_bullets,
        artifacts_p_no_c_bullets=artifacts_p_no_c_bullets,
        artifacts_c_no_p_bullets=artifacts_c_no_p_bullets,
        tools_no_flow_bullets=tools_no_flow_bullets,
    )

    return [
        Output(
            path=GENERATED_DIR / "gaps.md",
            body=body,
            audiences=("tac", "governing-board", "community"),
            generated_by="scripts/generators/gaps.py",
        ),
    ]
