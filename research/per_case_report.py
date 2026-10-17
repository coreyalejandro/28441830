"""Per-case and per-failure-class breakdown of the ablation study.

Run: python -m research.per_case_report > results/ablation_per_case.json
Deterministic: regex-only validator, no LLM calls, no randomness.
"""
import json
from collections import defaultdict

from research.ablation_config import VARIANTS
from research.ablation_runner import run_variant
from research.test_data import ALL_CASES


def is_positive(case):
    return case.expected_verdict != "APPROVED"


def main():
    out = {"n_cases": len(ALL_CASES), "variants": {}}
    for name, cfg in VARIANTS.items():
        rows, by_group = [], defaultdict(lambda: {"n": 0, "correct": 0})
        for case in ALL_CASES:
            r = run_variant(cfg, case)
            pred_pos = r.verdict != "APPROVED"
            correct = pred_pos == is_positive(case)
            group = case.failure_class or case.category
            by_group[group]["n"] += 1
            by_group[group]["correct"] += int(correct)
            rows.append({"id": case.id, "group": group, "expected": case.expected_verdict,
                         "verdict": r.verdict, "violations": r.violations_found,
                         "correct": correct, "error": r.error})
        out["variants"][str(getattr(name, "value", name))] = {
            "by_group": {g: {**v, "rate": round(v["correct"] / v["n"], 4)} for g, v in sorted(by_group.items())},
            "misses": [x for x in rows if not x["correct"]],
            "cases": rows,
        }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
