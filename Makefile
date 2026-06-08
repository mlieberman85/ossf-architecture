.PHONY: validate lint generate verify-generated help

help:
	@echo "Targets:"
	@echo "  validate           Run schema validation + corpus lint (the CI gate)"
	@echo "  lint               Run corpus lint only (cross-record invariants)"
	@echo "  generate           Regenerate every output under docs/generated/"
	@echo "  verify-generated   Regenerate, then assert docs/generated/ has no uncommitted diff"
	@echo ""
	@echo "Common ad-hoc invocations:"
	@echo "  python scripts/lint_corpus.py --list-needs-review"
	@echo "  python scripts/fetch_source_doc.py"
	@echo "  python scripts/generate.py --target overview"

validate:
	@./scripts/validate.sh

lint:
	@python scripts/lint_corpus.py

generate:
	@python scripts/generate.py --target all

verify-generated: generate
	@drift=$$(git status --porcelain -- docs/generated/); \
	if [ -n "$$drift" ]; then \
		echo "[verify-generated] FAIL: docs/generated/ has uncommitted regeneration drift:" >&2; \
		echo "$$drift" >&2; \
		exit 1; \
	fi
	@echo "[verify-generated] OK (committed outputs match a fresh regen)"
