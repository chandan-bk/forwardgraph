"""Hybrid LLM JSON + deterministic EN/KN structured field extractor.

IMPORTANT: Any optional LLM call is strictly limited to normalizing messy text
into structured JSON fields. Truth/falsehood verdicts are NEVER decided by an LLM.
"""

from __future__ import annotations

import datetime as dt
import json
import logging
import re
from typing import Any
from urllib.parse import urlparse

import httpx

from .config import settings

logger = logging.getLogger(__name__)

KANNADA_CHAR_RE = re.compile(r"[\u0C80-\u0CFF]")
URL_RE = re.compile(r"https?://[^\s<>\"'\)\]]+", re.IGNORECASE)
BARE_DOMAIN_RE = re.compile(
    r"\b(?:[a-z0-9-]+\.)+(?:gov\.in|nic\.in|ac\.in|org|in|co|com)\b",
    re.IGNORECASE,
)

KANNADA_DIGIT_MAP = str.maketrans("೦೧೨೩೪೫೬೭೮೯", "0123456789")

ENGLISH_MONTHS: dict[str, int] = {
    "january": 1,
    "jan": 1,
    "february": 2,
    "feb": 2,
    "march": 3,
    "mar": 3,
    "april": 4,
    "apr": 4,
    "may": 5,
    "june": 6,
    "jun": 6,
    "july": 7,
    "jul": 7,
    "august": 8,
    "aug": 8,
    "september": 9,
    "sep": 9,
    "sept": 9,
    "october": 10,
    "oct": 10,
    "november": 11,
    "nov": 11,
    "december": 12,
    "dec": 12,
}

KANNADA_MONTHS: dict[str, int] = {
    "ಜನವರಿ": 1,
    "ಫೆಬ್ರವರಿ": 2,
    "ಮಾರ್ಚ್": 3,
    "ಏಪ್ರಿಲ್": 4,
    "ಮೇ": 5,
    "ಜೂನ್": 6,
    "ಜುಲೈ": 7,
    "ಆಗಸ್ಟ್": 8,
    "ಸೆಪ್ಟೆಂಬರ್": 9,
    "ಅಕ್ಟೋಬರ್": 10,
    "ನವೆಂಬರ್": 11,
    "ಡಿಸೆಂಬರ್": 12,
}

MONTH_NAMES_BY_NUM: dict[int, str] = {
    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December",
}

AUTHORITY_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(
            r"(?:Department\s+of\s+Social\s+Welfare(?:,\s*Govt\.?\s*of\s*Karnataka)?|"
            r"ಸಮಾಜ\s*ಕಲ್ಯಾಣ\s*ಇಲಾಖೆ(?:\s*,\s*ಕರ್ನಾಟಕ\s*ಸರ್ಕಾರ)?|"
            r"ಕರ್ನಾಟಕ\s*ಸರ್ಕಾರದ?\s*ಸಮಾಜ\s*ಕಲ್ಯಾಣ\s*ಇಲಾಖೆ)",
            re.IGNORECASE,
        ),
        "Department of Social Welfare, Govt of Karnataka",
    ),
    (
        re.compile(
            r"(?:Karnataka\s+Public\s+Service\s+Commission|\bKPSC\b|ಕರ್ನಾಟಕ\s*ಲೋಕಸೇವಾ\s*ಆಯೋಗ)",
            re.IGNORECASE,
        ),
        "Karnataka Public Service Commission (KPSC)",
    ),
    (
        re.compile(
            r"(?:Visvesvaraya\s+Technological\s+University|\bVTU\b|ವಿಶ್ವೇಶ್ವರಯ್ಯ\s*ತಾಂತ್ರಿಕ\s*ವಿಶ್ವವಿದ್ಯಾಲಯ)",
            re.IGNORECASE,
        ),
        "Visvesvaraya Technological University (VTU), Belagavi",
    ),
    (
        re.compile(
            r"(?:Ministry\s+of\s+Agriculture(?:\s*&\s*Farmers\s*Welfare)?|"
            r"ಕೇಂದ್ರ\s*ಕೃಷಿ\s*ಸಚಿವಾಲಯ|ಕೃಷಿ\s*ಸಚಿವಾಲಯ|ಕೃಷಿ\s*ಮತ್ತು\s*ರೈತ\s*ಕಲ್ಯಾಣ\s*ಸಚಿವಾಲಯ)",
            re.IGNORECASE,
        ),
        "Ministry of Agriculture & Farmers Welfare",
    ),
    (
        re.compile(
            r"(?:Government\s+of\s+Karnataka|Govt\.?\s*of\s*Karnataka|ಕರ್ನಾಟಕ\s*ಸರ್ಕಾರ)",
            re.IGNORECASE,
        ),
        "Government of Karnataka",
    ),
]


def normalize_digits(text: str) -> str:
    return text.translate(KANNADA_DIGIT_MAP)


def detect_language(text: str) -> str:
    """Detect whether text is EN, KN, or MIXED."""
    has_kannada = bool(KANNADA_CHAR_RE.search(text))
    if not has_kannada:
        return "EN"
    # Strip URLs before checking whether Latin words are also used
    without_urls = URL_RE.sub(" ", text)
    without_urls = BARE_DOMAIN_RE.sub(" ", without_urls)
    latin_words = re.findall(r"[A-Za-z]{2,}", without_urls)
    if latin_words:
        return "MIXED"
    return "KN"


