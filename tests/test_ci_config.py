"""CI config must parse: a YAML error makes GitHub skip every job silently."""
from pathlib import Path
import yaml

def test_ci_files_are_valid_yaml():
    for p in [Path(".github/workflows/ci.yml"), Path(".gitlab-ci.yml")]:
        data = yaml.safe_load(p.read_text())
        assert isinstance(data, dict) and data, p
