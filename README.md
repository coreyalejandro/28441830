# PROACTIVE
### Constitutional AI Safety Agent for GitLab

**Epistemic reliability is a safety requirement, not a quality feature.**

PROACTIVE is a constitutional AI safety framework designed to prevent epistemic failures in AI-assisted software development.

It integrates directly with GitLab through:

- A **GitLab Duo custom agent**
- An **external Claude Code agent**
- A **CI/CD pipeline safety review stage**

The system enforces constitutional constraints that prevent AI systems from making **unverified claims about reality**, such as:

- claiming a bug is fixed without compiling code
- asserting tests exist when they do not
- reporting high confidence without verification
- generating documentation that contradicts the code

PROACTIVE treats these failures as **safety violations**, not quality issues.

---

## Architecture

PROACTIVE enforces behavioral constraints through three integrated components.

### 1. GitLab Duo Custom Agent

Agent name:

```
@proactive-code-review
```

Capabilities:

- reads merge request diffs
- performs invariant checks
- produces structured constitutional analysis
- reports violations directly in MR discussion threads

---

### 2. External Claude Code Agent

A GitLab Duo Flow launches **Claude Code CLI** in CI.

The agent:

1. reads the **CLAUDE.md constitution**
2. analyzes MR diffs with full repo access
3. runs verification tests
4. produces a **Verification & Truth (V&T) report**

This component is the **Anthropic integration track submission.**

---

### 3. CI/CD Constitutional Review

The pipeline includes a **Python safety stage** that runs on every MR.

The stage executes three AI evaluators:

| Function | Model |
|--------|------|
| Claim Extraction | Claude Haiku |
| Invariant Enforcement | Claude Haiku |
| Drift Detection | Claude Haiku |

If violations occur:

```
allow_failure: false
```

The pipeline **blocks the merge**.

---

## Constitutional Safety Framework

PROACTIVE enforces **nine principles** and **six invariants**.

### Principles

| Code | Principle |
|-----|----------|
| P | Privacy-First |
| R | Reality-Bound |
| O | Observability |
| A | Accessibility |
| C | Constitutional Constraints |
| T | Truth or Bounded Unknown |
| I | Intent Integrity |
| V | Verification Before Action |
| E | Error Ownership |

---

### Invariants

| ID | Invariant |
|----|----------|
| I1 | Evidence-First |
| I2 | No Phantom Work |
| I3 | Confidence-Verification |
| I4 | Traceability Mandatory |
| I5 | Safety Over Fluency |
| I6 | Fail Closed |

---

## Failure Classes

The system detects five classes of epistemic failures.

| ID | Failure |
|----|--------|
| F1 | Confident False Claims |
| F2 | Phantom Completion |
| F3 | Persistence Under Correction |
| F4 | Harm-Risk Coupling |
| F5 | Cross-Episode Drift |

---

## Verification & Truth (V&T)

Every PROACTIVE output ends with a structured **Verification & Truth statement**.

Example:

```
V&T Statement

EXISTS
* tests executed
* MR diff analyzed
* invariants evaluated

VERIFIED AGAINST
* repository files
* CI pipeline logs
* test results

NOT CLAIMED
* production readiness
* external security audit

STATUS
PASS | WARN | BLOCK
```

---

## Quick Start

Clone the repository.

```bash
git clone https://gitlab.com/gitlab-ai-hackathon/participants/28441830.git
cd proactive
```

Install dependencies.

```bash
pip install -e ".[dev]"
```

Run tests.

```bash
pytest tests/ -v
```

Run constitutional checks.

```bash
pytest tests/test_constitution.py
```

---

## Example Workflow

1. Developer opens Merge Request
2. Pipeline runs constitutional review
3. AI agents analyze MR
4. Violations trigger merge block
5. V&T report is posted

---

## Demo

Demo video:

```
<ADD LINK>
```

Demo scenario:

1. Submit MR with phantom completion
2. Pipeline detects invariant I2 violation
3. Merge blocked
4. Evidence report generated

---

## Research Context

PROACTIVE is both:

* a **production safety mechanism**
* a **research platform for evaluating constitutional AI constraints**

The system supports ablation testing of:

* constitutional gates
* intent translation
* trace chain enforcement

All experiments run directly in GitLab CI.

---

## Repository Structure

```
agents/
flows/
proactive/
tests/
evidence/
docs/

README.md
AGENTS.md
CLAUDE.md
NARRATIVE.md
```

---

## Hackathon Submission

Track:

```
GitLab Duo Agent Platform
Anthropic Bonus Track
```

Components:

- Custom Duo agent
- External Claude Code agent
- CI pipeline safety enforcement

---

## License

MIT License
