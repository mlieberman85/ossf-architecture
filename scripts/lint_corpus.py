#!/usr/bin/env python3
"""scripts/lint_corpus.py

Cross-record invariants over the OSSF architecture corpus.

Schema validation lives in `scripts/validate.sh` (via `check-jsonschema`);
this script enforces what JSON Schema cannot express:

  1. Referential integrity of `stewarded_by` on project records.
  2. Identifier uniqueness across record types.
  3. (Future, US1 task T021) Source-list coverage assertion.

Also exposes `--list-needs-review`, which emits one line per `needs-review`
classification across the corpus so reviewers can enumerate the review
backlog without reading prose (FR-010, SC-005).
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"

PROJECTS_DIR = DATA_DIR / "projects"
WORKING_GROUPS_DIR = DATA_DIR / "working-groups"
ARTIFACTS_DIR = DATA_DIR / "artifacts"
EXCLUSIONS_DIR = DATA_DIR / "exclusions"
THREAT_MAPPINGS_DIR = DATA_DIR / "threat-mappings"

# Feature 005 reserved tokens. The hash-route parser in the explorer
# reserves "artifact" as a first-segment namespace (FR-022b). Persona
# enum values MUST NOT collide with this token.
RESERVED_HASH_TOKENS: set[str] = {"artifact"}
PERSONA_VALUES: set[str] = {
    "software-producer",
    "software-distributor",
    "software-consumer",
    "other",
}
assert not (PERSONA_VALUES & RESERVED_HASH_TOKENS), (
    "Persona enum collides with a reserved hash-route token: "
    f"{PERSONA_VALUES & RESERVED_HASH_TOKENS}"
)

# SC-001 coverage floor: project count + exclusion count MUST be at least
# the source-doc enumeration as of the most recent snapshot. The constant
# is pinned to the 2026-06-03 snapshot recorded in
# specs/001-initial-data-corpus/curation-plan.md (23 listed + 2 in LF
# formation per the source doc). Bump only when re-pinning the snapshot;
# additions above the floor are allowed (e.g., feature 005 added
# slsa-github-generator, slsa-verifier, and in-toto to model SLSA-tooling
# producer/consumer relationships). The gate guards against record loss
# during refactors, not against legitimate corpus growth.
SOURCE_DOC_ENUM_COUNT = 25

# SC-007 coverage for feature 002: threat-mapping count MUST equal the
# pinned SLSA v1.2 threat count. The count below is pinned to the
# 2026-06-08 snapshot of https://slsa.dev/spec/v1.2/threats: 1 producer
# threat (A1) + 16 source-control threats (B1-B16) + 2 source-platform
# (C1-C2) + 5 build-input (D1-D5) + 7 build-process (E1-E7) + 4
# publication (F1-F4) + 6 distribution (G1-G6) + 2 package-selection
# (H1-H2) + 1 usage (I1) + 4 dependency (J1-J4) + 4 availability (K1-K4)
# + 2 verification (L1-L2) = 54 threats. Bump only when re-pinning to a
# newer SLSA version (would also require adding new records or
# adjusting the schema's slsa_version enum).
SLSA_V1_2_THREAT_COUNT: int | None = 54


@dataclass
class Record:
    path: Path
    kind: str
    data: dict


def _load_records(directory: Path, kind: str) -> list[Record]:
    if not directory.is_dir():
        return []
    out: list[Record] = []
    for path in sorted(directory.glob("*.yml")) + sorted(directory.glob("*.yaml")):
        if path.name == ".gitkeep":
            continue
        with path.open("r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        if not isinstance(data, dict):
            print(f"{path}: not a YAML mapping", file=sys.stderr)
            sys.exit(1)
        out.append(Record(path=path, kind=kind, data=data))
    return out


def _check_id_uniqueness_across_types(records: Iterable[Record]) -> list[str]:
    seen: dict[str, Record] = {}
    errors: list[str] = []
    for rec in records:
        rec_id = rec.data.get("id")
        if not rec_id:
            errors.append(f"{rec.path}: missing 'id'")
            continue
        if rec_id in seen:
            other = seen[rec_id]
            errors.append(
                f"{rec.path}: id '{rec_id}' also used by {other.path}"
            )
        else:
            seen[rec_id] = rec
        if rec.path.stem != rec_id:
            errors.append(
                f"{rec.path}: filename stem '{rec.path.stem}' "
                f"does not equal id '{rec_id}'"
            )
    return errors


def _check_stewarded_by_referential_integrity(
    projects: Iterable[Record], working_groups: Iterable[Record]
) -> list[str]:
    wg_ids = {r.data.get("id") for r in working_groups if r.data.get("id")}
    errors: list[str] = []
    for proj in projects:
        target = proj.data.get("stewarded_by")
        if target is None:
            errors.append(f"{proj.path}: missing 'stewarded_by'")
            continue
        if target == "unknown":
            continue
        if target not in wg_ids:
            errors.append(
                f"{proj.path}: stewarded_by '{target}' does not match any "
                f"working-group record"
            )
    return errors


def _check_cell_synopses_invariants(
    records: Iterable[Record],
) -> list[str]:
    """Enforce FR-007 (anchored placement), no-duplicate (stage, persona), needs-review note.

    Only applies to records that carry a `cell_synopses` array (projects and
    working groups; the field is optional and defaults to empty).
    """
    errors: list[str] = []
    for rec in records:
        synopses = rec.data.get("cell_synopses") or []
        if not synopses:
            continue
        # Record's own axis values (the set of cells the record can legitimately occupy).
        own_stages = {
            s.get("value") for s in rec.data.get("sdlc_stages", []) or []
            if isinstance(s, dict)
        }
        own_personas = {
            p.get("value") for p in rec.data.get("personas", []) or []
            if isinstance(p, dict)
        }
        seen_pairs: set[tuple[str, str]] = set()
        for i, entry in enumerate(synopses):
            if not isinstance(entry, dict):
                continue
            stage = entry.get("sdlc_stage")
            persona = entry.get("persona")
            # 1. Anchored placement (FR-007)
            if stage not in own_stages:
                errors.append(
                    f"{rec.path}/cell_synopses/{i}: sdlc_stage '{stage}' "
                    f"is not in this record's sdlc_stages[*].value"
                )
            if persona not in own_personas:
                errors.append(
                    f"{rec.path}/cell_synopses/{i}: persona '{persona}' "
                    f"is not in this record's personas[*].value"
                )
            # 2. No duplicate (stage, persona) within a record
            pair = (stage, persona)
            if pair in seen_pairs:
                errors.append(
                    f"{rec.path}/cell_synopses/{i}: duplicate (sdlc_stage, persona) "
                    f"pair {pair} — consolidate into a single entry"
                )
            else:
                seen_pairs.add(pair)
            # 3. needs-review note (defence-in-depth; schema also enforces)
            if entry.get("status") == "needs-review" and not (entry.get("note") or "").strip():
                errors.append(
                    f"{rec.path}/cell_synopses/{i}: status is needs-review "
                    f"but `note` is empty or missing"
                )
    return errors


def _check_artifact_placement_consistency(
    artifacts: Iterable[Record],
) -> list[str]:
    """Both-or-neither placement on artifact records (FR-011 / spec edge case).

    An artifact may carry both `sdlc_stages` and `personas` (then it renders
    as a matrix cell entry, FR-022a) or neither (then it is relationship-only).
    Declaring one without the other is a lint failure — the matrix needs both
    to render a cell entry.
    """
    errors: list[str] = []
    for rec in artifacts:
        has_stages = bool(rec.data.get("sdlc_stages"))
        has_personas = bool(rec.data.get("personas"))
        if has_stages != has_personas:
            missing = "personas" if has_stages else "sdlc_stages"
            present = "sdlc_stages" if has_stages else "personas"
            errors.append(
                f"{rec.path}: artifact placement incomplete — has "
                f"{present} but not {missing} (both or neither required)"
            )
    return errors


def _detect_directed_cycles(
    edges: dict[str, set[str]],
) -> list[list[str]]:
    """Return cycles in a directed graph using DFS three-colour marking.

    Each cycle is returned as a list of node ids starting and ending at the
    same node. Deterministic — sorts vertices and adjacency for stable output.
    """
    WHITE, GREY, BLACK = 0, 1, 2
    colour: dict[str, int] = {v: WHITE for v in edges}
    parent: dict[str, str | None] = {v: None for v in edges}
    cycles: list[list[str]] = []
    seen_cycle_signatures: set[tuple[str, ...]] = set()

    def visit(node: str) -> None:
        colour[node] = GREY
        for nxt in sorted(edges.get(node, set())):
            if nxt not in colour:
                continue  # edge to a node not in the source-side index
            if colour[nxt] == WHITE:
                parent[nxt] = node
                visit(nxt)
            elif colour[nxt] == GREY:
                # Found a back-edge node -> nxt; reconstruct the cycle.
                cycle = [nxt, node]
                walker = parent.get(node)
                while walker is not None and walker != nxt:
                    cycle.append(walker)
                    walker = parent.get(walker)
                cycle.append(nxt)
                cycle.reverse()
                signature = tuple(sorted(cycle))
                if signature not in seen_cycle_signatures:
                    seen_cycle_signatures.add(signature)
                    cycles.append(cycle)
        colour[node] = BLACK

    for v in sorted(edges):
        if colour[v] == WHITE:
            visit(v)
    return cycles


def _check_relationship_invariants(
    records: Iterable[Record],
) -> tuple[list[str], list[str]]:
    """Enforce FR-006/007/008/009 on relationships.

    Returns (errors, warnings). Errors fail lint; warnings are reported on
    stderr but do not change the exit code (per FR-009: extends cycles warn).
    """
    records_list = list(records)
    all_ids = {r.data.get("id") for r in records_list if r.data.get("id")}
    errors: list[str] = []
    warnings: list[str] = []

    # Build per-verb adjacency for cycle detection (FR-009).
    superseded_edges: dict[str, set[str]] = {rid: set() for rid in all_ids}
    extends_edges: dict[str, set[str]] = {rid: set() for rid in all_ids}

    for rec in records_list:
        rec_id = rec.data.get("id")
        rels = rec.data.get("relationships") or []
        if not rels:
            continue
        seen_kind_target: set[tuple[str, str]] = set()
        for i, rel in enumerate(rels):
            if not isinstance(rel, dict):
                continue
            kind = rel.get("kind")
            target = rel.get("target")
            # FR-006: target resolves to a known record id.
            if target not in all_ids:
                errors.append(
                    f"{rec.path}/relationships/{i}: target '{target}' "
                    f"does not match any record id"
                )
                continue
            # FR-007: no self-edges.
            if target == rec_id:
                errors.append(
                    f"{rec.path}/relationships/{i}: self-relationship "
                    f"(target equals own id '{rec_id}')"
                )
                continue
            # FR-008: no duplicate (kind, target).
            key = (kind, target)
            if key in seen_kind_target:
                errors.append(
                    f"{rec.path}/relationships/{i}: duplicate "
                    f"relationship ({kind} → {target})"
                )
                continue
            seen_kind_target.add(key)
            # Adjacency for cycle checks.
            if kind == "superseded-by":
                superseded_edges[rec_id].add(target)
            elif kind == "extends":
                extends_edges[rec_id].add(target)

    # FR-009: superseded-by cycles fail.
    for cycle in _detect_directed_cycles(superseded_edges):
        errors.append(
            "superseded-by cycle: " + " → ".join(cycle)
        )
    # FR-009: extends cycles warn but do not fail.
    for cycle in _detect_directed_cycles(extends_edges):
        warnings.append(
            "extends cycle (warning, non-blocking): " + " → ".join(cycle)
        )

    return errors, warnings


def _check_threat_mapping_invariants(
    threat_mappings: Iterable[Record],
    projects: Iterable[Record],
    working_groups: Iterable[Record],
) -> list[str]:
    """Enforce: mitigations[*].ref resolves to a project or WG record; no 'unknown'."""
    valid_refs = {
        r.data.get("id") for r in projects if r.data.get("id")
    } | {
        r.data.get("id") for r in working_groups if r.data.get("id")
    }
    errors: list[str] = []
    for tm in threat_mappings:
        mitigations = tm.data.get("mitigations") or []
        for i, mit in enumerate(mitigations):
            if not isinstance(mit, dict):
                continue
            ref = mit.get("ref")
            if ref == "unknown":
                errors.append(
                    f"{tm.path}/mitigations/{i}: 'unknown' is not a valid mitigation ref "
                    f"(gaps live in an empty mitigations[] array, not in a sentinel ref)"
                )
                continue
            if ref not in valid_refs:
                errors.append(
                    f"{tm.path}/mitigations/{i}: ref '{ref}' does not match any "
                    f"project or working-group record"
                )
    return errors


def _iter_needs_review(records: Iterable[Record]) -> Iterable[tuple[Path, str, str]]:
    """Yield (path, json-pointer, note) for every needs-review classification."""
    for rec in records:
        for axis_field in ("sdlc_stages", "personas"):
            values = rec.data.get(axis_field) or []
            for i, item in enumerate(values):
                if not isinstance(item, dict):
                    continue
                if item.get("status") == "needs-review":
                    pointer = f"/{axis_field}/{i}"
                    note = item.get("note", "(no note)")
                    yield rec.path, pointer, note
        if rec.kind == "project":
            if rec.data.get("stewarded_by_status") == "needs-review":
                pointer = "/stewarded_by"
                note = rec.data.get("stewarded_by_note", "(no note)")
                yield rec.path, pointer, note


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--list-needs-review",
        action="store_true",
        help="Print every needs-review classification across the corpus and exit 0.",
    )
    args = parser.parse_args()

    projects = _load_records(PROJECTS_DIR, "project")
    working_groups = _load_records(WORKING_GROUPS_DIR, "working-group")
    artifacts = _load_records(ARTIFACTS_DIR, "artifact")
    exclusions = _load_records(EXCLUSIONS_DIR, "exclusion")
    threat_mappings = _load_records(THREAT_MAPPINGS_DIR, "threat-mapping")
    all_records = (
        projects + working_groups + artifacts + exclusions + threat_mappings
    )

    if args.list_needs_review:
        any_found = False
        for path, pointer, note in _iter_needs_review(all_records):
            any_found = True
            rel = path.relative_to(REPO_ROOT)
            print(f"{rel}{pointer}\t{note}")
        if not any_found:
            print("(no needs-review classifications across the corpus)")
        return 0

    errors: list[str] = []
    warnings: list[str] = []
    errors += _check_id_uniqueness_across_types(all_records)
    errors += _check_stewarded_by_referential_integrity(projects, working_groups)
    errors += _check_threat_mapping_invariants(threat_mappings, projects, working_groups)
    errors += _check_cell_synopses_invariants(
        projects + working_groups + artifacts
    )
    errors += _check_artifact_placement_consistency(artifacts)
    # Relationships live on projects, WGs, and artifacts (feature 005).
    rel_errors, rel_warnings = _check_relationship_invariants(
        projects + working_groups + artifacts
    )
    errors += rel_errors
    warnings += rel_warnings

    actual_coverage = len(projects) + len(exclusions)
    if actual_coverage < SOURCE_DOC_ENUM_COUNT:
        errors.append(
            f"SC-001 coverage: {len(projects)} project(s) + "
            f"{len(exclusions)} exclusion(s) = {actual_coverage}, "
            f"below the {SOURCE_DOC_ENUM_COUNT}-record floor pinned to "
            f"the source-doc snapshot (records went missing?)"
        )

    if SLSA_V1_2_THREAT_COUNT is not None and \
            len(threat_mappings) != SLSA_V1_2_THREAT_COUNT:
        errors.append(
            f"SC-007 coverage: {len(threat_mappings)} threat-mapping(s), "
            f"expected {SLSA_V1_2_THREAT_COUNT} per the pinned SLSA v1.2 taxonomy"
        )

    if errors:
        for err in errors:
            print(f"[lint] {err}", file=sys.stderr)
        print(
            f"[lint] FAIL ({len(errors)} issue(s) across "
            f"{len(all_records)} record(s))",
            file=sys.stderr,
        )
        return 1

    # Counts (cell-synopses now also drawn from artifacts).
    synopsis_count = sum(
        len(r.data.get("cell_synopses") or [])
        for r in projects + working_groups + artifacts
    )
    relationship_count = sum(
        len(r.data.get("relationships") or [])
        for r in projects + working_groups + artifacts
    )
    category_assignment_count = sum(
        len(r.data.get("categories") or [])
        for r in projects + working_groups + artifacts
    )

    # Non-blocking warnings (FR-009 extends-cycle).
    for w in warnings:
        print(f"[lint] WARN: {w}", file=sys.stderr)

    print(
        f"[lint] OK ({len(projects)} project(s), "
        f"{len(working_groups)} working-group(s), "
        f"{len(artifacts)} artifact(s), "
        f"{len(exclusions)} exclusion(s), "
        f"{len(threat_mappings)} threat-mapping(s), "
        f"{synopsis_count} cell-synopsis(es), "
        f"{relationship_count} relationship(s), "
        f"{category_assignment_count} category-assignment(s))"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
