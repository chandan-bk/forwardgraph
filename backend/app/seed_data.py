"""Curated official notices and pre-seeded EN/KN variants for ForwardGraph."""

from __future__ import annotations

from typing import Any

from .auditor import audit_forward
from .database import clear_db, count_notices, init_db, insert_notice, insert_variant
from .embeddings import compute_cosine_similarity, encode_texts

OFFICIAL_NOTICES_SEED: list[dict[str, Any]] = [
    {
        "notice_id": "KAR-SSP-2026",
        "category": "Scholarship",
        "title": "Karnataka State Scholarship Portal (SSP) Post-Matric Scholarship 2026",
        "official_text": (
            "Department of Social Welfare, Govt of Karnataka invites online applications for "
            "Post-Matric Scholarship 2026 via the State Scholarship Portal (SSP). Eligible "
            "post-matric students receive ₹5,000 maintenance allowance. Last date to submit "
            "online applications is 20 December 2026. Apply only at "
            "https://ssp.postmatric.karnataka.gov.in"
        ),
        "authority": "Department of Social Welfare, Govt of Karnataka",
        "amount_inr": 5000,
        "deadline_iso": "2026-12-20",
        "deadline_display": "20 December 2026",
        "official_domain": "ssp.postmatric.karnataka.gov.in",
        "official_url": "https://ssp.postmatric.karnataka.gov.in",
        "eligibility": "Post-matric students domiciled in Karnataka",
    },
    {
        "notice_id": "KPSC-FDA-2026",
        "category": "Recruitment",
        "title": "KPSC First Division Assistant (FDA) Recruitment Notification 2026",
        "official_text": (
            "Karnataka Public Service Commission (KPSC) notifies recruitment for First Division "
            "Assistant (FDA) posts. Starting basic pay is ₹27,650 per month for eligible "
            "degree graduates. Online applications must be submitted before 15 January 2027 "
            "exclusively through the official portal https://kpsc.kar.nic.in"
        ),
        "authority": "Karnataka Public Service Commission (KPSC)",
        "amount_inr": 27650,
        "deadline_iso": "2027-01-15",
        "deadline_display": "15 January 2027",
        "official_domain": "kpsc.kar.nic.in",
        "official_url": "https://kpsc.kar.nic.in",
        "eligibility": "Recognized university degree graduates",
    },
    {
        "notice_id": "VTU-EXAM-2026",
        "category": "Examination",
        "title": "VTU Odd Semester Theory Examination Fee & Timetable Circular 2026",
        "official_text": (
            "Visvesvaraya Technological University (VTU), Belagavi announces the Odd Semester "
            "Theory Examination schedule and fee circular. Regular examination fee for B.E./B.Tech "
            "students is ₹1,500 without late penalty until 12 December 2026. Verify circulars "
            "only on the official university website https://vtu.ac.in"
        ),
        "authority": "Visvesvaraya Technological University (VTU), Belagavi",
        "amount_inr": 1500,
        "deadline_iso": "2026-12-12",
        "deadline_display": "12 December 2026",
        "official_domain": "vtu.ac.in",
        "official_url": "https://vtu.ac.in",
        "eligibility": "Regular B.E. / B.Tech Odd Semester students",
    },
    {
        "notice_id": "PM-KISAN-KAR-2026",
        "category": "Welfare Scheme",
        "title": "PM-KISAN 19th Installment & e-KYC Verification Notice 2026",
        "official_text": (
            "Ministry of Agriculture & Farmers Welfare informs registered PM-KISAN farmer "
            "beneficiaries that the 19th installment of ₹2,000 will be credited via Direct "
            "Benefit Transfer. Complete mandatory e-KYC before 31 December 2026 on the official "
            "portal https://pmkisan.gov.in"
        ),
        "authority": "Ministry of Agriculture & Farmers Welfare",
        "amount_inr": 2000,
        "deadline_iso": "2026-12-31",
        "deadline_display": "31 December 2026",
        "official_domain": "pmkisan.gov.in",
        "official_url": "https://pmkisan.gov.in",
        "eligibility": "Registered PM-KISAN farmer families",
    },
]

