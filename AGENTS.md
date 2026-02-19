# AGENTS.md — Project Context for GitLab Duo Agents

## Project Overview

This is the **PROACTIVE** framework — a constitutional AI safety system that enforces
epistemic reliability as a safety requirement in software development workflows.

The project implements the PROACTIVE AI Constitution as a GitLab-native review pipeline.
It catches five classes of epistemic failure (F1-F5) in merge requests, issues, and code.

## Repository Structure

```
proactive/                    # Python package — core analysis engine
├── prompts/
│   ├── assess_drift.txt      # F5: cross-episode drift detection prompt
│   ├── check_invariants.txt  # I1-I6 invariant gate checking prompt
│   └── extract_claims.txt    # I1: claim extraction and evidence tagging prompt
├── cli.py                    # CLI entry point (python -m proactive.cli review-api)
├── col.py                    # Cognitive Operating Layer — intent compilation
├── contract_window.py        # Constitutional constraint window manager
├── drift_detector.py         # F5 cross-episode recurrence detector
├── gitlab_client.py          # GitLab API integration (MR comments, issues)
├── llm_client.py             # Anthropic API client (Claude Haiku 4.5)
├── mr_analyzer.py            # MR analysis pipeline orchestrator
├── report_formatter.py       # V&T statement output formatting
└── validator.py              # Constitutional validator (I1-I6 gate enforcement)

agents/
└── proactive-agent.yml       # Custom Duo Chat agent definition

.gitlab/duo/flows/
└── claude.yaml               # External agent flow (Claude Code)

CLAUDE.md                     # Constitution for Claude Code agent
AGENTS.md                     # This file — project context for all agents
.gitlab-ci.yml                # CI/CD pipeline (test + review stages)
.ai-catalog-mapping.json      # AI Catalog wiring
```

## Key Concepts

**Six Invariants (I1-I6):** Hard behavioral rules that must never be violated.
See CLAUDE.md for full definitions.

**Failure Classes (F1-F5):** Categories of epistemic failure the system detects:
- F1: Confident false claims
- F2: Phantom completion (claiming work exists when it doesn't)
- F3: Persistence under correction
- F4: Harm-risk coupling (security-sensitive code without guards)
- F5: Cross-episode drift (systemic patterns across MRs)

**V&T Statement:** Verification & Truth — a mandatory output section on every
agent response. Four categories: EXISTS, VERIFIED AGAINST, NOT CLAIMED, STATUS.

**Trace Chain:** Every decision maps to: REQ (Issue) → CTRL (MR) → TEST (Pipeline) → EVID (Artifact) → DECISION (Merge).

## How the Pipeline Works

1. Developer pushes code → CI triggers `unit-tests` stage
2. On MR events → CI triggers `proactive-review` stage
3. Review stage calls three Claude Haiku models:
   - Claims extraction (I1)
   - Invariant checking (I1-I6)
   - Drift detection (F5)
4. Results posted as MR comment with V&T statement
5. `allow_failure: false` means violations block the merge (I6)

## Testing

```bash
pip install -e ".[dev]"
pytest tests/ -v --cov=proactive --cov-report=term-missing
```

## Environment Variables

| Variable | Purpose |
|----------|---------|
| `ANTHROPIC_API_KEY` | API key for Claude models |
| `PROACTIVE_MODEL_CLAIMS` | Model for claim extraction (default: claude-haiku-4-5-20251001) |
| `PROACTIVE_MODEL_INVARIANTS` | Model for invariant checking |
| `PROACTIVE_MODEL_DRIFT` | Model for drift detection |
