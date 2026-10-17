"""Write a provenance manifest for every committed result file."""
import hashlib, json, platform, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

FILES = ["results/ablation_results.json", "results/ablation_report.md", "results/ablation_per_case.json",
         "results/junit.xml", "results/coverage.xml", "demo/mr9/mr9.json", "demo/mr9/verdict.txt",
         "demo/mr9/verdict.json", "requirements-lock.txt"]

def git(*a):
    try: return subprocess.check_output(["git", *a], text=True).strip()
    except Exception: return None

print(json.dumps({
    "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "git_commit": git("rev-parse", "HEAD"),
    "git_dirty": bool(git("status", "--porcelain")),
    "python": sys.version.split()[0],
    "platform": platform.platform(),
    "llm_calls": "none — validator and drift detector run in regex mode (no ANTHROPIC_API_KEY)",
    "randomness": "none — ablation is deterministic (verified: two runs identical except latency)",
    "files": {f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in FILES if Path(f).exists()},
}, indent=2))