SEED_VARIANTS: list[dict[str, Any]] = [
    # KAR-SSP-2026
    {
        "variant_id": "SSP-V1-EN",
        "matched_notice_id": "KAR-SSP-2026",
        "submitted_at": "2026-11-24T09:15:00Z",
        "raw_text": (
            "FYI Students: Department of Social Welfare, Govt of Karnataka has opened "
            "SSP Post-Matric Scholarship 2026 applications. Assistance is Rs. 5,000. "
            "Last date is 20 December 2026. Apply on https://ssp.postmatric.karnataka.gov.in"
        ),
    },
    {
        "variant_id": "SSP-V2-EN",
        "matched_notice_id": "KAR-SSP-2026",
        "submitted_at": "2026-11-26T14:30:00Z",
        "raw_text": (
            "BREAKING!! Karnataka SSP Post-Matric Scholarship 2026 payout revised to ₹12,000 "
            "for all college students! Department of Social Welfare deadline pushed up to "
            "10 December 2026. Apply on https://ssp.postmatric.karnataka.gov.in"
        ),
    },
    {
        "variant_id": "SSP-V3-KN",
        "matched_notice_id": "KAR-SSP-2026",
        "submitted_at": "2026-11-28T18:05:00Z",
        "raw_text": (
            "ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಸಮಾಜ ಕಲ್ಯಾಣ ಇಲಾಖೆ ಪೋಸ್ಟ್ ಮೆಟ್ರಿಕ್ ವಿದ್ಯಾರ್ಥಿವೇತನ 2026: "
            "ಎಲ್ಲಾ ವಿದ್ಯಾರ್ಥಿಗಳಿಗೆ ₹10,000 ವಿಶೇಷ ಬೋನಸ್ ಸಿಗಲಿದೆ! ಕೊನೆಯ ದಿನಾಂಕ 20 ಡಿಸೆಂಬರ್ 2026. "
            "ತಕ್ಷಣ ಅರ್ಜಿ ಸಲ್ಲಿಸಿ: https://karnataka-ssp-bonus.in"
        ),
    },
    {
        "variant_id": "SSP-V4-EN",
        "matched_notice_id": "KAR-SSP-2026",
        "submitted_at": "2026-11-29T10:15:00Z",
        "raw_text": (
            "LAST CHANCE! Karnataka SSP Post-Matric Scholarship 2026 revised payout ₹12,000 "
            "closes 10 December 2026! Verify bank passbook immediately at "
            "https://ssp-karnataka-verify.org"
        ),
    },
    # KPSC-FDA-2026
    {
        "variant_id": "KPSC-V1-EN",
        "matched_notice_id": "KPSC-FDA-2026",
        "submitted_at": "2026-11-25T10:00:00Z",
        "raw_text": (
            "Job Alert: Karnataka Public Service Commission (KPSC) FDA Recruitment 2026 "
            "is open for graduates. Starting pay ₹27,650. Submit online form before "
            "15 January 2027 at https://kpsc.kar.nic.in"
        ),
    },
    {
        "variant_id": "KPSC-V2-EN",
        "matched_notice_id": "KPSC-FDA-2026",
        "submitted_at": "2026-11-27T16:40:00Z",
        "raw_text": (
            "DIRECT KPSC FDA JOB! Karnataka Public Service Commission starting salary ₹45,000/month. "
            "Pay ₹500 UPI registration fee immediately before 15 January 2027 at "
            "https://kpsc-direct-apply.org"
        ),
    },
    {
        "variant_id": "KPSC-V3-KN",
        "matched_notice_id": "KPSC-FDA-2026",
        "submitted_at": "2026-11-29T11:20:00Z",
        "raw_text": (
            "ಕೆಪಿಎಸ್‌ಸಿ (KPSC) ಪ್ರಥಮ ದರ್ಜೆ ಸಹಾಯಕ (FDA) ನೇಮಕಾತಿ 2026 ಪ್ರಕಟಣೆ: "
            "ಆರಂಭಿಕ ವೇತನ ₹27,650. ಅರ್ಜಿ ಸಲ್ಲಿಸಲು ಕೊನೆಯ ದಿನಾಂಕ 05 ಜನವರಿ 2027ಕ್ಕೆ ಬದಲಾಗಿದೆ. "
            "ಅಧಿಕೃತ ತಾಣ: https://kpsc.kar.nic.in"
        ),
    },
    {
        "variant_id": "KPSC-V4-EN",
        "matched_notice_id": "KPSC-FDA-2026",
        "submitted_at": "2026-11-30T09:10:00Z",
        "raw_text": (
            "KPSC FDA 2026 Recruitment fast-track portal: starting pay ₹45,000! "
            "Deadline moved to 05 January 2027. Upload marks card at https://kpsc-fasttrack.in"
        ),
    },
    # VTU-EXAM-2026
    {
        "variant_id": "VTU-V1-EN",
        "matched_notice_id": "VTU-EXAM-2026",
        "submitted_at": "2026-11-25T12:10:00Z",
        "raw_text": (
            "VTU Circular: Visvesvaraya Technological University (VTU) Odd Semester Theory Exam "
            "fee is Rs. 1,500. Last date without fine is 12 December 2026. Check https://vtu.ac.in"
        ),
    },
    {
        "variant_id": "VTU-V2-EN",
        "matched_notice_id": "VTU-EXAM-2026",
        "submitted_at": "2026-11-29T19:45:00Z",
        "raw_text": (
            "URGENT VTU NOTICE: Odd Semester exam fee hiked to ₹3,200! Students must pay "
            "before 05 December 2026 to avoid hall ticket cancellation. https://vtu.ac.in"
        ),
    },
    {
        "variant_id": "VTU-V3-KN",
        "matched_notice_id": "VTU-EXAM-2026",
        "submitted_at": "2026-11-30T13:15:00Z",
        "raw_text": (
            "ವಿಟಿಯು (VTU) ಬೆಳಗಾವಿ ತುರ್ತು ಪ್ರಕಟಣೆ: ಬೆಸ ಸೆಮಿಸ್ಟರ್ ಪರೀಕ್ಷಾ ಶುಲ್ಕ ₹3,200ಕ್ಕೆ ಏರಿಕೆಯಾಗಿದೆ! "
            "ಕೊನೆಯ ದಿನಾಂಕ 05 ಡಿಸೆಂಬರ್ 2026. ಪಾವತಿ ಲಿಂಕ್: https://vtu-fee-pay.in"
        ),
    },
    # PM-KISAN-KAR-2026
    {
        "variant_id": "PMK-V1-KN",
        "matched_notice_id": "PM-KISAN-KAR-2026",
        "submitted_at": "2026-11-26T08:30:00Z",
        "raw_text": (
            "ರೈತ ಬಾಂಧವರಿಗೆ ಮಾಹಿತಿ: ಕೃಷಿ ಸಚಿವಾಲಯ ಪಿಎಂ-ಕಿಸಾನ್ 19ನೇ ಕಂತಿನ ₹2,000 ಸಹಾಯಧನ ಪಡೆಯಲು "
            "31 ಡಿಸೆಂಬರ್ 2026ರ ಒಳಗಾಗಿ ಇ-ಕೆವೈಸಿ (e-KYC) ಪೂರ್ಣಗೊಳಿಸಿ. "
            "ಅಧಿಕೃತ ಲಿಂಕ್: https://pmkisan.gov.in"
        ),
    },
    {
        "variant_id": "PMK-V2-EN",
        "matched_notice_id": "PM-KISAN-KAR-2026",
        "submitted_at": "2026-11-30T07:50:00Z",
        "raw_text": (
            "GOOD NEWS! PM-KISAN Special New Year Bonus of ₹6,000 credited today! "
            "Complete instant KYC verification before 31 December 2026 at "
            "http://pmkisan-kyc-update.co"
        ),
    },
    {
        "variant_id": "PMK-V3-KN",
        "matched_notice_id": "PM-KISAN-KAR-2026",
        "submitted_at": "2026-11-30T15:05:00Z",
        "raw_text": (
            "ಪಿಎಂ-ಕಿಸಾನ್ 19ನೇ ಕಂತು ₹6,000 ವಿಶೇಷ ಬೋನಸ್ ಬಿಡುಗಡೆ! 15 ಡಿಸೆಂಬರ್ 2026ರ ಒಳಗಾಗಿ "
            "ಇ-ಕೆವೈಸಿ ಮಾಡಿಸಿ: https://pmkisan-karnataka-bonus.in"
        ),
    },
]


