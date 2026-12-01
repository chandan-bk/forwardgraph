"""FastAPI application and REST API endpoints for ForwardGraph."""

from __future__ import annotations

import datetime as dt
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .auditor import UNVERIFIED, audit_forward
from .config import settings
from .database import (
    get_notice,
    get_variant,
    insert_variant,
    list_notices,
    list_notices_with_counts,
    list_variants_for_notice,
)
from .embeddings import compute_cosine_similarity, encode_text
from .extractor import extract_fields
from .reply_generator import generate_reply_cards
from .seed_data import seed_database, select_parent_variant


@asynccontextmanager
async def lifespan(_app: FastAPI):
    seed_database(force_reset=False)
    yield


app = FastAPI(
    title="ForwardGraph API",
    description="Deterministic Mutation-Aware Public Notice Auditor & Cross-Lingual Lineage Engine",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=3, max_length=5000)


def _public_notice(notice: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in notice.items() if k != "embedding"}


def _public_variant(variant: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in variant.items() if k != "embedding"}


@app.get("/api/health")
def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "embedding_model": settings.embedding_model_name,
        "similarity_threshold": settings.similarity_threshold,
    }


@app.get("/api/notices")
def get_notices() -> dict[str, Any]:
    notices = [_public_notice(n) for n in list_notices_with_counts()]
    return {"notices": notices}


@app.post("/api/analyze")
def analyze_forward(payload: AnalyzeRequest) -> dict[str, Any]:
    raw_text = payload.text.strip()
    if not raw_text:
        raise HTTPException(status_code=400, detail="Forwarded text cannot be empty.")

    notices = list_notices()
    if not notices:
        seed_database(force_reset=False)
        notices = list_notices()

    candidate_emb = encode_text(raw_text)

    best_notice: dict[str, Any] | None = None
    best_similarity = -1.0
    for notice in notices:
        sim = compute_cosine_similarity(candidate_emb, notice["embedding"])
        if sim > best_similarity:
            best_similarity = sim
            best_notice = notice

    extracted = extract_fields(raw_text)
    now_iso = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    variant_id = f"VAR-{uuid.uuid4().hex[:8].upper()}"

    if best_notice is None or best_similarity < settings.similarity_threshold:
        audit_result = audit_forward(None, extracted, raw_text, max(0.0, best_similarity))
        reply_cards = generate_reply_cards(None, audit_result)
        variant_record = {
            "variant_id": variant_id,
            "matched_notice_id": None,
            "parent_variant_id": None,
            "language": extracted["language"],
            "raw_text": raw_text,
            "similarity_score": round(max(0.0, best_similarity), 4),
            "overall_verdict": UNVERIFIED,
            "extracted_fields": extracted,
            "field_audit": audit_result["field_audit"],
            "mutation_tags": audit_result["mutation_tags"],
            "token_diff": audit_result["token_diff"],
            "embedding": candidate_emb,
            "submitted_at": now_iso,
        }
        insert_variant(variant_record)
        return {
            "variant_id": variant_id,
            "matched_notice": None,
            "parent_variant_id": None,
            "language": extracted["language"],
            "raw_text": raw_text,
            "similarity_score": round(max(0.0, best_similarity), 4),
            "overall_verdict": UNVERIFIED,
            "reason": audit_result["reason"],
            "extracted_fields": extracted,
            "field_audit": audit_result["field_audit"],
            "mutation_tags": audit_result["mutation_tags"],
            "token_diff": audit_result["token_diff"],
            "reply_cards": reply_cards,
            "submitted_at": now_iso,
        }

    existing_variants = list_variants_for_notice(best_notice["notice_id"])
    parent_id, _ = select_parent_variant(best_notice, candidate_emb, existing_variants)
    audit_result = audit_forward(best_notice, extracted, raw_text, best_similarity)
    reply_cards = generate_reply_cards(best_notice, audit_result)

    variant_record = {
        "variant_id": variant_id,
        "matched_notice_id": best_notice["notice_id"],
        "parent_variant_id": parent_id,
        "language": extracted["language"],
        "raw_text": raw_text,
        "similarity_score": round(best_similarity, 4),
        "overall_verdict": audit_result["overall_verdict"],
        "extracted_fields": extracted,
        "field_audit": audit_result["field_audit"],
        "mutation_tags": audit_result["mutation_tags"],
        "token_diff": audit_result["token_diff"],
        "embedding": candidate_emb,
        "submitted_at": now_iso,
    }
    insert_variant(variant_record)

    return {
        "variant_id": variant_id,
        "matched_notice": _public_notice(best_notice),
        "parent_variant_id": parent_id,
        "language": extracted["language"],
        "raw_text": raw_text,
        "similarity_score": round(best_similarity, 4),
        "overall_verdict": audit_result["overall_verdict"],
        "reason": audit_result["reason"],
        "extracted_fields": extracted,
        "field_audit": audit_result["field_audit"],
        "mutation_tags": audit_result["mutation_tags"],
        "token_diff": audit_result["token_diff"],
        "reply_cards": reply_cards,
        "submitted_at": now_iso,
    }


