.PHONY: validate lint help

help:
	@echo "Targets:"
	@echo "  validate   Run schema validation + corpus lint (the CI gate)"
	@echo "  lint       Run corpus lint only (cross-record invariants)"
	@echo ""
	@echo "Common ad-hoc invocations:"
	@echo "  python scripts/lint_corpus.py --list-needs-review"
	@echo "  python scripts/fetch_source_doc.py"

validate:
	@./scripts/validate.sh

lint:
	@python scripts/lint_corpus.py
