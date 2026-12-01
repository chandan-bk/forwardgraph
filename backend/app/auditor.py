"""Deterministic field-by-field auditor and token-level diff generator.

All truth comparisons are strictly deterministic Python checks.
Three-state calibrated verdicts:
  - MATCHES SOURCE
  - CONTRADICTS SOURCE
  - UNVERIFIED
"""

from __future__ import annotations

import datetime as dt
import difflib
import re
from typing import Any

MATCHES = "MATCHES SOURCE"
CONTRADICTS = "CONTRADICTS SOURCE"
UNVERIFIED = "UNVERIFIED"

AUTHORITY_ALIASES: dict[str, tuple[str, ...]] = {
    "Department of Social Welfare, Govt of Karnataka": (
        "department of social welfare",
        "social welfare",
        "govt of karnataka",
        "government of karnataka",
        "ಸಮಾಜ ಕಲ್ಯಾಣ ಇಲಾಖೆ",
        "ಕರ್ನಾಟಕ ಸರ್ಕಾರ",
    ),
    "Karnataka Public Service Commission (KPSC)": (
        "karnataka public service commission",
        "kpsc",
        "ಕರ್ನಾಟಕ ಲೋಕಸೇವಾ ಆಯೋಗ",
    ),
    "Visvesvaraya Technological University (VTU), Belagavi": (
        "visvesvaraya technological university",
        "vtu",
        "ವಿಶ್ವೇಶ್ವರಯ್ಯ ತಾಂತ್ರಿಕ ವಿಶ್ವವಿದ್ಯಾಲಯ",
    ),
    "Ministry of Agriculture & Farmers Welfare": (
        "ministry of agriculture",
        "farmers welfare",
        "ಕೃಷಿ ಸಚಿವಾಲಯ",
        "ಕೃಷಿ ಮತ್ತು ರೈತ ಕಲ್ಯಾಣ",
    ),
}


def _format_inr(amount: int | None) -> str:
    if amount is None:
        return "Not mentioned"
    return f"₹{amount:,}"


def _audit_amount(
    official_amount: int | None,
    extracted_amount: int | None,
    extra_amounts: list[int],
) -> tuple[dict[str, Any], list[str]]:
    tags: list[str] = []
    if official_amount is None and extracted_amount is None:
        return {
            "field": "Amount / Fee",
            "key": "amount_inr",
            "official_value": "N/A",
            "forwarded_value": "Not mentioned",
            "verdict": UNVERIFIED,
            "delta_note": "No monetary figure in official record",
        }, tags

    if extracted_amount is None:
        return {
            "field": "Amount / Fee",
            "key": "amount_inr",
            "official_value": _format_inr(official_amount),
            "forwarded_value": "Not mentioned",
            "verdict": UNVERIFIED,
            "delta_note": "Amount missing from forward",
        }, tags

    if official_amount is not None and extracted_amount == official_amount:
        if extra_amounts:
            extra_str = ", ".join(_format_inr(x) for x in extra_amounts)
            tags.append(f"Suspicious Extra Fee ({extra_str})")
            return {
                "field": "Amount / Fee",
                "key": "amount_inr",
                "official_value": _format_inr(official_amount),
                "forwarded_value": f"{_format_inr(extracted_amount)} (+ {extra_str} fee)",
                "verdict": CONTRADICTS,
                "delta_note": f"Unauthorized extra fee claimed: {extra_str}",
            }, tags
        return {
            "field": "Amount / Fee",
            "key": "amount_inr",
            "official_value": _format_inr(official_amount),
            "forwarded_value": _format_inr(extracted_amount),
            "verdict": MATCHES,
            "delta_note": "Exact match",
        }, tags

    delta = extracted_amount - (official_amount or 0)
    sign_str = f"+₹{delta:,}" if delta > 0 else f"-₹{abs(delta):,}"
    tags.append(f"Amount {sign_str}")
    delta_note = (
        f"{sign_str} inflated" if delta > 0 else f"{sign_str} reduced"
    )
    forwarded_display = _format_inr(extracted_amount)
    if extra_amounts:
        extra_str = ", ".join(_format_inr(x) for x in extra_amounts)
        forwarded_display = f"{forwarded_display} (+ {extra_str} fee)"
        tags.append(f"Extra Fee {extra_str}")
        delta_note = f"{delta_note}; extra {extra_str} fee"

    return {
        "field": "Amount / Fee",
        "key": "amount_inr",
        "official_value": _format_inr(official_amount),
        "forwarded_value": forwarded_display,
        "verdict": CONTRADICTS,
        "delta_note": delta_note,
    }, tags


