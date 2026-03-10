from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import json

CONSTITUTION_PATH = Path(__file__).parent / "prompts" / "constitution.json"

@dataclass(frozen=True)
class Constitution:
    version: int
    version_hash: str
    checksum: str

def load_constitution(path: Path = CONSTITUTION_PATH) -> Constitution:
    data = json.loads(path.read_text())
    return Constitution(
        version=data.get("version", 0),
        version_hash=data.get("version_hash", ""),
        checksum=data.get("checksum", ""),
    )
