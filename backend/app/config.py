"""Configuration for ForwardGraph backend."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    embedding_model_name: str = os.getenv(
        "FORWARDGRAPH_EMBEDDING_MODEL",
        "l3cube-pune/indic-sentence-similarity-sbert",
    )
    similarity_threshold: float = float(
        os.getenv("FORWARDGRAPH_SIMILARITY_THRESHOLD", "0.42")
    )
    db_path: Path = Path(
        os.getenv("FORWARDGRAPH_DB_PATH", str(BASE_DIR / "forwardgraph.db"))
    )
    gemini_api_key: str | None = os.getenv("GEMINI_API_KEY") or None
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    cors_origins: tuple[str, ...] = (
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    )


settings = Settings()
