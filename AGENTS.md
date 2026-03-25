# AGENTS.md — Project Context for GitLab Duo Agents

## Project Overview

This is the **PROACTIVE** framework — a constitutional AI safety system that enforces
epistemic reliability as a safety requirement in software development workflows.

The project implements the PROACTIVE AI Constitution as a GitLab-native review pipeline.
It catches five classes of epistemic failure (F1-F5) in merge requests, issues, and code.

## Repository Structure

```
proactive/                    # Python package — core analysis engine
├── prompts/                  # LLM prompts for claim extraction, invariants, drift
├── cli.py                    # CLI entry point
├── col.py                    # Cognitive Operating Layer — intent compilation
├── contract_window.py        # Constitutional constraint window manager
├── drift_detector.py         # F5 cross-episode recurrence detector
├── gitlab_client.py          # GitLab API integration
├── llm_client.py             # Anthropic API client
├── mr_analyzer.py            # MR analysis pipeline orchestrator
├── report_formatter.py       # V&T statement output formatting
├── severity_scorer.py        # Severity scoring for MR triage (NEW)
├── label_assigner.py         # GitLab label management for triage (NEW)
└── validator.py              # Constitutional validator (I1-I6)

.gitlab/duo/agents/
└── proactive-agent.yml       # Agent registration for AI Catalog

.gitlab/duo/flows/
├── claude.yaml               # External agent flow (Claude Code)
└── proactive-triage.yml      # Automated MR triage flow (NEW)

research/                     # Ablation testing framework (NEW)
├── ablation_config.py        # 4 variant configurations
├── ablation_runner.py        # Variant execution engine
├── ablation_evaluator.py     # Metrics calculation
├── ablation_report.py        # Markdown report generation
├── run_ablation.py           # CLI entry point
└── test_data.py              # 120 synthetic test cases

tests/                        # Test suite (110+ tests, 12 files)
docs/                         # Documentation (agent, flow, research)
```

## Key Concepts

**Six Invariants (I1-I6):** Hard behavioral rules that must never be violated.

**Failure Classes (F1-F5):** Categories of epistemic failure the system detects.

**V&T Statement:** Verification & Truth — mandatory output on every agent response.

**Severity Scoring:** Weighted scoring of violations for automated triage:
- I6 violations → safety-critical (score 10, BLOCK)
- I2 violations → phantom-work (score 7, BLOCK)
- I1/I3/I4/I5 → epistemic-risk (score 5-8, WARN)
- No violations → proactive-pass (score 0, ALLOW)

## Agents and Flows

### PROACTIVE Code Review Agent
- **Location:** `.gitlab/duo/agents/proactive-agent.yml`
- **Invocation:** `@proactive review this MR for epistemic safety`
- **Capabilities:** I1-I6 checking, F1-F5 detection, V&T statements

### PROACTIVE MR Triage Flow
- **Location:** `.gitlab/duo/flows/proactive-triage.yml`
- **Trigger:** Automatic on MR events
- **Capabilities:** Severity scoring, label assignment, comment posting, merge blocking

### Claude Code External Agent
- **Location:** `.gitlab/duo/flows/claude.yaml`
- **Trigger:** Mention, assign, assign_reviewer

## Research: Ablation Study

4 variants compared: full, lite, strict, baseline.
Run: `python -m research.run_ablation`
See `docs/research-methodology.md` for methodology.

## Testing

```bash
pip install -e ".[dev]"
pytest tests/ -v --cov=proactive --cov-report=term-missing
```

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `ANTHROPIC_API_KEY` | API key for Claude models |
| `GITLAB_TOKEN` | GitLab API token for label assignment |
| `CI_PROJECT_ID` | Project ID (auto-set in CI) |
| `CI_MERGE_REQUEST_IID` | MR IID (auto-set in CI) |
