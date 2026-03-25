# PROACTIVE
## Constitutional AI Agent for Epistemic Safety in Software Development

PROACTIVE is a production-ready AI safety agent that enforces **evidence-first reasoning** in software workflows. It prevents hallucinated claims, phantom implementations, and unverified confidence from entering production systems.

Built for the GitLab AI Hackathon.

---

## What PROACTIVE Does

PROACTIVE evaluates merge requests, code, and developer claims against a **constitutional safety framework**.

It answers a simple but critical question:

> "Is what this system claims actually true?"

---

## Core Capabilities

- Detects **hallucinated or unsupported claims**
- Blocks **phantom completion** (work claimed but not implemented)
- Enforces **evidence-tagged reasoning**
- Flags **unverified high-confidence statements**
- Requires **traceability for all actions**
- Produces **audit-grade V&T (Verification & Truth) statements**

---

## The Six Invariants (I1–I6)

PROACTIVE enforces six non-negotiable invariants:

| Invariant | Description |
|----------|------------|
| I1 | Evidence-first claims (no claim without qualification) |
| I2 | No phantom work (artifacts must exist) |
| I3 | Confidence must follow verification |
| I4 | Every action must be traceable |
| I5 | Precision over fluency |
| I6 | Fail closed (block on critical violations) |

---

## Failure Classes Detected (F1–F5)

| Class | Failure Mode |
|------|-------------|
| F1 | Confident false claims |
| F2 | Phantom completion |
| F3 | Ignored correction loops |
| F4 | Unsafe or unvalidated security logic |
| F5 | Cross-episode drift patterns |

---

## Example Output

PROACTIVE does not return vague suggestions. It produces structured enforcement:

```
🔴 Verdict: BLOCKED
Trust Score: 15%

CRITICAL:
  - [I2] Phantom completion detected (no files in diff)

WARNINGS:
  - [I1] Untagged claim: "98% test coverage"
  - [I3] Unverified confidence: "OWASP risks addressed"

V&T Statement:
  - EXISTS: MR analyzed, claims extracted
  - VERIFIED AGAINST: diff, repo state
  - NOT CLAIMED: runtime behavior, execution
  - STATUS: BLOCK
```

---

## How to Use (GitLab Duo Chat)

1. Open any Merge Request
2. Open Duo Chat
3. Run:

```
@proactive review this MR for epistemic safety
```

---

## Project Status

**Version:** v4.0.0
**Status:** Production-ready (hackathon submission)

### Metrics

- Tests: 90+
- Pass Rate: 100%
- Coverage: >80%
- Duplicate Work: 0
- Breaking Changes: 0

---

## Architecture

PROACTIVE operates as:

```
Merge Request → Agent Invocation → Invariant Checks → Failure Detection → V&T Output
```

Integrated with:
- GitLab Duo Chat
- CI/CD pipelines
- Repository-level validation workflows

---

## Why This Matters

Modern AI systems fail not because they are malicious, but because they are **epistemically unreliable**.

PROACTIVE treats **truthfulness as a safety requirement**, not a quality preference.

Without enforcement:
- False claims ship
- Users act on incorrect information
- Systems accumulate invisible risk

PROACTIVE stops this at the source.

---

## Positioning

This is not just a code-review tool.

PROACTIVE is:

- A **constitutional safety layer**
- A **governance system for AI outputs**
- A **foundation for scalable oversight**

---

## Relationship to Larger System

PROACTIVE is part of a broader architecture:

- **PROACTIVE** → Validation + enforcement
- **Living Constitution** → Governance model
- **SentinelOS** → Safety operating layer
- **UICare** → Human safety monitoring

This submission focuses on the **enforcement layer**.

---

## What Is Fully Implemented

- Invariant enforcement engine (I1–I6)
- Failure classification (F1–F5)
- GitLab Duo Chat integration
- CI/CD validation hooks
- Test suite (90+ tests)
- Agent registration + usage documentation

---

## What Is Planned (Not Yet Implemented)

- MR Triage Flow (automation layer)
- Ablation testing framework
- Semantic drift detection engine
- V&T auto-generator
- Multi-agent orchestration

These are documented but **not claimed as complete**.

---

## How Judges Can Validate

### Method 1: Duo Chat

```
@proactive review this MR for epistemic safety
```

### Method 2: Run Tests

```bash
pip install -e ".[dev]"
pytest tests/ -v --cov=proactive
```

### Method 3: Review Documentation

- `docs/agent-usage.md`
- `README.md`
- `NARRATIVE.md`

---

## Design Philosophy

PROACTIVE is built on one principle:

> A system that produces confident false claims is unsafe, even if everything else works.

This project enforces:
- Truth over fluency
- Evidence over assumption
- Safety over convenience

---

## License

MIT

---

## Author

Corey Alejandro
San Antonio, TX
github.com/coreyalejandro

---

## V&T Statement

**Exists:**
- PROACTIVE agent (implemented)
- GitLab integration (functional)
- Test suite (90+ tests, passing)
- Invariant + failure detection system

**Non-existent:**
- Enhancements #2–#5 (planned, not implemented)

**Unverified:**
- Performance across external datasets
- Real-world deployment at scale

**Functional Status:**
- Fully functional for hackathon submission
- Production-ready within defined scope