def extract_amounts(text: str) -> list[int]:
    """Extract all INR currency amounts from English or Kannada text."""
    norm = normalize_digits(text)
    matches: list[tuple[int, int]] = []

    prefix_re = re.compile(
        r"(?:₹|Rs\.?|INR|ರೂ\.?|ರೂಪಾಯಿ)\s*([0-9][0-9,]*)",
        re.IGNORECASE,
    )
    suffix_re = re.compile(
        r"([0-9][0-9,]*)\s*(?:₹|Rs\.?|INR|ರೂ\.?|ರೂಪಾಯಿ)",
        re.IGNORECASE,
    )

    for m in prefix_re.finditer(norm):
        val = int(m.group(1).replace(",", ""))
        if val > 0:
            matches.append((m.start(), val))

    for m in suffix_re.finditer(norm):
        val = int(m.group(1).replace(",", ""))
        if val > 0 and not any(abs(pos - m.start()) < 6 for pos, _ in matches):
            matches.append((m.start(), val))

    matches.sort(key=lambda pair: pair[0])
    return [val for _, val in matches]


def _format_display_date(d: dt.date) -> str:
    return f"{d.day:02d} {MONTH_NAMES_BY_NUM[d.month]} {d.year}"


def _build_valid_date(year: int, month: int, day: int) -> tuple[str, str] | None:
    try:
        parsed = dt.date(year, month, day)
        return parsed.isoformat(), _format_display_date(parsed)
    except ValueError:
        return None


def extract_deadline(text: str) -> tuple[str | None, str | None]:
    """Extract ISO date and human display date from English or Kannada dates."""
    norm = normalize_digits(text)

    # 1. ISO YYYY-MM-DD
    iso_m = re.search(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b", norm)
    if iso_m:
        res = _build_valid_date(int(iso_m.group(1)), int(iso_m.group(2)), int(iso_m.group(3)))
        if res:
            return res

    # 2. DD Month YYYY (English)
    en_months_pattern = "|".join(sorted(ENGLISH_MONTHS.keys(), key=len, reverse=True))
    dmy_en = re.search(
        rf"\b(\d{{1,2}})\s+({en_months_pattern})[,\s]+(20\d{{2}})\b",
        norm,
        re.IGNORECASE,
    )
    if dmy_en:
        day = int(dmy_en.group(1))
        month = ENGLISH_MONTHS[dmy_en.group(2).lower()]
        year = int(dmy_en.group(3))
        res = _build_valid_date(year, month, day)
        if res:
            return res

    # 3. Month DD, YYYY (English)
    mdy_en = re.search(
        rf"\b({en_months_pattern})\s+(\d{{1,2}})[,\s]+(20\d{{2}})\b",
        norm,
        re.IGNORECASE,
    )
    if mdy_en:
        month = ENGLISH_MONTHS[mdy_en.group(1).lower()]
        day = int(mdy_en.group(2))
        year = int(mdy_en.group(3))
        res = _build_valid_date(year, month, day)
        if res:
            return res

    # 4. DD KannadaMonth YYYY or KannadaMonth DD, YYYY
    kn_months_pattern = "|".join(sorted(KANNADA_MONTHS.keys(), key=len, reverse=True))
    dmy_kn = re.search(
        rf"(\d{{1,2}})\s*({kn_months_pattern})\S*\s*,?\s*(20\d{{2}})",
        norm,
    )
    if dmy_kn:
        day = int(dmy_kn.group(1))
        month = KANNADA_MONTHS[dmy_kn.group(2)]
        year = int(dmy_kn.group(3))
        res = _build_valid_date(year, month, day)
        if res:
            return res

    mdy_kn = re.search(
        rf"({kn_months_pattern})\S*\s+(\d{{1,2}})\s*,?\s*(20\d{{2}})",
        norm,
    )
    if mdy_kn:
        month = KANNADA_MONTHS[mdy_kn.group(1)]
        day = int(mdy_kn.group(2))
        year = int(mdy_kn.group(3))
        res = _build_valid_date(year, month, day)
        if res:
            return res

    # 5. Numeric DD/MM/YYYY or DD-MM-YYYY
    slash_m = re.search(r"\b(\d{1,2})[/-](\d{1,2})[/-](20\d{2})\b", norm)
    if slash_m:
        day = int(slash_m.group(1))
        month = int(slash_m.group(2))
        year = int(slash_m.group(3))
        res = _build_valid_date(year, month, day)
        if res:
            return res

    return None, None


def extract_urls_and_domain(text: str) -> tuple[list[str], str | None]:
    """Extract URLs and normalized netloc domain."""
    urls = [u.rstrip(".,!?;:)") for u in URL_RE.findall(text)]
    if urls:
        parsed = urlparse(urls[0])
        domain = parsed.netloc.lower()
        if domain.startswith("www."):
            domain = domain[4:]
        return urls, domain or None

    bare = BARE_DOMAIN_RE.findall(text)
    if bare:
        domain = bare[0].lower()
        if domain.startswith("www."):
            domain = domain[4:]
        return [f"https://{domain}"], domain

    return [], None


def extract_authority(text: str) -> str | None:
    """Extract issuing authority via canonical EN/KN patterns."""
    for pattern, canonical in AUTHORITY_PATTERNS:
        if pattern.search(text):
            return canonical

    generic = re.search(
        r"(?:issued\s+by|authority|department|ministry)\s*[:\-]\s*([A-Za-z0-9 ,.&()-]{4,70})",
        text,
        re.IGNORECASE,
    )
    if generic:
        return generic.group(1).strip().rstrip(".")
    return None


def extract_eligibility(text: str) -> str | None:
    """Extract short eligibility hint if explicitly stated."""
    patterns = [
        r"(post-?matric\s+students?)",
        r"(engineering\s+students?)",
        r"(degree\s+graduates?|graduates?)",
        r"(farmers?\s*(?:families|beneficiaries)?)",
        r"(ಪೋಸ್ಟ್[\s-]*ಮೆಟ್ರಿಕ್\s*ವಿದ್ಯಾರ್ಥಿ\S*)",
        r"(ರೈತ\S*)",
        r"(ಪದವೀಧರ\S*)",
        r"(ಎಂಜಿನಿಯರಿಂಗ್\s*ವಿದ್ಯಾರ್ಥಿ\S*)",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return None


def _try_llm_json_extract(text: str) -> dict[str, Any] | None:
    """Optional structured JSON extractor using GEMINI_API_KEY or OPENAI_API_KEY.

    Only normalizes messy text into structured fields; never makes truth verdicts.
    """
    prompt = (
        "Extract structured public-notice fields from the message below as strict JSON "
        "with keys: amount_inr (integer or null), deadline_iso (YYYY-MM-DD or null), "
        "domain (lowercase hostname or null), authority (string or null), "
        "eligibility (string or null). Do NOT judge whether the message is true or false.\n\n"
        f"Message:\n{text}"
    )

    try:
        if settings.gemini_api_key:
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"gemini-2.0-flash:generateContent?key={settings.gemini_api_key}"
            )
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0},
            }
            resp = httpx.post(url, json=payload, timeout=8.0)
            resp.raise_for_status()
            data = resp.json()
            raw = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(raw)

        if settings.openai_api_key:
            resp = httpx.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={
                    "model": "gpt-4o-mini",
                    "temperature": 0,
                    "response_format": {"type": "json_object"},
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=8.0,
            )
            resp.raise_for_status()
            raw = resp.json()["choices"][0]["message"]["content"]
            return json.loads(raw)
    except Exception as exc:
        logger.debug("Optional LLM extraction skipped/failed: %s", exc)
    return None