def _audit_deadline(
    official_iso: str | None,
    official_display: str | None,
    extracted_iso: str | None,
    extracted_display: str | None,
) -> tuple[dict[str, Any], list[str]]:
    tags: list[str] = []
    off_disp = official_display or official_iso or "N/A"
    if extracted_iso is None:
        return {
            "field": "Deadline",
            "key": "deadline_iso",
            "official_value": off_disp,
            "forwarded_value": "Not mentioned",
            "verdict": UNVERIFIED,
            "delta_note": "No deadline specified in forward",
        }, tags

    ext_disp = extracted_display or extracted_iso
    if official_iso is not None and extracted_iso == official_iso:
        return {
            "field": "Deadline",
            "key": "deadline_iso",
            "official_value": off_disp,
            "forwarded_value": ext_disp,
            "verdict": MATCHES,
            "delta_note": "Exact date match",
        }, tags

    if official_iso is not None:
        d_off = dt.date.fromisoformat(official_iso)
        d_ext = dt.date.fromisoformat(extracted_iso)
        diff_days = (d_ext - d_off).days
        if diff_days < 0:
            note = f"{abs(diff_days)} days earlier (false urgency)"
            tags.append(f"Deadline {diff_days}d")
        else:
            note = f"{diff_days} days later"
            tags.append(f"Deadline +{diff_days}d")
    else:
        note = "Differs from official record"
        tags.append("Deadline Altered")

    return {
        "field": "Deadline",
        "key": "deadline_iso",
        "official_value": off_disp,
        "forwarded_value": ext_disp,
        "verdict": CONTRADICTS,
        "delta_note": note,
    }, tags


def _audit_domain(
    official_domain: str,
    extracted_domain: str | None,
) -> tuple[dict[str, Any], list[str]]:
    tags: list[str] = []
    if not extracted_domain:
        return {
            "field": "Official Link / Domain",
            "key": "official_domain",
            "official_value": official_domain,
            "forwarded_value": "No URL included",
            "verdict": UNVERIFIED,
            "delta_note": "No link provided to verify",
        }, tags

    off_norm = official_domain.lower().lstrip("www.")
    ext_norm = extracted_domain.lower().lstrip("www.")
    if ext_norm == off_norm or ext_norm.endswith("." + off_norm):
        return {
            "field": "Official Link / Domain",
            "key": "official_domain",
            "official_value": official_domain,
            "forwarded_value": extracted_domain,
            "verdict": MATCHES,
            "delta_note": "Verified official domain",
        }, tags

    tags.append("Fake Domain")
    return {
        "field": "Official Link / Domain",
        "key": "official_domain",
        "official_value": official_domain,
        "forwarded_value": extracted_domain,
        "verdict": CONTRADICTS,
        "delta_note": f"Suspicious domain: {extracted_domain}",
    }, tags


def _audit_authority(
    official_authority: str,
    extracted_authority: str | None,
) -> tuple[dict[str, Any], list[str]]:
    tags: list[str] = []
    if not extracted_authority:
        return {
            "field": "Issuing Authority",
            "key": "authority",
            "official_value": official_authority,
            "forwarded_value": "Not explicitly named",
            "verdict": UNVERIFIED,
            "delta_note": "Authority missing from forward",
        }, tags

    off_low = official_authority.lower()
    ext_low = extracted_authority.lower()
    aliases = AUTHORITY_ALIASES.get(official_authority, ())
    is_match = (
        ext_low in off_low
        or off_low in ext_low
        or any(alias in ext_low for alias in aliases)
    )
    if is_match:
        return {
            "field": "Issuing Authority",
            "key": "authority",
            "official_value": official_authority,
            "forwarded_value": extracted_authority,
            "verdict": MATCHES,
            "delta_note": "Matches issuing body",
        }, tags

    tags.append("Altered Authority")
    return {
        "field": "Issuing Authority",
        "key": "authority",
        "official_value": official_authority,
        "forwarded_value": extracted_authority,
        "verdict": CONTRADICTS,
        "delta_note": "Authority differs from official record",
    }, tags


