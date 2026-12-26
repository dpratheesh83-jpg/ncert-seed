import os
from pathlib import Path

DATA_PATH = Path(os.getenv("VINAVAL_DATA_PATH", Path(__file__).resolve().parents[1] / "data" / "chunks.jsonl"))
MIN_RELEVANCE = float(os.getenv("VINAVAL_MIN_RELEVANCE", "0.15"))