def extract_fields(text: str) -> dict[str, Any]:
    """Extract normalized structured fields from English or Kannada text."""
    language = detect_language(text)
    amounts = extract_amounts(text)
    amount_inr = amounts[0] if amounts else None
    deadline_iso, deadline_display = extract_deadline(text)
    urls_found, domain = extract_urls_and_domain(text)
    authority = extract_authority(text)
    eligibility = extract_eligibility(text)
    extraction_mode = "deterministic_regex"

    # Optional LLM augmentation only for fields not already extracted deterministically
    if (settings.gemini_api_key or settings.openai_api_key) and (
        amount_inr is None or deadline_iso is None or domain is None or authority is None
    ):
        llm_data = _try_llm_json_extract(text)
        if isinstance(llm_data, dict):
            extraction_mode = "hybrid_llm_regex"
            if amount_inr is None and isinstance(llm_data.get("amount_inr"), int):
                if llm_data["amount_inr"] > 0:
                    amount_inr = llm_data["amount_inr"]
            if deadline_iso is None and isinstance(llm_data.get("deadline_iso"), str):
                iso_val = llm_data["deadline_iso"].strip()
                if re.fullmatch(r"20\d{2}-\d{2}-\d{2}", iso_val):
                    parsed = _build_valid_date(*map(int, iso_val.split("-")))
                    if parsed:
                        deadline_iso, deadline_display = parsed
            if domain is None and isinstance(llm_data.get("domain"), str):
                dom_val = llm_data["domain"].strip().lower().lstrip("www.")
                if "." in dom_val and " " not in dom_val:
                    domain = dom_val
            if authority is None and isinstance(llm_data.get("authority"), str):
                auth_val = llm_data["authority"].strip()
                if auth_val:
                    authority = auth_val
            if eligibility is None and isinstance(llm_data.get("eligibility"), str):
                elig_val = llm_data["eligibility"].strip()
                if elig_val:
                    eligibility = elig_val

    return {
        "language": language,
        "amount_inr": amount_inr,
        "extra_amounts": amounts[1:] if len(amounts) > 1 else [],
        "deadline_iso": deadline_iso,
        "deadline_display": deadline_display,
        "official_domain": domain,
        "urls_found": urls_found,
        "authority": authority,
        "eligibility": eligibility,
        "extraction_mode": extraction_mode,
    }
