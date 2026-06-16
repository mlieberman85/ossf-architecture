#!/usr/bin/env bash
# scripts/validate.sh
# Single entry-point for the corpus validation gate (Constitution Principle V).
# Runs JSON Schema validation across data/ and then the cross-record linter.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

_validate_dir() {
    local data_dir="$1"
    local schema_file="$2"
    local label="$3"

    shopt -s nullglob
    local files=("$data_dir"/*.yml "$data_dir"/*.yaml)
    shopt -u nullglob

    if [ ${#files[@]} -eq 0 ]; then
        echo "[validate] $label: no records yet (skipping schema check)"
        return 0
    fi

    echo "[validate] $label: ${#files[@]} record(s)"
    check-jsonschema --schemafile "$schema_file" "${files[@]}"
}

if ! command -v check-jsonschema >/dev/null 2>&1; then
    echo "[validate] ERROR: check-jsonschema not installed. Run: pip install -r requirements-dev.txt" >&2
    exit 2
fi

if ! command -v python3 >/dev/null 2>&1; then
    echo "[validate] ERROR: python3 not on PATH" >&2
    exit 2
fi

_validate_dir "data/projects" "schemas/project.schema.json" "projects"
_validate_dir "data/working-groups" "schemas/working-group.schema.json" "working-groups"
_validate_dir "data/artifacts" "schemas/artifact.schema.json" "artifacts"
_validate_dir "data/exclusions" "schemas/exclusion.schema.json" "exclusions"
_validate_dir "data/threat-mappings" "schemas/threat-mapping.schema.json" "threat-mappings"

echo "[validate] schema checks passed; running corpus lint..."
python3 scripts/lint_corpus.py

echo "[validate] OK"
