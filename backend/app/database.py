"""SQLite database schema and CRUD helpers for ForwardGraph."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .config import settings

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS official_notices (
    notice_id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    title TEXT NOT NULL,
    official_text TEXT NOT NULL,
    authority TEXT NOT NULL,
    amount_inr INTEGER NULL,
    deadline_iso TEXT NULL,
    deadline_display TEXT NULL,
    official_domain TEXT NOT NULL,
    official_url TEXT NOT NULL,
    eligibility TEXT NOT NULL,
    embedding_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS submitted_variants (
    variant_id TEXT PRIMARY KEY,
    matched_notice_id TEXT NULL,
    parent_variant_id TEXT NULL,
    language TEXT NOT NULL,
    raw_text TEXT NOT NULL,
    similarity_score REAL NOT NULL,
    overall_verdict TEXT NOT NULL,
    extracted_fields_json TEXT NOT NULL,
    field_audit_json TEXT NOT NULL,
    mutation_tags_json TEXT NOT NULL,
    token_diff_json TEXT NOT NULL,
    embedding_json TEXT NOT NULL,
    submitted_at TEXT NOT NULL,
    FOREIGN KEY (matched_notice_id) REFERENCES official_notices(notice_id)
);
"""


@contextmanager
def get_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    path = db_path or settings.db_path
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)


def clear_db(db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM submitted_variants;")
        conn.execute("DELETE FROM official_notices;")


def count_notices(db_path: Path | None = None) -> int:
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT COUNT(*) AS cnt FROM official_notices;").fetchone()
        return int(row["cnt"]) if row else 0


def insert_notice(notice: dict[str, Any], db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO official_notices (
                notice_id, category, title, official_text, authority,
                amount_inr, deadline_iso, deadline_display,
                official_domain, official_url, eligibility, embedding_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                notice["notice_id"],
                notice["category"],
                notice["title"],
                notice["official_text"],
                notice["authority"],
                notice.get("amount_inr"),
                notice.get("deadline_iso"),
                notice.get("deadline_display"),
                notice["official_domain"],
                notice["official_url"],
                notice["eligibility"],
                json.dumps(notice["embedding"]),
            ),
        )


def _deserialize_notice(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    data["embedding"] = json.loads(data.pop("embedding_json"))
    return data


def list_notices(db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM official_notices ORDER BY notice_id ASC;"
        ).fetchall()
        return [_deserialize_notice(r) for r in rows]


def list_notices_with_counts(db_path: Path | None = None) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT
                n.*,
                COUNT(v.variant_id) AS variant_count,
                SUM(CASE WHEN v.overall_verdict = 'CONTRADICTS SOURCE' THEN 1 ELSE 0 END) AS contradicted_count,
                SUM(CASE WHEN v.overall_verdict = 'MATCHES SOURCE' THEN 1 ELSE 0 END) AS matched_count,
                SUM(CASE WHEN v.overall_verdict = 'UNVERIFIED' THEN 1 ELSE 0 END) AS unverified_count
            FROM official_notices n
            LEFT JOIN submitted_variants v ON v.matched_notice_id = n.notice_id
            GROUP BY n.notice_id
            ORDER BY n.notice_id ASC;
            """
        ).fetchall()
        result: list[dict[str, Any]] = []
        for r in rows:
            item = _deserialize_notice(r)
            item["variant_count"] = int(item.get("variant_count") or 0)
            item["contradicted_count"] = int(item.get("contradicted_count") or 0)
            item["matched_count"] = int(item.get("matched_count") or 0)
            item["unverified_count"] = int(item.get("unverified_count") or 0)
            result.append(item)
        return result


def get_notice(notice_id: str, db_path: Path | None = None) -> dict[str, Any] | None:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM official_notices WHERE notice_id = ?;", (notice_id,)
        ).fetchone()
        return _deserialize_notice(row) if row else None


def insert_variant(variant: dict[str, Any], db_path: Path | None = None) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO submitted_variants (
                variant_id, matched_notice_id, parent_variant_id, language,
                raw_text, similarity_score, overall_verdict,
                extracted_fields_json, field_audit_json, mutation_tags_json,
                token_diff_json, embedding_json, submitted_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                variant["variant_id"],
                variant.get("matched_notice_id"),
                variant.get("parent_variant_id"),
                variant["language"],
                variant["raw_text"],
                float(variant["similarity_score"]),
                variant["overall_verdict"],
                json.dumps(variant["extracted_fields"]),
                json.dumps(variant["field_audit"]),
                json.dumps(variant["mutation_tags"]),
                json.dumps(variant["token_diff"]),
                json.dumps(variant["embedding"]),
                variant["submitted_at"],
            ),
        )


def _deserialize_variant(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    data["extracted_fields"] = json.loads(data.pop("extracted_fields_json"))
    data["field_audit"] = json.loads(data.pop("field_audit_json"))
    data["mutation_tags"] = json.loads(data.pop("mutation_tags_json"))
    data["token_diff"] = json.loads(data.pop("token_diff_json"))
    data["embedding"] = json.loads(data.pop("embedding_json"))
    return data


def list_variants_for_notice(
    notice_id: str, db_path: Path | None = None
) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT * FROM submitted_variants
            WHERE matched_notice_id = ?
            ORDER BY submitted_at ASC, variant_id ASC;
            """,
            (notice_id,),
        ).fetchall()
        return [_deserialize_variant(r) for r in rows]


def get_variant(variant_id: str, db_path: Path | None = None) -> dict[str, Any] | None:
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM submitted_variants WHERE variant_id = ?;", (variant_id,)
        ).fetchone()
        return _deserialize_variant(row) if row else None
