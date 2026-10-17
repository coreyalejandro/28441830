# PROACTIVE — one-command reproduction.
#   make reproduce   -> fresh venv, pinned deps, tests, ablation, MR !9 demo, provenance
PY ?= python3
VENV := .venv
BIN := $(VENV)/bin

.PHONY: reproduce install test ablation demo provenance clean

reproduce: install test ablation demo provenance
	@echo "Done. See results/ and demo/mr9/. Provenance: results/PROVENANCE.json"

install:
	$(PY) -m venv $(VENV)
	$(BIN)/pip install -q -r requirements-lock.txt
	$(BIN)/pip install -q --no-deps -e .

test:
	mkdir -p results
	$(BIN)/pytest -q -p no:cacheprovider -o addopts="" --cov=proactive --cov-report=term \
	  --cov-report=xml:results/coverage.xml --junitxml=results/junit.xml

ablation:
	$(BIN)/python -m research.run_ablation --json > results/ablation_results.json
	$(BIN)/python -m research.run_ablation --output results/ablation_report.md > /dev/null
	$(BIN)/python -m research.per_case_report > results/ablation_per_case.json

demo:
	@# Exit code 1 = BLOCKED, the expected verdict for MR !9; recorded, not treated as a failure.
	@$(BIN)/python -m proactive.cli review --mr-data demo/mr9/mr9.json --format text > demo/mr9/verdict.txt 2>/dev/null; echo "exit=$$?" > demo/mr9/exit_code.txt; cat demo/mr9/exit_code.txt
	@$(BIN)/python -m proactive.cli review --mr-data demo/mr9/mr9.json --format json > demo/mr9/verdict.json 2>/dev/null || true
	@grep -q "exit=1" demo/mr9/exit_code.txt && echo "MR !9 verdict: BLOCKED (expected)" 

provenance:
	$(BIN)/python scripts/provenance.py > results/PROVENANCE.json

clean:
	rm -rf $(VENV) results/*.xml
