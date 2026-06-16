#!/usr/bin/env python3
"""scripts/generate.py

Single CLI entry point for the audience-driven generators.

Usage:
    python scripts/generate.py [--target overview|tac-summary|slsa-threats|pillars|all]

Loads every record set ONCE via scripts/generators/__init__.py, then
dispatches to the selected generator modules. Each generator returns a
list of Output objects; this script writes them under docs/generated/.

By design:
- No network at runtime (FR-015)
- Does not write outside docs/generated/ (FR-007; enforced by write_outputs)
- Deterministic: same input → byte-identical output
"""

from __future__ import annotations

import argparse
import sys

from generators import jinja_environment, load_all, write_outputs

TARGETS = ("overview", "tac-summary", "slsa-threats", "pillars", "site", "gaps", "all")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target",
        choices=TARGETS,
        default="all",
        help="Which generator(s) to run. Default: all.",
    )
    args = parser.parse_args()

    records = load_all()
    env = jinja_environment()

    outputs = []
    selected = set(TARGETS[:-1]) if args.target == "all" else {args.target}

    # Lazy imports so a missing generator (e.g., during incremental
    # implementation) doesn't break unrelated targets.
    if "overview" in selected:
        try:
            from generators import overview
            outputs.extend(overview.render(records, env))
        except ImportError:
            print("[generate] overview generator not yet implemented; skipping",
                  file=sys.stderr)

    if "tac-summary" in selected:
        try:
            from generators import tac_summary
            outputs.extend(tac_summary.render(records, env))
        except ImportError:
            print("[generate] tac-summary generator not yet implemented; skipping",
                  file=sys.stderr)

    if "slsa-threats" in selected:
        try:
            from generators import slsa_threats
            outputs.extend(slsa_threats.render(records, env))
        except ImportError:
            print("[generate] slsa-threats generator not yet implemented; skipping",
                  file=sys.stderr)

    if "pillars" in selected:
        try:
            from generators import pillars
            outputs.extend(pillars.render(records, env))
        except ImportError:
            print("[generate] pillars generator not yet implemented; skipping",
                  file=sys.stderr)

    if "site" in selected:
        try:
            from generators import site
            outputs.extend(site.render(records, env))
        except ImportError:
            print("[generate] site generator not yet implemented; skipping",
                  file=sys.stderr)

    if "gaps" in selected:
        try:
            from generators import gaps
            outputs.extend(gaps.render(records, env))
        except ImportError:
            # Feature 005 US3 will land this generator. Until then, the
            # 'all' target silently skips it so the rest of the pipeline
            # stays green.
            print("[generate] gaps generator not yet implemented; skipping",
                  file=sys.stderr)

    if not outputs:
        print("[generate] no outputs produced (no implemented generators "
              "for the selected target)")
        return 0

    write_outputs(outputs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
