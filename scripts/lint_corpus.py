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
EXCLUSIONS_DIR = DATA_DIR / "exclusions"
THREAT_MAPPINGS_DIR = DATA_DIR / "threat-mappings"

# SC-001 coverage: project count + exclusion count MUST equal the source-doc
# enumeration. The count below is pinned to the 2026-06-03 snapshot recorded
# in specs/001-initial-data-corpus/curation-plan.md (23 listed + 2 in LF
# formation per the source doc). Bump when the snapshot is refreshed.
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
    exclusions = _load_records(EXCLUSIONS_DIR, "exclusion")
    threat_mappings = _load_records(THREAT_MAPPINGS_DIR, "threat-mapping")
    all_records = projects + working_groups + exclusions + threat_mappings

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
    errors += _check_id_uniqueness_across_types(all_records)
    errors += _check_stewarded_by_referential_integrity(projects, working_groups)
    errors += _check_threat_mapping_invariants(threat_mappings, projects, working_groups)

    actual_coverage = len(projects) + len(exclusions)
    if actual_coverage != SOURCE_DOC_ENUM_COUNT:
        errors.append(
            f"SC-001 coverage: {len(projects)} project(s) + "
            f"{len(exclusions)} exclusion(s) = {actual_coverage}, "
            f"expected {SOURCE_DOC_ENUM_COUNT} per the source-doc snapshot"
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

    print(
        f"[lint] OK ({len(projects)} project(s), "
        f"{len(working_groups)} working-group(s), "
        f"{len(exclusions)} exclusion(s), "
        f"{len(threat_mappings)} threat-mapping(s))"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
