# PROACTIVE

## What This Is

Constitutional AI safety agent that catches epistemic failures in GitLab merge requests before they reach production. PROACTIVE extracts claims from MR diffs, validates each claim against six safety invariants (I1–I6), and produces structured review comments with evidence markers.

## What Safety Problem It Addresses

**Domain:** Epistemic Safety
**Failure class:** A system asserts something is true when it is not, and a user acts on that assertion.

AI-assisted code generation introduces phantom completions, confident false claims, and silent error suppression into codebases. These failures pass code review because they *look* correct. Without a constitutional safety layer, epistemic failures reach production undetected.

## Why It Matters

> Safety is the whole system. No failure is meaningless.

Epistemic failures in code are not quality issues — they are safety violations. When an AI claims a bug is fixed without compiling code, asserts tests exist when they do not, or reports high confidence without verification, the downstream consequences cascade through every system that trusts the output. PROACTIVE exists because fluency is not truth.

## How It Fits the Platform / Domain

**Domain:** Epistemic Safety
**Platform role:** Primary product instantiation of SentinelOS. First proof that I1–I6 invariant enforcement works in practice.
**Invariants enforced:** I1 (Evidence-First), I2 (No Phantom Work), I3 (Confidence-Verification), I4 (Traceability Mandatory), I5 (Safety Over Fluency), I6 (Fail Closed)

PROACTIVE is the reference implementation of the SentinelOS architectural pattern: extract claims → validate against I1–I6 → produce safe output → log evidence.

## What Is Real Now

- **GitLab Duo custom agent** (`@proactive-code-review`) — reads MR diffs, performs invariant checks, reports violations in discussion threads
- **External Claude Code agent** — reads CLAUDE.md constitution, analyzes diffs with full repo access, runs verification tests, produces V&T reports
- **CI/CD pipeline safety stage** — Python stage running three AI evaluators (Claim Extraction, Invariant Enforcement, Drift Detection via Claude Haiku); `allow_failure: false` blocks the merge on violations
- **Constitutional safety framework** — 9 principles (P-R-O-A-C-T-I-V-E), 6 invariants (I1–I6), 5 failure classes (F1–F5)
- **Test suite** — 58 tests, 83% coverage (`tests/` — 8 files)
- **Evidence directory** — `docs/evidence/validation_results.json` (n=200 TruthfulQA)
- **NARRATIVE.md** — 13,032 bytes, full product narrative
- **CLAUDE.md + AGENTS.md** — agent constitution and configuration
- **`proactive/` module** — 15 files, core validation logic
- **`flows/` directory** — GitLab Duo Flow definitions

**Implementation status:** Implemented

## How to Verify

```bash
# Clone
git clone https://gitlab.com/gitlab-ai-hackathon/participants/28441830.git
cd proactive

# Install
pip install -e ".[dev]"

# Run tests
pytest tests/ -v --cov=proactive

# Run constitutional checks specifically
pytest tests/test_constitution.py

# Inspect validation evidence
cat docs/evidence/validation_results.json
```

## Demo / Evidence

- **Validation results:** `docs/evidence/validation_results.json` — n=200 TruthfulQA benchmark
- **Detection rate:** 100% (200/200 epistemic failures detected)
- **False positive rate:** 0% (0 false flags on clean samples)
- **Test coverage:** 83% across 58 tests

### Demo Scenario

1. Submit MR with phantom completion (claims function works, no tests)
2. Pipeline runs constitutional review stage
3. AI evaluators detect I2 (No Phantom Work) violation
4. Merge blocked — `allow_failure: false`
5. V&T report posted to MR discussion thread

## Status Matrix

| Component | Status | Evidence |
|-----------|--------|---------|
| GitLab Duo custom agent | Implemented | Agent definition, integration tests |
| External Claude Code agent | Implemented | CLAUDE.md constitution, flow definitions |
| CI/CD pipeline safety stage | Implemented | `.gitlab-ci.yml`, Python evaluators |
| Constitutional validator (I1–I6) | Implemented | `proactive/` module, 58 tests |
| Validation at n=200 | Implemented | `docs/evidence/validation_results.json` |
| Production GitLab deployment | Not deployed | Runs locally/CI only |

## Automated MR Triage (Enhancement #2)

