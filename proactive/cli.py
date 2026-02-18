"""
PROACTIVE CLI
Entry point for running constitutional reviews on merge request data.

Exit codes (deterministic per I6 Fail-Closed):
    0 - APPROVED: No violations detected
    1 - BLOCKED: Violations detected, merge should be blocked
    2 - CONFIG_ERROR: Missing required configuration
    3 - API_FAILURE: GitLab API call failed
    4 - UNEXPECTED_ERROR: Unhandled exception (should not occur)
"""

from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path

from proactive.mr_analyzer import MRContext, analyze_mr
from proactive.report_formatter import format_review_comment

# Configure structured logging for observability
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


__all__ = ["run_review", "run_review_api", "main"]


def run_review(mr_data_path: str) -> int:
    """Run a PROACTIVE review on MR data from a JSON file.

    Args:
        mr_data_path: Path to a JSON file containing MR context.

    Returns:
        0 if the MR is approved, 1 if blocked.
    """
    path = Path(mr_data_path)
    data = json.loads(path.read_text(encoding="utf-8"))

    context = MRContext(
        title=data.get("title", ""),
        description=data.get("description", ""),
        diff=data.get("diff", ""),
        test_artifacts_exist=data.get("test_artifacts_exist", False),
        comments=data.get("comments", []),
        linked_issues=data.get("linked_issues", []),
    )

    result = analyze_mr(context)
    review = format_review_comment(result)

    print(review)

    report = {
        "verdict": result.verdict,
        "trust_score": result.trust_score,
        "violations_count": len(result.violations),
        "claims_count": len(result.claims_found),
        "violations": [
            {
                "invariant": v.invariant,
                "severity": v.severity,
                "message": v.message,
            }
            for v in result.violations
        ],
    }
    print(json.dumps(report, indent=2))

    return 0 if result.verdict != "BLOCKED" else 1


def run_review_api() -> int:
    """Run a PROACTIVE review using the GitLab API.

    Fetches MR context from GitLab, runs analysis, and posts
    the review as a comment on the merge request.

    Environment variables required:
        GITLAB_TOKEN or CI_JOB_TOKEN
        CI_PROJECT_ID
        CI_MERGE_REQUEST_IID

    Returns:
        0 if approved, 1 if blocked, 2 if configuration error,
        3 if API failure (deterministic halt per I6).
    """
    from proactive.gitlab_client import GitLabClient, GitLabConfig
    from proactive.llm_client import LLMClient

    config = GitLabConfig.from_env()
    if config is None:
        logger.error("CONFIG_ERROR: Missing required environment variables")
        print(
            "[PROACTIVE HALT] CONFIG_ERROR\n"
            "Reason: Missing required environment variables.\n"
            "Required: GITLAB_TOKEN (or CI_JOB_TOKEN), CI_PROJECT_ID, CI_MERGE_REQUEST_IID\n"
            "Set these variables and retry.",
            file=sys.stderr,
        )
        return 2

    llm_client = LLMClient.from_env()
    
    # Circuit breaker: LLM required for constitutional enforcement
    strict_mode = os.environ.get("PROACTIVE_STRICT_MODE", "true").lower() == "true"
    if strict_mode and not llm_client.enabled:
        logger.error("STRICT_MODE: LLM required but unavailable (no ANTHROPIC_API_KEY)")
        print(
            "[PROACTIVE HALT] CONFIG_ERROR\n"
            "Reason: LLM client required but not configured.\n"
            "Set ANTHROPIC_API_KEY or disable STRICT_MODE.",
            file=sys.stderr,
        )
        return 2
    
    logger.info("Starting PROACTIVE review for MR in project %s", config.project_id)

    try:
        with GitLabClient(config) as gl:
            # Fetch MR context with deterministic error handling
            try:
                context = gl.fetch_mr_context()
                logger.info("Successfully fetched MR context")
            except Exception as exc:
                logger.error("API_FAILURE: Failed to fetch MR context: %s", exc)
                print(
                    f"[PROACTIVE HALT] API_FAILURE\n"
                    f"Reason: Failed to fetch MR context from GitLab API\n"
                    f"Details: {exc}\n"
                    f"This may be due to network issues, invalid credentials, or GitLab downtime.",
                    file=sys.stderr,
                )
                return 3

            result = analyze_mr(context, llm_client=llm_client)
            review = format_review_comment(result)

            print(review)
            logger.info("Analysis complete: verdict=%s, violations=%d", 
                       result.verdict, len(result.violations))

            # Post review comment with deterministic error handling
            try:
                gl.post_review_comment(review)
                logger.info("Review posted to MR !%s", config.mr_iid)
                print(f"Review posted to MR !{config.mr_iid}")
            except Exception as exc:
                logger.error("API_FAILURE: Failed to post comment: %s", exc)
                print(
                    f"[PROACTIVE HALT] API_FAILURE\n"
                    f"Reason: Failed to post review comment to GitLab API\n"
                    f"Details: {exc}\n"
                    f"The review was generated but could not be posted.",
                    file=sys.stderr,
                )
                return 3

        report = {
            "verdict": result.verdict,
            "trust_score": result.trust_score,
            "violations_count": len(result.violations),
            "claims_count": len(result.claims_found),
        }
        print(json.dumps(report, indent=2))

        exit_code = 0 if result.verdict != "BLOCKED" else 1
        logger.info("Exit code: %d", exit_code)
        return exit_code

    except Exception as exc:
        # Catch-all for truly unexpected errors (should not reach here)
        logger.critical("UNEXPECTED_ERROR: %s", exc, exc_info=True)
        print(
            f"[PROACTIVE HALT] UNEXPECTED_ERROR\n"
            f"Reason: An unexpected error occurred\n"
            f"Details: {exc}\n"
            f"Please report this as a bug.",
            file=sys.stderr,
        )
        return 4


def main() -> None:
    """CLI entry point with argparse."""
    import argparse

    parser = argparse.ArgumentParser(description="PROACTIVE CLI")
    subparsers = parser.add_subparsers(dest="command")

    review_parser = subparsers.add_parser("review", help="Review an MR from JSON file")
    review_parser.add_argument("--mr-data", required=True, help="Path to MR data JSON")
    review_parser.add_argument(
        "--format", default="text", choices=["text", "json", "gitlab"]
    )
    review_parser.add_argument("--strict", default="true")

    subparsers.add_parser(
        "review-api",
        help="Review an MR via GitLab API (requires env vars)",
    )

    args = parser.parse_args()

    if args.command == "review":
        exit_code = run_review(args.mr_data)
        sys.exit(exit_code)
    elif args.command == "review-api":
        exit_code = run_review_api()
        sys.exit(exit_code)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
