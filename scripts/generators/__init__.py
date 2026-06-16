"""Shared loader + Jinja2 environment for the audience-driven generators.

This module is the common surface every generator imports. It encapsulates:
- Deterministic record loading (sorted by id, UTF-8, no clocks, no env)
- The Jinja2 environment factory (file-system loader rooted at
  scripts/templates/, autoescape disabled, keep_trailing_newline=True)

All loaders return lists sorted by record `id`. Determinism is preserved
across runs because YAML parsing is order-insensitive and we sort
explicitly.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = REPO_ROOT / "data"
TEMPLATES_DIR = REPO_ROOT / "scripts" / "templates"
GENERATED_DIR = REPO_ROOT / "docs" / "generated"


@dataclass(frozen=True)
class Output:
    """A single generated artefact about to be written under docs/generated/."""

    path: Path                # absolute path under docs/generated/
    body: str                 # fully-rendered file contents
    audiences: tuple[str, ...]
    generated_by: str         # e.g. "scripts/generators/overview.py"


def _load_dir(directory: Path) -> list[dict[str, Any]]:
    """Load every *.yml file in `directory` as a YAML mapping, sorted by id."""
    if not directory.is_dir():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(directory.glob("*.yml")) + sorted(directory.glob("*.yaml")):
        if path.name == ".gitkeep":
            continue
        with path.open("r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        if not isinstance(data, dict):
            raise ValueError(f"{path}: not a YAML mapping")
        records.append(data)
    return sorted(records, key=lambda r: r.get("id", ""))


def load_projects() -> list[dict[str, Any]]:
    return _load_dir(DATA_DIR / "projects")


def load_working_groups() -> list[dict[str, Any]]:
    return _load_dir(DATA_DIR / "working-groups")


def load_artifacts() -> list[dict[str, Any]]:
    return _load_dir(DATA_DIR / "artifacts")


def load_threat_mappings() -> list[dict[str, Any]]:
    return _load_dir(DATA_DIR / "threat-mappings")


def load_exclusions() -> list[dict[str, Any]]:
    return _load_dir(DATA_DIR / "exclusions")


def load_all() -> dict[str, list[dict[str, Any]]]:
    """Bulk loader used by the CLI; returns every record set keyed by directory name."""
    return {
        "projects": load_projects(),
        "working_groups": load_working_groups(),
        "artifacts": load_artifacts(),
        "threat_mappings": load_threat_mappings(),
        "exclusions": load_exclusions(),
    }


def jinja_environment() -> Environment:
    """Build the shared Jinja2 environment.

    autoescape is intentionally OFF because we render Markdown and raw SVG
    XML, both of which need literal `<`, `>`, `&` characters. Templates
    must be authored knowing this — never interpolate untrusted strings.
    All input comes from curator-reviewed data files, so this is safe by
    construction. StrictUndefined turns "missing variable" into a hard
    error so template typos fail loudly instead of rendering empty.
    """
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=False,
        keep_trailing_newline=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )

    def _sort_by(items: list[dict[str, Any]], attr: str) -> list[dict[str, Any]]:
        return sorted(items, key=lambda x: x.get(attr, ""))

    env.filters["sort_by"] = _sort_by
    return env


def write_outputs(outputs: list[Output]) -> None:
    """Write outputs to disk, creating parent directories as needed.

    Always writes with UTF-8, LF line endings, no BOM. Refuses to write
    outside docs/generated/ (FR-007).
    """
    for out in outputs:
        resolved = out.path.resolve()
        if not str(resolved).startswith(str(GENERATED_DIR.resolve()) + "/") \
                and resolved != GENERATED_DIR.resolve():
            raise RuntimeError(
                f"refusing to write outside docs/generated/: {resolved}"
            )
        resolved.parent.mkdir(parents=True, exist_ok=True)
        with resolved.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(out.body)
        print(f"[generate] wrote {resolved.relative_to(REPO_ROOT)} "
              f"(audiences: {','.join(out.audiences)})")
