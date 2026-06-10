"""scripts/generators/site.py

Interactive architecture explorer (feature 003). Static-file output at
docs/generated/site/.

Audiences: end-user, community, tac, governing-board (the persona
switcher IS the audience-routing mechanism per the plan's Principle IV
note — one site serves all four audiences without duplicate pages).

Emits five files:
  index.html   — main interactive entry (templated)
  no-js.html   — minimal-stub fallback (templated)
  style.css    — static; copied verbatim
  script.js    — static; copied verbatim
  data.json    — record payload (Python-emitted, sort_keys=True)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from . import GENERATED_DIR, Output, TEMPLATES_DIR

# GitHub repo URL used to link out to the constitution and other
# repo-level artefacts that live outside docs/generated/ and so are not
# reachable from the deployed Pages site via a relative path. Edit if
# you fork the repo to another org.
CONSTITUTION_URL = "https://github.com/mlieberman85/ossf-architecture/blob/main/.specify/memory/constitution.md"

# The persona display labels are hardcoded HERE (not in data/), per the
# plan's data-model.md. Renaming a label means editing this list.
PERSONA_DISPLAY = [
    {"value": "software-producer", "display": "Producer"},
    {"value": "software-distributor", "display": "Distributor"},
    {"value": "software-consumer", "display": "Consumer"},
    {"value": "other", "display": "Other"},
]

# Canonical SDLC stage order from the constitution (Principle II, v1.1.0).
SDLC_STAGES = [
    "producer", "source", "build", "distribution", "consumer", "dependencies",
]

# The four-pillar mapping (used by no-js.html for the static fallback).
# Mirrors scripts/generators/pillars.PILLARS so the no-JS stub links to
# the right SVG per persona.
PILLAR_LINKS = [
    {"pillar_id": "secure-production", "display": "Secure Production",
     "persona_value": "software-producer"},
    {"pillar_id": "secure-distribution", "display": "Secure Distribution",
     "persona_value": "software-distributor"},
    {"pillar_id": "secure-consumption", "display": "Secure Consumption",
     "persona_value": "software-consumer"},
    {"pillar_id": "stewardship", "display": "Stewardship",
     "persona_value": "other"},
]

SITE_DIR = GENERATED_DIR / "site"


def _record_to_runtime(record: dict[str, Any], kind: str) -> dict[str, Any]:
    """Project a record into its data.json-shaped runtime dict.

    Drops keys that don't apply to the kind (e.g., `upstream_status` on a WG,
    `type` on a project) so the emitted JSON is tight.
    """
    out: dict[str, Any] = {
        "id": record["id"],
        "name": record.get("name", record["id"]),
        "kind": kind,
        "summary": record.get("summary", ""),
        "sdlc_stages": record.get("sdlc_stages", []),
        "personas": record.get("personas", []),
        "sources": record.get("sources", []),
    }
    if record.get("aliases"):
        out["aliases"] = list(record["aliases"])
    if kind == "project":
        out["upstream_status"] = record.get("upstream_status", "unknown")
        out["stewarded_by"] = record.get("stewarded_by", "unknown")
        out["stewarded_by_status"] = record.get("stewarded_by_status", "needs-review")
        if record.get("stewarded_by_note"):
            out["stewarded_by_note"] = record["stewarded_by_note"]
    if kind == "working-group":
        out["type"] = record.get("type", "other")
    if record.get("cell_synopses"):
        out["cell_synopses"] = list(record["cell_synopses"])
    return out


def _build_payload(records: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    """Build the runtime payload that lands in data.json.

    Records are sorted by id; persona/SDLC enumerations come from this
    module's constants (not data/). The JSON is later serialised with
    sort_keys=True for byte determinism.
    """
    runtime_records = []
    for r in records["projects"]:
        runtime_records.append(_record_to_runtime(r, "project"))
    for r in records["working_groups"]:
        runtime_records.append(_record_to_runtime(r, "working-group"))
    runtime_records.sort(key=lambda x: x["id"])

    return {
        "manifest": {
            "generated_by": "scripts/generators/site.py",
            "audiences": ["end-user", "community", "tac", "governing-board"],
            "schema_set": "v1.1",
        },
        "personas": PERSONA_DISPLAY,
        "sdlc_stages": SDLC_STAGES,
        "records": runtime_records,
    }


def _copy_static(filename: str) -> str:
    """Read a static asset from scripts/templates/site/ and return its bytes as str.

    No interpolation; preserved byte-for-byte.
    """
    path = TEMPLATES_DIR / "site" / filename
    return path.read_text(encoding="utf-8")


def render(records: dict[str, list[dict[str, Any]]], env) -> list[Output]:
    payload = _build_payload(records)

    # data.json — sorted keys at every depth + 2-space indent for diffability.
    data_json = json.dumps(
        payload, sort_keys=True, indent=2, ensure_ascii=False
    ) + "\n"

    # index.html — the interactive entry.
    index_template = env.get_template("site/index.html.j2")
    index_html = index_template.render(
        personas=PERSONA_DISPLAY,
        sdlc_stages=SDLC_STAGES,
        constitution_url=CONSTITUTION_URL,
    )

    # no-js.html — minimal-stub fallback per FR-016.
    no_js_template = env.get_template("site/no-js.html.j2")
    no_js_html = no_js_template.render(
        pillars=PILLAR_LINKS,
        constitution_url=CONSTITUTION_URL,
    )

    # style.css and script.js — copied verbatim.
    style_css = _copy_static("style.css")
    script_js = _copy_static("script.js")

    common_audiences = ("end-user", "community", "tac", "governing-board")
    return [
        Output(
            path=SITE_DIR / "index.html",
            body=index_html,
            audiences=common_audiences,
            generated_by="scripts/generators/site.py",
        ),
        Output(
            path=SITE_DIR / "no-js.html",
            body=no_js_html,
            audiences=common_audiences,
            generated_by="scripts/generators/site.py",
        ),
        Output(
            path=SITE_DIR / "style.css",
            body=style_css,
            audiences=common_audiences,
            generated_by="scripts/generators/site.py",
        ),
        Output(
            path=SITE_DIR / "script.js",
            body=script_js,
            audiences=common_audiences,
            generated_by="scripts/generators/site.py",
        ),
        Output(
            path=SITE_DIR / "data.json",
            body=data_json,
            audiences=common_audiences,
            generated_by="scripts/generators/site.py",
        ),
    ]
