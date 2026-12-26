"""Merge bundled reviewed seed rows into the writable runtime content store."""
import json
import os
import tempfile
from pathlib import Path
from app.config import DATA_PATH, SEED_PATH

def initialize_content() -> None:
    source, target = Path(SEED_PATH), Path(DATA_PATH)
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.resolve() == target.resolve():
        return
    base_rows = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip()] if source.exists() else []
    current_rows = [json.loads(line) for line in target.read_text(encoding="utf-8").splitlines() if line.strip()] if target.exists() else []
    by_id = {row["chunk_id"]: row for row in current_rows}
    for row in base_rows:
        by_id[row["chunk_id"]] = row
    fd, temp_name = tempfile.mkstemp(prefix="chunks-", suffix=".jsonl", dir=target.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            for row in by_id.values():
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, target)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
