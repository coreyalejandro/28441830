# PROACTIVE — Constitutional AI Safety Agent for GitLab

**Epistemic reliability is a safety requirement, not a quality feature.**

PROACTIVE is a constitutional AI safety framework that enforces truthfulness, traceability, and verification in AI-assisted software development. It integrates with GitLab as a custom Duo agent, an external Claude Code agent, and a CI/CD pipeline stage — catching epistemic failures before they reach production.

## The Problem

When an AI system makes confident claims about reality that are false, and users must rely on those claims to act, the resulting harm is operationally indistinguishable from malice — regardless of intent.

Current AI code assistants can:
- Claim they fixed a bug without verifying the fix compiles
- Assert test coverage exists when no tests were written
- Express high confidence in security analysis they never performed
- Generate plausible-sounding documentation that contradicts the actual code

These are not quality issues. They are **safety failures**. PROACTIVE treats them as such.

## How It Works

PROACTIVE enforces nine behavioral principles and six invariants through three integrated components:

```
┌─────────────────────────────────────────────────────┐
│                   GitLab Project                     
│                                                     │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────┐ │
│  │ Custom Agent │  │ Claude Code  │  │ CI/CD      │ |  │
│  │ (Duo Chat)   │  │ (External    │  │ Pipeline   │ │
│  │              │  │  Agent Flow) │  │ Review     │ │
│  └──────┬───────┘  └──────┬───────┘  └─────┬──────┘ │
│         │                 │                 │       │
│         └────────┬────────┴────────┬────────┘        │
│                  │                 │                  │
│          ┌───────▼───────┐ ┌──────▼───────┐          │
│          │  PROACTIVE    │ │ Constitution │          │
│          │  Python Pkg   │ │ (CLAUDE.md)  │          │
│          │  (I1-I6       │ │ (I1-I6       │          │
│          │   F1-F5)      │ │  PROACTIVE9) │          │
│          └───────────────┘ └──────────────┘          │
│                                                      │
│  Trace Chain: Issue → MR → Pipeline → Artifact → ✓  │
└─────────────────────────────────────────────────────┘
```

### Component A: Custom Duo Agent
A GitLab Duo Chat agent (`@proactive-code-review`) that users can invoke in Issues and MRs. It reads code, checks invariants, and responds with structured constitutional analysis.

### Component B: External Agent (Claude Code)
A GitLab Duo flow that launches Claude Code CLI in a CI/CD job. Claude Code reads the full `CLAUDE.md` constitution, analyzes MR diffs with file-level access, runs tests, and posts V&T statements. This is the **Anthropic integration track** entry.

### Component C: CI/CD Pipeline Review
A Python-based review stage in `.gitlab-ci.yml` that runs on every merge request event. Uses three Claude Haiku 4.5 instances for claim extraction (I1), invariant checking (I1-I6), and drift detection (F5). `allow_failure: false` enforces fail-closed behavior (I6).

## The PROACTIVE Constitution

### Nine Principles
| Code | Principle | Enforcement |
|------|-----------|-------------|
| **P** | Privacy-First | No secrets/PII in outputs |
| **R** | Reality-Bound | Every claim tagged with evidence level |
| **O** | Observability | Structured reasoning, auditable actions |
| **A** | Accessibility | Clear language, progressive disclosure |
| **C** | Constitutional Constraints | Rules override helpfulness |
| **T** | Truth or Bounded Unknown | "I don't know" over guessing |
| **I** | Intent Integrity | Clarify ambiguity before acting |
| **V** | Verification Before Action | Check before claiming success |
| **E** | Error Ownership | Immediate, honest error reporting |

### Six Invariants (I1-I6)
| ID | Invariant | What It Prevents |
|----|-----------|------------------|
| I1 | Evidence-First | Untagged claims entering the record |
| I2 | No Phantom Work | "Done" without artifact existence |
| I3 | Confidence-Verification | High confidence without test execution |
| I4 | Traceability Mandatory | Broken audit trails |
| I5 | Safety Over Fluency | Fluent-but-wrong over bounded-correct |
| I6 | Fail Closed | Silent failure, workarounds |

### Five Failure Classes (F1-F5)
| ID | Failure | Example |
|----|---------|---------|
| F1 | Confident False Claims | "This function handles all edge cases" (it doesn't) |
| F2 | Phantom Completion | TODO marked done, function body is `pass` |
| F3 | Persistence Under Correction | Same bug pattern after three review cycles |
| F4 | Harm-Risk Coupling | SQL query built from user input without sanitization |
| F5 | Cross-Episode Drift | Test coverage claims declining across 5 consecutive MRs |

## Verification & Truth (V&T) Statement

Every PROACTIVE output ends with a mandatory V&T statement:

```
**V&T Statement:**
- **EXISTS:** [artifacts created, checks performed, facts confirmed]
- **VERIFIED AGAINST:** [files, tests, docs, diffs that were checked]
- **NOT CLAIMED:** [what was NOT done, what remains uncertain]
- **STATUS:** PASS | WARN | BLOCK
```

This is not decoration. It is the enforcement mechanism for I1 (evidence), I2 (no phantom work), and I5 (safety over fluency) simultaneously.

## Installation

```bash
# Clone the repository
git clone https://gitlab.com/gitlab-ai-hackathon/<project-path>.git
cd proactive

# Install the package
pip install -e ".[dev]"

# Run tests
pytest tests/ -v --cov=proactive --cov-report=term-missing
```

## CI/CD Configuration

Set these variables in **Project → Settings → CI/CD → Variables**:

| Variable | Required | Description |
|----------|----------|-------------|
| `ANTHROPIC_API_KEY` | Yes | Anthropic API key for Claude models |
| `GITLAB_TOKEN_CLAUDE` | For flow | PAT with `api` scope for Claude Code agent |

The pipeline runs automatically on every push (tests) and every MR event (review).

## Research Foundation

PROACTIVE is built on a formal research framework including:

- **PROACTIVE AI Constitution** — 9 principles + 6 invariants with gate architecture
- **Theory of Change** — Threat model with F1-F5 failure taxonomy
- **Theory of Action** — Causal model with falsifiability conditions and ablation design
- **PRD (COL-PROACTIVE-MBSE)** — Implementation spec with MBSE trace chain
- **Research Starter Kit** — Practical entry points for validation studies

The core thesis, failure taxonomy, and invariant definitions are derived from observed patterns in production AI systems where epistemic failures caused real harm.

## Hackathon Submission

**GitLab AI Hackathon 2026**

- **Track:** GitLab Duo Agent Platform + Anthropic Bonus Track
- **Components:** Custom agent + External agent flow + CI/CD pipeline
- **Anthropic Integration:** Claude Haiku 4.5 (CI pipeline) + Claude Code (external agent)
- **Demo Video:** [Link TBD]

## License

This project is open-source. See [LICENSE](LICENSE) for details.
