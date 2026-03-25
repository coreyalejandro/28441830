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

- **PROACTIVE Code Review agent** — constitutional AI safety agent invoked via Duo Chat on any MR. Performs claim extraction, invariant enforcement (I1-I6), scope drift detection, per-claim confidence scoring, severity triage, and V&T (Verification & Truth) statement generation
- **External Claude Code agent** — reads CLAUDE.md constitution, analyzes diffs with full repo access, runs verification tests, produces V&T reports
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

### How to Invoke PROACTIVE

1. Open any merge request in GitLab
2. Open **Duo Chat** and select the **PROACTIVE Code Review** agent
3. Ask it to review the MR
4. PROACTIVE runs the full constitutional safety pipeline:
   - **Claim extraction** with type classification (completion, performance, correctness, security, metric, absolute)
   - **Invariant enforcement** (I1-I6) against the constitutional safety framework
   - **Scope drift detection** comparing code changes against stated intent
   - **Per-claim confidence scoring** (verified, inferred, unverified, phantom)
   - **Severity triage** with weighted violation scoring
   - **V&T statement generation** with EXISTS, VERIFIED AGAINST, NOT CLAIMED, STATUS
5. Findings posted with actionable fix suggestions for each violation

### Demo Scenario

1. Submit MR with phantom completion (claims function works, no tests)
2. Invoke PROACTIVE via Duo Chat on the MR
3. Agent detects I2 (No Phantom Work) violation
4. V&T report posted with per-claim confidence breakdown
5. Suggestions provided for fixing each violation

## Status Matrix

| Component | Status | Evidence |
|-----------|--------|---------|
| PROACTIVE Code Review agent | Implemented | Duo Chat agent, integration tests |
| External Claude Code agent | Implemented | CLAUDE.md constitution, flow definitions |
| PROACTIVE via Duo Chat | Implemented | Invoke on any MR via Duo Chat |
| Constitutional validator (I1–I6) | Implemented | `proactive/` module, 58 tests |
| Validation at n=200 | Implemented | `docs/evidence/validation_results.json` |
| Production GitLab deployment | Not deployed | Runs locally/CI only |

## Architecture

### Repository Structure

```
proactive/                 # Core Python package (15 files)
  prompts/                 # LLM prompts (intent extraction, claim extraction)
  cli.py                   # CLI entry point (review-api, vt-generate)
  col.py                   # Cognitive Operating Layer (COL)
  contract_window.py       # Constitutional constraint window
  drift_detector.py        # F5 cross-episode drift detection
  gitlab_client.py         # GitLab API integration
  llm_client.py            # Anthropic Claude API client
  mr_analyzer.py           # MR analysis pipeline orchestrator
  report_formatter.py      # V&T statement output formatting
  validator.py             # Constitutional validator (I1-I6)
  vt_generator.py          # Standalone V&T generator
  web_ui.py                # Flask web interface
tests/                     # 58+ tests, ~83% coverage
.gitlab/duo/agents/        # Agent registration for AI Catalog
.gitlab/duo/flows/         # Duo Flow definitions (Claude, triage)
docs/evidence/             # n=200 TruthfulQA benchmark results
research/                  # Ablation study framework
```

### Core Analysis Pipeline

```mermaid
flowchart TD
    A["MR Event"] --> B["cli.py\nCLI Entry Point"]
    B --> C["Build MRContext\ntitle, description, diff,\nlinked_issues, labels"]
    C --> D["mr_analyzer.py\nanalyze_mr(context)"]

    D --> E["Step 1: COL\ncol.py"]
    D --> F["Step 2: Contract Window\ncontract_window.py"]
    D --> G["Step 3: Validator\nvalidator.py (I1-I6)"]
    D --> H["Step 4: Drift Detector\ndrift_detector.py"]

    E --> I["IntentReceipt"]
    F --> J["ContractWindowState"]
    G --> K["Violations"]
    H --> L["DriftResult"]

    I --> M["MRAnalysisResult"]
    J --> M
    K --> M
    L --> M

    M --> N{"Verdict"}
    N --> O["APPROVED \u2705"]
    N --> P["BLOCKED \ud83d\udeab"]
    N --> Q["FLAGGED \u26a0\ufe0f"]
    N --> R["DRIFT_DETECTED \ud83d\udcd0"]
    N --> S["PENDING_CLARIFY \u2753"]

    M --> T["report_formatter.py\nMarkdown + V&T"]
    T --> U["gitlab_client.py\nPost MR comment + artifacts"]
```

### Constitutional Framework

```mermaid
block-beta
    columns 3
    block:principles:1
        columns 1
        P["9 Principles"]
        PROACTIVE["P-R-O-A-C-T-I-V-E"]
    end
    block:invariants:1
        columns 1
        I["6 Invariants"]
        I1["I1: Evidence-First"]
        I2["I2: No Phantom Work"]
        I3["I3: Confidence = Verified"]
        I4["I4: Traceability"]
        I5["I5: Safety Over Fluency"]
        I6["I6: Fail Closed"]
    end
    block:failures:1
        columns 1
        F["5 Failure Classes"]
        F1["F1: Confident False Claims"]
        F2["F2: Phantom Completion"]
        F3["F3: Persistence Under Correction"]
        F4["F4: Harm-Risk Coupling"]
        F5["F5: Cross-Episode Drift"]
    end
```

### Module Dependencies

```mermaid
flowchart TD
    CLI["cli.py\nEntry Point"] --> MR["mr_analyzer.py\nOrchestrator"]
    CLI --> RF["report_formatter.py"]
    CLI --> GC["gitlab_client.py\nGitLab API"]

    MR --> COL["col.py\nCognitive Operating Layer"]
    MR --> VAL["validator.py\ncheck_invariants"]
    MR --> DD["drift_detector.py\ndetect_drift"]

    COL --> CW["contract_window.py"]
    DD --> CW

    CW --> LLM["llm_client.py\nClaude Haiku + regex fallback"]
```

### Data Model

```mermaid
classDiagram
    class ParsedIntent {
        action
        target
        scope
        goal
        constraints
    }
    class IntentReceipt {
        raw_text
        parsed_intent
        confidence
        ambiguities
    }
    class ContractWindowState {
        status: CONFIRMED | PENDING
        risk_level: LOW | MEDIUM | HIGH
    }
    class Violation {
        invariant: I1..I6
        severity
        message
    }
    class DriftResult {
        has_drift: bool
        severity
        items
    }
    class MRContext {
        title
        description
        diff
        linked_issues
        labels
    }
    class MRAnalysisResult {
        violations
        drift
        contract
        intent
        claims
        trust_score
        verdict()
    }

    ParsedIntent --> IntentReceipt
    IntentReceipt --> MRAnalysisResult
    ContractWindowState --> MRAnalysisResult
    Violation --> MRAnalysisResult
    DriftResult --> MRAnalysisResult
    MRContext --> MRAnalysisResult
```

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

---

*Part of [Safety Systems Design](https://github.com/coreyalejandro) — Epistemic Safety domain*
*Platform: SentinelOS — AI Safety Operating Layer*