def compute_token_diff(official_text: str, forwarded_text: str) -> dict[str, Any]:
    """Compute token-level SequenceMatcher diff between official text and forward."""
    off_tokens = re.findall(r"\S+", official_text)
    fwd_tokens = re.findall(r"\S+", forwarded_text)
    matcher = difflib.SequenceMatcher(a=off_tokens, b=fwd_tokens, autojunk=False)

    segments: list[dict[str, str]] = []
    changed_phrases: list[dict[str, str]] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        off_slice = " ".join(off_tokens[i1:i2])
        fwd_slice = " ".join(fwd_tokens[j1:j2])
        segments.append(
            {
                "type": tag,
                "official": off_slice,
                "forwarded": fwd_slice,
            }
        )
        if tag in ("replace", "insert") and fwd_slice:
            changed_phrases.append(
                {
                    "type": tag,
                    "official": off_slice,
                    "forwarded": fwd_slice,
                }
            )

    return {
        "similarity_ratio": round(matcher.ratio(), 3),
        "segments": segments,
        "changed_phrases": changed_phrases[:12],
    }


def audit_forward(
    notice: dict[str, Any] | None,
    extracted: dict[str, Any],
    raw_text: str,
    similarity_score: float,
) -> dict[str, Any]:
    """Run deterministic field audit against a matched official notice (or None)."""
    if notice is None:
        return {
            "overall_verdict": UNVERIFIED,
            "reason": "No matching official notice found in trusted registry.",
            "field_audit": [
                {
                    "field": "Amount / Fee",
                    "key": "amount_inr",
                    "official_value": "No matched source",
                    "forwarded_value": _format_inr(extracted.get("amount_inr")),
                    "verdict": UNVERIFIED,
                    "delta_note": "No trusted notice above similarity threshold",
                },
                {
                    "field": "Deadline",
                    "key": "deadline_iso",
                    "official_value": "No matched source",
                    "forwarded_value": extracted.get("deadline_display") or "Not mentioned",
                    "verdict": UNVERIFIED,
                    "delta_note": "No trusted notice above similarity threshold",
                },
                {
                    "field": "Official Link / Domain",
                    "key": "official_domain",
                    "official_value": "No matched source",
                    "forwarded_value": extracted.get("official_domain") or "No URL included",
                    "verdict": UNVERIFIED,
                    "delta_note": "No trusted notice above similarity threshold",
                },
                {
                    "field": "Issuing Authority",
                    "key": "authority",
                    "official_value": "No matched source",
                    "forwarded_value": extracted.get("authority") or "Not explicitly named",
                    "verdict": UNVERIFIED,
                    "delta_note": "No trusted notice above similarity threshold",
                },
            ],
            "mutation_tags": ["Unverified Source"],
            "token_diff": {
                "similarity_ratio": 0.0,
                "segments": [{"type": "insert", "official": "", "forwarded": raw_text}],
                "changed_phrases": [{"type": "insert", "official": "", "forwarded": raw_text}],
            },
        }

    amount_row, amount_tags = _audit_amount(
        notice.get("amount_inr"),
        extracted.get("amount_inr"),
        extracted.get("extra_amounts") or [],
    )
    deadline_row, deadline_tags = _audit_deadline(
        notice.get("deadline_iso"),
        notice.get("deadline_display"),
        extracted.get("deadline_iso"),
        extracted.get("deadline_display"),
    )
    domain_row, domain_tags = _audit_domain(
        notice["official_domain"],
        extracted.get("official_domain"),
    )
    authority_row, authority_tags = _audit_authority(
        notice["authority"],
        extracted.get("authority"),
    )

    field_audit = [amount_row, deadline_row, domain_row, authority_row]
    mutation_tags = amount_tags + deadline_tags + domain_tags + authority_tags

    contradictions = sum(1 for row in field_audit if row["verdict"] == CONTRADICTS)
    matches = sum(1 for row in field_audit if row["verdict"] == MATCHES)

    if contradictions > 0:
        overall_verdict = CONTRADICTS
        reason = (
            f"Detected {contradictions} field contradiction(s) compared to "
            f"official notice {notice['notice_id']}."
        )
    elif matches >= 2:
        overall_verdict = MATCHES
        reason = (
            f"Verified {matches} key fields match official notice {notice['notice_id']} "
            f"with no contradictions."
        )
    else:
        overall_verdict = UNVERIFIED
        reason = (
            f"Matched topic {notice['notice_id']} ({similarity_score:.1%} similarity), "
            "but fewer than 2 verifiable fields were present."
        )

    token_diff = compute_token_diff(notice["official_text"], raw_text)

    return {
        "overall_verdict": overall_verdict,
        "reason": reason,
        "field_audit": field_audit,
        "mutation_tags": mutation_tags,
        "token_diff": token_diff,
    }
