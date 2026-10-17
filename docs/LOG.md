# Project log

Newest first. Every run, decision and correction is recorded here.

| Date | Type | Entry |
|---|---|---|
| 2026-10-17 | Fix | v4.1.1: GitHub Actions never ran on v4.1.0. A test-summary line in the workflow file was invalid YAML (`: ` inside an unquoted value), so GitHub rejected the file and ran no jobs. Moved the summary to `scripts/test_summary.py` and added `tests/test_ci_config.py` so a YAML error fails the test suite. Tests: 732. |
| 2026-10-17 | Infra | Added `make reproduce`, pinned `requirements-lock.txt`, `scripts/provenance.py`, GitHub Actions + GitLab CI reproduce jobs with a drift check, `CITATION.cff`. Version 4.1.0. |
| 2026-10-17 | Correction | Measured 731 tests (was stated as 58+) and 72% coverage (was stated as 83%). Flask added to dev deps so web UI tests run instead of skipping. |
| 2026-10-17 | Result | First committed ablation run: full F1 0.879, FPR 3.2%; F1–F4 42/42; F5 0/10. |
| 2026-10-17 | Finding | Hackathon pipelines (Mar 25) ran only the hackathon group's catalog jobs (`placeholder-test`, `validate-items`); the project's own `unit-tests` job never ran there. |
| 2026-10-17 | Demo | MR !9 reviewed offline: BLOCKED, exit 1. Output committed in `demo/mr9/`. |
| 2026-03-25 | Release | GitLab AI Hackathon submission (v4.0.0). |
| 2026-01-24 | Validation | VR-V-15C6: 19 regex violations across 8 hand-built cases, 0 false positives. |