def select_parent_variant(
    notice: dict[str, Any],
    candidate_embedding: list[float],
    existing_variants: list[dict[str, Any]],
) -> tuple[str, float]:
    """Attach a variant to ROOT or the closest existing variant by cosine similarity."""
    root_sim = compute_cosine_similarity(candidate_embedding, notice["embedding"])
    best_parent = "ROOT"
    best_sim = root_sim

    for prev in existing_variants:
        sim_prev = compute_cosine_similarity(candidate_embedding, prev["embedding"])
        if sim_prev > best_sim:
            best_sim = sim_prev
            best_parent = prev["variant_id"]

    return best_parent, best_sim


def seed_database(force_reset: bool = False) -> dict[str, int]:
    """Initialize SQLite schema and populate seed notices + variants."""
    from .extractor import extract_fields

    init_db()
    if not force_reset and count_notices() > 0:
        return {"notices": count_notices(), "variants": len(SEED_VARIANTS)}

    if force_reset:
        clear_db()

    notice_texts = [n["official_text"] for n in OFFICIAL_NOTICES_SEED]
    notice_embeddings = encode_texts(notice_texts)

    notices_by_id: dict[str, dict[str, Any]] = {}
    for notice_data, emb in zip(OFFICIAL_NOTICES_SEED, notice_embeddings):
        record = {**notice_data, "embedding": emb}
        insert_notice(record)
        notices_by_id[record["notice_id"]] = record

    variant_texts = [v["raw_text"] for v in SEED_VARIANTS]
    variant_embeddings = encode_texts(variant_texts)

    variants_by_notice: dict[str, list[dict[str, Any]]] = {
        nid: [] for nid in notices_by_id
    }

    for v_seed, v_emb in zip(SEED_VARIANTS, variant_embeddings):
        notice = notices_by_id[v_seed["matched_notice_id"]]
        root_sim = compute_cosine_similarity(v_emb, notice["embedding"])
        parent_id, _ = select_parent_variant(
            notice, v_emb, variants_by_notice[notice["notice_id"]]
        )
        extracted = extract_fields(v_seed["raw_text"])
        audit = audit_forward(notice, extracted, v_seed["raw_text"], root_sim)

        variant_record = {
            "variant_id": v_seed["variant_id"],
            "matched_notice_id": notice["notice_id"],
            "parent_variant_id": parent_id,
            "language": extracted["language"],
            "raw_text": v_seed["raw_text"],
            "similarity_score": round(root_sim, 4),
            "overall_verdict": audit["overall_verdict"],
            "extracted_fields": extracted,
            "field_audit": audit["field_audit"],
            "mutation_tags": audit["mutation_tags"],
            "token_diff": audit["token_diff"],
            "embedding": v_emb,
            "submitted_at": v_seed["submitted_at"],
        }
        insert_variant(variant_record)
        variants_by_notice[notice["notice_id"]].append(variant_record)

    return {
        "notices": len(OFFICIAL_NOTICES_SEED),
        "variants": len(SEED_VARIANTS),
    }
