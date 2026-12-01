"""Bilingual (English & Kannada) WhatsApp correction card formatter."""

from __future__ import annotations

from typing import Any

from .auditor import CONTRADICTS, MATCHES


def generate_reply_cards(
    notice: dict[str, Any] | None,
    audit_result: dict[str, Any],
) -> dict[str, str]:
    """Generate copy-ready English and Kannada WhatsApp verification replies."""
    verdict = audit_result["overall_verdict"]
    field_audit = audit_result["field_audit"]

    if notice is None or (verdict != CONTRADICTS and verdict != MATCHES):
        if notice is None:
            en_msg = (
                "⏳ *Unverified Notice Alert (ForwardGraph)*\n\n"
                "This forwarded message does *not* match any verified public notice in our "
                "official registry.\n\n"
                "Please do *not* share personal details, Aadhaar, or bank/UPI info until you "
                "confirm directly on an official `.gov.in` / `.nic.in` portal."
            )
            kn_msg = (
                "⏳ *ಪರಿಶೀಲಿಸದ ಸಂದೇಶ ಎಚ್ಚರಿಕೆ (ForwardGraph)*\n\n"
                "ಈ ಫಾರ್ವರ್ಡ್ ಸಂದೇಶವು ನಮ್ಮ ಅಧಿಕೃತ ಸಾರ್ವಜನಿಕ ಸೂಚನೆಗಳ ಪಟ್ಟಿಯಲ್ಲಿ ಕಂಡುಬಂದಿಲ್ಲ.\n\n"
                "ದಯವಿಟ್ಟು ಅಧಿಕೃತ `.gov.in` / `.nic.in` ಜಾಲತಾಣದಲ್ಲಿ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳುವವರೆಗೆ "
                "ವೈಯಕ್ತಿಕ ಮಾಹಿತಿ, ಆಧಾರ್ ಅಥವಾ ಬ್ಯಾಂಕ್/ಯುಪಿಐ ವಿವರಗಳನ್ನು ಹಂಚಿಕೊಳ್ಳಬೇಡಿ."
            )
            return {"english": en_msg, "kannada": kn_msg}

        en_msg = (
            f"⏳ *Partially Unverified Forward ({notice['notice_id']})*\n\n"
            f"This message relates to *{notice['title']}*, but omits key verifiable details.\n"
            f"✅ Official Portal: {notice['official_url']}"
        )
        kn_msg = (
            f"⏳ *ಭಾಗಶಃ ಪರಿಶೀಲಿಸದ ಸಂದೇಶ ({notice['notice_id']})*\n\n"
            f"ಈ ಸಂದೇಶವು *{notice['title']}* ಕುರಿತಾಗಿದೆ, ಆದರೆ ಪ್ರಮುಖ ವಿವರಗಳು ಸ್ಪಷ್ಟವಾಗಿಲ್ಲ.\n"
            f"✅ ಅಧಿಕೃತ ಜಾಲತಾಣ: {notice['official_url']}"
        )
        return {"english": en_msg, "kannada": kn_msg}

    if verdict == MATCHES:
        en_msg = (
            f"✅ *Verified Public Notice ({notice['notice_id']})*\n\n"
            f"The key details in this forward match the official record for *{notice['title']}*:\n"
            f"• Authority: {notice['authority']}\n"
            f"• Official Amount: ₹{notice['amount_inr']:,}\n"
            f"• Official Deadline: {notice['deadline_display']}\n\n"
            f"🔗 Official Link: {notice['official_url']}"
        )
        kn_msg = (
            f"✅ *ದೃಢೀಕೃತ ಅಧಿಕೃತ ಸೂಚನೆ ({notice['notice_id']})*\n\n"
            f"ಈ ಸಂದೇಶದಲ್ಲಿನ ಪ್ರಮುಖ ಮಾಹಿತಿಗಳು *{notice['title']}* ಅಧಿಕೃತ ಪ್ರಕಟಣೆಯೊಂದಿಗೆ ಹೊಂದಾಣಿಕೆಯಾಗುತ್ತವೆ:\n"
            f"• ಪ್ರಾಧಿಕಾರ: {notice['authority']}\n"
            f"• ಅಧಿಕೃತ ಮೊತ್ತ: ₹{notice['amount_inr']:,}\n"
            f"• ಕೊನೆಯ ದಿನಾಂಕ: {notice['deadline_display']}\n\n"
            f"🔗 ಅಧಿಕೃತ ಲಿಂಕ್: {notice['official_url']}"
        )
        return {"english": en_msg, "kannada": kn_msg}

    # CONTRADICTS SOURCE
    contradictions_en: list[str] = []
    contradictions_kn: list[str] = []
    field_kn_labels = {
        "Amount / Fee": "ಮೊತ್ತ / ಶುಲ್ಕ",
        "Deadline": "ಕೊನೆಯ ದಿನಾಂಕ",
        "Official Link / Domain": "ಅಧಿಕೃತ ಲಿಂಕ್ / ಡೊಮೇನ್",
        "Issuing Authority": "ಪ್ರಕಟಿಸಿದ ಪ್ರಾಧಿಕಾರ",
    }

    for row in field_audit:
        if row["verdict"] == CONTRADICTS:
            contradictions_en.append(
                f"• *{row['field']}:* Forward claims `{row['forwarded_value']}` "
                f"→ Official truth is *{row['official_value']}* ({row['delta_note']})"
            )
            kn_label = field_kn_labels.get(row["field"], row["field"])
            contradictions_kn.append(
                f"• *{kn_label}:* ಸಂದೇಶದಲ್ಲಿ `{row['forwarded_value']}` ಎಂದು ಬದಲಾಯಿಸಲಾಗಿದೆ "
                f"→ ಅಧಿಕೃತ ಸತ್ಯ: *{row['official_value']}*"
            )

    en_bullets = "\n".join(contradictions_en)
    kn_bullets = "\n".join(contradictions_kn)

    en_msg = (
        f"⚠️ *Fact-Check Alert: Altered Forward Detected ({notice['notice_id']})*\n\n"
        f"This forward about *{notice['title']}* contains edited details that contradict the official notice:\n"
        f"{en_bullets}\n\n"
        f"✅ *Verify directly at the official portal:* {notice['official_url']}\n"
        f"Please avoid clicking unofficial links or sharing this altered version."
    )
    kn_msg = (
        f"⚠️ *ಎಚ್ಚರಿಕೆ: ತಿದ್ದುಪಡಿ ಮಾಡಲಾದ ನಕಲಿ/ತಪ್ಪು ಮಾಹಿತಿ ({notice['notice_id']})*\n\n"
        f"*{notice['title']}* ಕುರಿತ ಈ ವಾಟ್ಸಾಪ್ ಸಂದೇಶದಲ್ಲಿ ಅಧಿಕೃತ ಸೂಚನೆಗೆ ವಿರುದ್ಧವಾದ ಬದಲಾವಣೆಗಳಿವೆ:\n"
        f"{kn_bullets}\n\n"
        f"✅ *ಅಧಿಕೃತ ಜಾಲತಾಣದಲ್ಲಿ ಮಾತ್ರ ಪರಿಶೀಲಿಸಿ:* {notice['official_url']}\n"
        f"ದಯವಿಟ್ಟು ಅನಧಿಕೃತ ಲಿಂಕ್‌ಗಳನ್ನು ಕ್ಲಿಕ್ ಮಾಡಬೇಡಿ ಮತ್ತು ಈ ತಪ್ಪು ಸಂದೇಶವನ್ನು ಫಾರ್ವರ್ಡ್ ಮಾಡಬೇಡಿ."
    )
    return {"english": en_msg, "kannada": kn_msg}
