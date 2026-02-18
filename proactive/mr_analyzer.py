"""
PROACTIVE MR Analyzer

Full pipeline orchestrator: COL → Contract Window → Validator → Drift.

Extracts claims and intent from merge request context, renders a
persistent Contract Window, validates against constitutional invariants,
and detects scope drift from the contract.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional

from proactive.col import IntentReceipt, compile_intent
from proactive.contract_window import (
    ContractWindowState,
    create_contract_state,
)
from proactive.drift_detector import DriftResult, detect_drift
from proactive.llm_client import LLMClient
from proactive.validator import Violation, check_invariants


__all__ = [
    "Claim",
    "MRContext",
    "MRAnalysisResult",
    "extract_claims",
    "analyze_mr",
]


@dataclass(frozen=True)
class Claim:
    """A verifiable claim extracted from MR text."""

    text: str
    claim_type: str  # "completion", "performance", "correctness", "existence"
    source: str  # "description", "comment", "diff_comment"
    line_number: Optional[int] = None


@dataclass(frozen=True)
class MRContext:
    """Context for a merge request under review."""

    title: str
    description: str
    diff: str
    test_artifacts_exist: bool
    comments: List[str] = field(default_factory=list)
    linked_issues: List[str] = field(default_factory=list)


@dataclass
class MRAnalysisResult:
    """Result of analyzing a merge request.

    Contains the full pipeline output: intent receipt, contract state,
    violations, drift analysis, and claims.
    """

    violations: List[Violation] = field(default_factory=list)
    claims_found: List[Claim] = field(default_factory=list)
    trust_score: float = 1.0
    receipt: Optional[IntentReceipt] = None
    contract: Optional[ContractWindowState] = None
    drift: Optional[DriftResult] = None
    clarification_questions: List[str] = field(default_factory=list)

    @property
    def should_block(self) -> bool:
        return any(v.severity == "ERROR" for v in self.violations)

    @property
    def verdict(self) -> str:
        if self.should_block:
            return "BLOCKED"
        if self.drift and self.drift.has_drift:
            return "DRIFT_DETECTED"
        if self.contract and self.contract.status == "pending":
            return "PENDING_CLARIFICATION"
        if self.violations:
            return "FLAGGED"
        return "APPROVED"


# ---------------------------------------------------------------------------
# Claim extraction patterns
# ---------------------------------------------------------------------------

COMPLETION_PATTERNS = [
    (r"\b(?:all\s+)?tests?\s+pass(?:ing|ed|es)?\b", "completion"),
    (r"\b(?:implementation|feature)\s+(?:is\s+)?complete[d]?\b", "completion"),
    (r"\bfully\s+implemented\b", "completion"),
    (r"\bfinished\s+(?:all|the|this)\b", "completion"),
    (r"\bdone\s+(?:with|implementing)\b", "completion"),
]

PERFORMANCE_PATTERNS = [
    (r"\bO\([^)]+\)", "performance"),
    (r"\b\d+x\s+(?:faster|slower|improvement)\b", "performance"),
    (r"\breduced\s+(?:latency|time|memory)\b", "performance"),
]

CORRECTNESS_PATTERNS = [
    (r"\bfixes?\s+(?:the\s+)?bug\b", "correctness"),
    (r"\bresolves?\s+(?:the\s+)?issue\b", "correctness"),
    (r"\bno\s+(?:more\s+)?(?:errors?|bugs?|issues?)\b", "correctness"),
]


def extract_claims(text: str, source: str = "description") -> List[Claim]:
    """Extract verifiable claims from MR text.

    Args:
        text: Raw text from MR description, comment, or diff.
        source: Origin label for the claim.

    Returns:
        List of extracted claims.
    """
    claims: List[Claim] = []
    all_patterns = COMPLETION_PATTERNS + PERFORMANCE_PATTERNS + CORRECTNESS_PATTERNS

    for pattern, claim_type in all_patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            start = text.rfind(".", 0, match.start())
            end = text.find(".", match.end())
            sentence = text[start + 1 : end + 1 if end != -1 else len(text)].strip()

            claims.append(
                Claim(
                    text=sentence if sentence else match.group(),
                    claim_type=claim_type,
                    source=source,
                )
            )

    return claims


def _update_contract_status(
    contract: ContractWindowState,
    new_status: str,
) -> ContractWindowState:
    """Create a new ContractWindowState with an updated status."""
    return ContractWindowState(
        user_intent_human=contract.user_intent_human,
        user_intent_machine=contract.user_intent_machine,
        working_budget=contract.working_budget,
        agent_needs=contract.agent_needs,
        risk_assessment=contract.risk_assessment,
        constraints=contract.constraints,
        status=new_status,
    )


def _merge_llm_claims(
    regex_claims: List[Claim],
    llm_claims: Optional[list],
    source: str = "description",
) -> List[Claim]:
    """Merge LLM-detected claims with regex claims, deduplicating by text."""
    if not llm_claims:
        return regex_claims
    existing_texts = {c.text.lower().strip() for c in regex_claims}
    merged = list(regex_claims)
    for item in llm_claims:
        text = item.get("text", "")
        if text.lower().strip() not in existing_texts:
            merged.append(Claim(
                text=text,
                claim_type=item.get("claim_type", "unknown"),
                source=f"{source}_llm",
            ))
            existing_texts.add(text.lower().strip())
    return merged


def _merge_llm_violations(
    regex_violations: List[Violation],
    llm_violations: Optional[list],
) -> List[Violation]:
    """Merge LLM-detected violations with regex violations."""
    if not llm_violations:
        return regex_violations
    merged = list(regex_violations)
    for item in llm_violations:
        merged.append(Violation(
            violation_id=f"V-LLM-{hash(item.get('message', '')) % 10000:04X}",
            invariant=item.get("invariant", "I1"),
            severity=item.get("severity", "WARNING"),
            location=item.get("location", {"file": "unknown", "line": 1}),
            message=f"[LLM] {item.get('message', '')}",
            rule_id=f"{item.get('invariant', 'I1')}_llm_semantic",
        ))
    return merged


def analyze_mr(
    context: MRContext,
    llm_client: Optional[LLMClient] = None,
) -> MRAnalysisResult:
    """Analyze a merge request through the full PROACTIVE pipeline.

    Pipeline: COL (intent) → Contract Window → Validator (I1-I6) → Drift.

    When an LLM client is provided and enabled, semantic analysis augments
    each pipeline stage. When unavailable, falls back to regex-only.

    Args:
        context: The MR context to analyze.
        llm_client: Optional LLM client for semantic augmentation.

    Returns:
        Analysis result with contract, violations, drift, and trust score.
    """
    if llm_client is None:
        llm_client = LLMClient.from_env()

    all_violations: List[Violation] = []
    all_claims: List[Claim] = []

    # --- Layer 1: COL — Capture Intent ---
    intent_text = f"{context.title}. {context.description}"
    receipt = compile_intent(intent_text)

    # --- Layer 2: Contract Window — Render Contract ---
    contract = create_contract_state(receipt)

    # Collect clarification questions for ambiguous intent
    questions: List[str] = []
    if contract.status == "pending":
        questions = [
            f"Ambiguity: {a}" for a in receipt.parsed_intent.ambiguities
        ]

    # --- Extract claims (regex + LLM augmentation) ---
    regex_claims = extract_claims(context.description, "description")
    llm_claims = llm_client.extract_claims_semantic(context.description)
    all_claims = _merge_llm_claims(regex_claims, llm_claims, "description")

    for comment in context.comments:
        comment_regex = extract_claims(comment, "comment")
        comment_llm = llm_client.extract_claims_semantic(comment)
        all_claims = _merge_llm_claims(
            all_claims, [c for c in (comment_llm or [])
                         if c.get("text", "").lower().strip()
                         not in {cl.text.lower().strip() for cl in all_claims}],
            "comment",
        )
        # Also add regex comment claims not already present
        existing = {c.text.lower().strip() for c in all_claims}
        for c in comment_regex:
            if c.text.lower().strip() not in existing:
                all_claims.append(c)
                existing.add(c.text.lower().strip())

    # --- Layer 3: Validator — Check against constitution ---
    regex_violations = check_invariants(context.description, "MR_DESCRIPTION")
    llm_violations = llm_client.check_invariants_semantic(
        context.description, "MR_DESCRIPTION", intent_text,
    )
    all_violations = _merge_llm_violations(regex_violations, llm_violations)

    # Check for phantom completion (I2): completion claims without test artifacts
    completion_claims = [c for c in all_claims if c.claim_type == "completion"]
    if completion_claims and not context.test_artifacts_exist:
        for claim in completion_claims:
            all_violations.append(
                Violation(
                    violation_id=f"V-MR-I2-{hash(claim.text) % 10000:04X}",
                    invariant="I2",
                    severity="ERROR",
                    location={
                        "file": "MR_DESCRIPTION",
                        "line": 1,
                        "context": claim.text[:200],
                    },
                    message=(
                        f"I2 VIOLATION: Phantom completion detected. "
                        f"MR claims '{claim.text[:80]}' but no test execution "
                        f"artifacts found. Merge blocked."
                    ),
                    suggested_fix=(
                        "Run tests and ensure artifacts are committed, "
                        "or remove the completion claim."
                    ),
                    evidence={
                        "claim_text": claim.text,
                        "claim_type": claim.claim_type,
                        "test_artifacts_exist": False,
                    },
                    rule_id="I2_phantom_completion_mr",
                )
            )

    # --- Layer 4: Drift Detection — Check diff against contract ---
    drift = detect_drift(
        receipt.parsed_intent, context.diff, raw_context=intent_text,
    )

    # LLM drift augmentation: prefer LLM result when available
    llm_drift = llm_client.assess_drift_semantic(intent_text, context.diff)
    if llm_drift is not None and llm_drift.get("has_drift") and not drift.has_drift:
        drift = DriftResult(
            has_drift=True,
            unrelated_additions=tuple(llm_drift.get("unrelated", [])),
            suggestion=llm_drift.get("reason", ""),
            drift_severity="minor",
        )

    # --- Update contract status based on findings ---
    if any(v.severity == "ERROR" for v in all_violations):
        contract = _update_contract_status(contract, "violations_found")
    elif drift.has_drift:
        contract = _update_contract_status(contract, "drift_detected")

    # --- Calculate trust score ---
    if not all_claims:
        trust_score = 1.0
    else:
        violation_count = len(all_violations)
        trust_score = max(0.0, 1.0 - (violation_count / max(len(all_claims), 1)))

    return MRAnalysisResult(
        violations=all_violations,
        claims_found=all_claims,
        trust_score=trust_score,
        receipt=receipt,
        contract=contract,
        drift=drift,
        clarification_questions=questions,
    )
