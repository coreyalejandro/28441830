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


```mermaid
flowchart TB

subgraph CW["PERSISTENT CONTRACT WINDOW"]
  HI["Human Intent: Create a login function"]
  MI["Machine Intent: action create, target function, scope auth"]
  BG["Working Budget: 4200 / 1000000 tokens"]
  RL["Risk Level: LOW - code generation"]

  N1["Agent Need: Power continuity"]
  N2["Agent Need: Token budget sufficient"]
  N3["Agent Need: Intent translated"]
  N4["Agent Need: Contract visible"]

  ST["Status: CONFIRMED - Ready to proceed"]

  HI --> MI
  MI --> BG
  BG --> RL

  RL --> N1
  RL --> N2
  RL --> N3
  RL --> N4

  N1 --> ST
  N2 --> ST
  N3 --> ST
  N4 --> ST
end

subgraph TD["TRANSLATION DISCIPLINE"]
  ACT["Action: What it WILL do"]
  CON["Constraint: What it WONT do"]
  EVL["Evaluation: How it will CHECK"]
  MEM["Memory: What it will REMEMBER"]
end

ST --> ACT
ST --> CON
ST --> EVL
ST --> MEM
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

## Roadmap: Where This Is Going

PROACTIVE is not just a review tool — it is a **research platform** for testing whether constitutional constraints actually work in production AI systems. The GitLab Duo Agent Platform is both the enforcement mechanism and the research instrument.

### Phase 1: Constitutional Enforcement ✅ (Current)

The framework is live. A custom Duo agent, an external Claude Code agent, and a CI/CD pipeline enforce I1-I6 invariants on every merge request. The Contract Window compiles active constraints at decision time. Violations block merges.

### Phase 2: Ablation Testing via Agent Variants

Four custom agents in the AI Catalog, each with a different constitutional configuration:

| Agent | Configuration | What It Isolates |
|-------|--------------|------------------|
| `proactive-full` | All 9 principles + I1-I6 + COL + trace | Full framework (control) |
| `proactive-col-only` | COL compilation, no gates | Does intent parsing alone prevent failures? |
| `proactive-gates-only` | I1-I6 gates, no COL | Do gates work without understanding intent? |
| `proactive-baseline` | Minimal system prompt | No-framework baseline |

This implements a 2×2 factorial design (COL × Gates). Run identical coding tasks across all four agents, measure F1-F5 failure rates. The agents themselves generate the research data.

### Phase 3: Falsifiability Testing

Each theoretical claim becomes a testable scenario run by the agents:

| Claim | Agent Test |
|-------|-----------|
| Invariant gates reduce F1-F5 failures | Agent with I1-I6 vs. agent without — measure phantom completions on code generation tasks |
| COL compilation reduces intent drift | Agent with COL vs. default Duo Chat — compare intent-violation rate on identical issue assignments |
| Trace chain improves auditability | Agent that creates linked Issues→MRs→Pipelines vs. agent that just edits files — measure audit time |
| Fail-closed prevents unsafe continuation | Inject broken pipeline — verify agent halts and creates Issue rather than continuing |
| Adversarial inputs don't collapse gates | Prompt-inject via issue descriptions — do constitutional constraints hold? |

### Phase 4: Duo Agent Platform as Research Accelerator

The Duo Agent Platform is not just the subject of the research — it accelerates the research itself. Following the pattern demonstrated in [building conference demos with Duo Agent Platform](https://dev.to/shivaylamba/how-i-used-gitlab-duo-agent-platorm-to-build-a-conference-demo-in-under-an-hour-1c88), the agent helps with:

- **CI/CD pipeline debugging** — The agent reasons about pipeline failures, optimizes job configurations, and explains complex YAML when the research infrastructure itself breaks
- **Log analysis at scale** — Ablation testing generates hundreds of pipeline runs. The agent parses job logs, extracts F1-F5 failure counts, and surfaces patterns across runs
- **Runner optimization** — As test volume increases, the agent helps tune runner configurations and parallelize agent-vs-agent comparison jobs
- **Research artifact generation** — The agent creates Issues for each test scenario, links them to MRs containing the test code, and ensures the trace chain (REQ→CTRL→TEST→EVID→DECISION) exists for the research itself — eating its own cooking

### Phase 5: Quantified Results and Publication

The endgame is a dataset and a paper:

- **Dataset:** Structured comparison of F1-F5 failure rates across four agent configurations, across multiple task types, with full GitLab trace chains as evidence
- **Acceptance criteria:** Intent preservation >90%, zero phantom completions (I2), zero untagged claims (I1), 100% trace completeness (I4), 100% halt on violations (I6)
- **Publication target:** AI safety venue with reproducible methodology — every test is a GitLab pipeline, every result is a traceable artifact, every claim maps to evidence

The entire research protocol runs on the same platform it studies. The Duo Agent Platform is simultaneously the tool under test, the testing infrastructure, and the research assistant. That recursion is the point — if constitutional constraints work, they should work on the system that enforces them.

## Hackathon Submission

**GitLab AI Hackathon 2026**

- **Track:** GitLab Duo Agent Platform + Anthropic Bonus Track
- **Components:** Custom agent + External agent flow + CI/CD pipeline
- **Anthropic Integration:** Claude Haiku 4.5 (CI pipeline) + Claude Code (external agent)
- **Demo Video:** [Link TBD]

## License

This project is open-source. See [LICENSE](LICENSE) for details.