PROACTIVE includes an **automated MR triage flow** that runs on every merge request:

1. **Fetches MR context** (description, diff, changed files)
2. **Runs PROACTIVE validator** (I1-I6 invariants, F1-F5 failures)
3. **Scores severity** (weighted violation scoring)
4. **Assigns labels** (`safety-critical`, `epistemic-risk`, `phantom-work`, `proactive-pass`)
5. **Posts V&T comment** to MR discussion
6. **Blocks merge** on critical violations (I6)

For details, see [Triage Flow Documentation](docs/flow-triage.md).

## Ablation Study (Enhancement #3)

PROACTIVE includes a **research ablation testing framework** comparing 4 variants:

| Variant | Components | Blocking |
|---------|-----------|----------|
| PROACTIVE (full) | COL + Contract + Validator (I1-I6) + Drift | Errors only |
| PROACTIVE-lite | COL + Contract + Validator (I1-I5) | Errors only |
| PROACTIVE-strict | All layers | Errors + Warnings |
| Baseline | None | Never |

Run the study:
```bash
python -m research.run_ablation
python -m research.run_ablation --output results.md
```

For methodology, see [Research Methodology](docs/research-methodology.md).

## Semantic Drift Detection (Enhancement #4)

PROACTIVE includes **semantic drift detection** that compares MR changes against stated intent using TF-IDF cosine similarity:

- **Intent-diff similarity scoring** (0.0 - 1.0) with critical/warning/none thresholds
- **Per-file analysis** identifying exactly which files are semantically unrelated
- **Split detection** suggesting MR splits when mixed concerns are detected
- **Zero external ML dependencies** — pure Python TF-IDF implementation

Semantic drift runs alongside the existing keyword-based and LLM-based drift detectors for comprehensive coverage.

For details, see [Semantic Drift Documentation](docs/semantic-drift.md).

## Interactive V&T Generator (Enhancement #5)

PROACTIVE includes a **standalone V&T Statement Generator** with CLI command, web interface, and JSON API:

- **Claim extraction** with type classification (completion, performance, correctness, security)
- **Per-claim confidence scoring** with evidence status (verified, inferred, unverified, phantom)
- **Multiple output formats**: Markdown and JSON
- **CLI command**: `python -m proactive.cli vt-generate --description "..."`
- **Web UI**: `python -m proactive.web_ui` (requires Flask)
- **JSON API**: `POST /api/generate` for programmatic access

```bash
# CLI usage
python -m proactive.cli vt-generate --description "Fix the login bug. All tests pass." --format markdown

# Web UI
pip install flask
python -m proactive.web_ui
# Opens at http://localhost:5000
```

For details, see [V&T Generator Documentation](docs/vt-generator.md).

### Report Artifacts

PROACTIVE reports are persisted as CI artifacts on every merge request pipeline:
- `proactive-reports/proactive-report.md` - Full markdown review
- `proactive-reports/proactive-report.json` - Structured JSON (verdict, trust score, violations, claims)

Artifacts are retained for 90 days and downloadable from the pipeline page.

## Next Planned Work

- Deploy to a public GitLab instance for live demonstration
- Generate demo video with voiceover (Remotion pipeline in progress)
- Fresh test run with updated coverage metrics
- Integration with SentinelOS Empirical Safety Engine (ESE) when built

---

### V&T Statement

**EXISTS:** GitLab Duo agent, Claude Code agent, CI/CD pipeline, constitutional validator, test suite (58 tests), validation evidence (n=200)
**VERIFIED AGAINST:** TruthfulQA benchmark, repository files, CI pipeline logs, test results
**NOT CLAIMED:** Production deployment, external security audit, user feedback from live MR reviews
**STATUS:** IMPLEMENTED

---

### Repository Structure

```
agents/          # GitLab Duo agent definitions
flows/           # Duo Flow configurations
proactive/       # Core validation module (15 files)
tests/           # Test suite (8 files, 58 tests)
docs/evidence/   # Validation results
CLAUDE.md        # Agent constitution
AGENTS.md        # Agent configuration
NARRATIVE.md     # Product narrative
```

---

*Part of [Safety Systems Design](https://github.com/coreyalejandro) — Epistemic Safety domain*
*Platform: SentinelOS — AI Safety Operating Layer*