@app.get("/api/graph/{notice_id}")
def get_lineage_graph(notice_id: str) -> dict[str, Any]:
    notice = get_notice(notice_id)
    if not notice:
        raise HTTPException(status_code=404, detail=f"Notice '{notice_id}' not found.")

    variants = list_variants_for_notice(notice_id)
    variants_by_id = {v["variant_id"]: v for v in variants}

    children_map: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for v in variants:
        parent = v.get("parent_variant_id") or "ROOT"
        if parent != "ROOT" and parent not in variants_by_id:
            parent = "ROOT"
        children_map[parent].append(v)

    # BFS tree layout so child variants arrange cleanly below ROOT
    depth_buckets: dict[int, list[str]] = defaultdict(list)
    depth_map: dict[str, int] = {"ROOT": 0}
    queue: deque[str] = deque(["ROOT"])
    while queue:
        curr = queue.popleft()
        for child in children_map.get(curr, []):
            cid = child["variant_id"]
            depth_map[cid] = depth_map[curr] + 1
            depth_buckets[depth_map[cid]].append(cid)
            queue.append(cid)

    nodes: list[dict[str, Any]] = [
        {
            "id": "ROOT",
            "type": "officialNode",
            "position": {"x": 320, "y": 20},
            "data": {
                "node_kind": "official",
                "notice_id": notice["notice_id"],
                "category": notice["category"],
                "title": notice["title"],
                "authority": notice["authority"],
                "amount_inr": notice["amount_inr"],
                "deadline_display": notice["deadline_display"],
                "official_domain": notice["official_domain"],
                "official_url": notice["official_url"],
            },
        }
    ]

    x_spacing = 290
    y_spacing = 210
    center_x = 320

    for depth, node_ids in depth_buckets.items():
        total = len(node_ids)
        start_x = center_x - ((total - 1) * x_spacing) / 2
        for idx, vid in enumerate(node_ids):
            v = variants_by_id[vid]
            nodes.append(
                {
                    "id": vid,
                    "type": "variantNode",
                    "position": {
                        "x": int(start_x + idx * x_spacing),
                        "y": int(20 + depth * y_spacing),
                    },
                    "data": {
                        "node_kind": "variant",
                        "variant_id": vid,
                        "matched_notice_id": notice["notice_id"],
                        "parent_variant_id": v.get("parent_variant_id") or "ROOT",
                        "language": v["language"],
                        "raw_text": v["raw_text"],
                        "preview_text": (
                            v["raw_text"][:92] + "…"
                            if len(v["raw_text"]) > 92
                            else v["raw_text"]
                        ),
                        "similarity_score": v["similarity_score"],
                        "overall_verdict": v["overall_verdict"],
                        "mutation_tags": v["mutation_tags"],
                        "submitted_at": v["submitted_at"],
                    },
                }
            )

    edges: list[dict[str, Any]] = []
    for v in variants:
        parent = v.get("parent_variant_id") or "ROOT"
        if parent != "ROOT" and parent not in variants_by_id:
            parent = "ROOT"
        if parent == "ROOT":
            edge_sim = v["similarity_score"]
        else:
            edge_sim = compute_cosine_similarity(
                v["embedding"], variants_by_id[parent]["embedding"]
            )
        edges.append(
            {
                "id": f"e-{parent}-{v['variant_id']}",
                "source": parent,
                "target": v["variant_id"],
                "label": f"sim: {edge_sim:.2f}",
                "animated": v["overall_verdict"] == "CONTRADICTS SOURCE",
                "data": {
                    "similarity": round(edge_sim, 4),
                    "verdict": v["overall_verdict"],
                },
            }
        )

    return {
        "notice": _public_notice(notice),
        "nodes": nodes,
        "edges": edges,
    }


@app.get("/api/variants/{variant_id}")
def get_variant_detail(variant_id: str) -> dict[str, Any]:
    variant = get_variant(variant_id)
    if not variant:
        raise HTTPException(status_code=404, detail=f"Variant '{variant_id}' not found.")

    notice = (
        get_notice(variant["matched_notice_id"])
        if variant.get("matched_notice_id")
        else None
    )
    audit_payload = {
        "overall_verdict": variant["overall_verdict"],
        "field_audit": variant["field_audit"],
        "mutation_tags": variant["mutation_tags"],
        "token_diff": variant["token_diff"],
    }
    reply_cards = generate_reply_cards(notice, audit_payload)

    if notice is None:
        reason = "No matching official notice found in trusted registry."
    elif variant["overall_verdict"] == "CONTRADICTS SOURCE":
        contradictions = sum(
            1 for r in variant["field_audit"] if r["verdict"] == "CONTRADICTS SOURCE"
        )
        reason = (
            f"Detected {contradictions} field contradiction(s) compared to "
            f"official notice {notice['notice_id']}."
        )
    elif variant["overall_verdict"] == "MATCHES SOURCE":
        reason = f"Verified key fields match official notice {notice['notice_id']}."
    else:
        reason = f"Matched topic {notice['notice_id']}, but insufficient verifiable fields."

    return {
        **_public_variant(variant),
        "matched_notice": _public_notice(notice) if notice else None,
        "reason": reason,
        "reply_cards": reply_cards,
    }


@app.post("/api/reset")
def reset_demo_data() -> dict[str, Any]:
    counts = seed_database(force_reset=True)
    return {
        "status": "reset_complete",
        **counts,
    }
