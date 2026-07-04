"""
LUMI PII Detector & Masker
Detects and masks Personally Identifiable Information in text.
"""

import re
import logging
from dataclasses import dataclass, field
from typing import List, Tuple

logger = logging.getLogger("lumi.security.pii")


@dataclass
class PIIMatch:
    """A detected PII match."""
    pii_type: str          # email, phone, student_id, address, name_pattern
    original: str          # The original matched text
    masked: str            # The masked version
    start: int             # Start index in text
    end: int               # End index in text


# PII detection patterns
PII_PATTERNS = {
    "email": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
    ),
    "phone": re.compile(
        r"\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}\b"
    ),
    "student_id": re.compile(
        r"\b(?:student\s*id|roll\s*(?:no|number)|reg(?:istration)?\s*(?:no|number))\s*[:\-]?\s*([A-Z0-9]{4,15})\b",
        re.IGNORECASE,
    ),
    "ssn": re.compile(
        r"\b\d{3}[-]?\d{2}[-]?\d{4}\b"
    ),
    "credit_card": re.compile(
        r"\b(?:\d{4}[-\s]?){3}\d{4}\b"
    ),
    "ip_address": re.compile(
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
    ),
    "address": re.compile(
        r"\b\d{1,5}\s+[\w\s]{2,30}(?:street|st|avenue|ave|road|rd|boulevard|blvd|drive|dr|lane|ln|way|court|ct)\b",
        re.IGNORECASE,
    ),
}


def _mask_email(email: str) -> str:
    """Mask email: j***@e***.com"""
    parts = email.split("@")
    if len(parts) != 2:
        return "***@***.***"
    user = parts[0][0] + "***" if parts[0] else "***"
    domain_parts = parts[1].split(".")
    domain = domain_parts[0][0] + "***" if domain_parts[0] else "***"
    tld = domain_parts[-1] if len(domain_parts) > 1 else "***"
    return f"{user}@{domain}.{tld}"


def _mask_phone(phone: str) -> str:
    """Mask phone: ***-***-1234"""
    digits = re.sub(r"\D", "", phone)
    if len(digits) >= 4:
        return "***-***-" + digits[-4:]
    return "***-***-****"


def _mask_generic(text: str) -> str:
    """Mask generic PII: show first and last char with *** in between."""
    if len(text) <= 2:
        return "***"
    return text[0] + "***" + text[-1]


def _mask_student_id(text: str) -> str:
    """Mask student ID while preserving label."""
    # Find the ID portion (alphanumeric at end)
    match = re.search(r"([A-Z0-9]{4,15})", text, re.IGNORECASE)
    if match:
        sid = match.group(1)
        masked = sid[:2] + "***" + sid[-1] if len(sid) > 3 else "***"
        return text.replace(sid, masked)
    return "***"


# Masking function dispatcher
MASKERS = {
    "email": _mask_email,
    "phone": _mask_phone,
    "student_id": _mask_student_id,
    "ssn": lambda x: "***-**-" + x[-4:] if len(x) >= 4 else "***",
    "credit_card": lambda x: "****-****-****-" + re.sub(r"\D", "", x)[-4:],
    "ip_address": lambda x: "***.***.***.***",
    "address": lambda x: "[ADDRESS REDACTED]",
}


def detect_pii(text: str) -> List[PIIMatch]:
    """
    Scan text for PII and return all matches.

    Returns:
        List of PIIMatch objects with type, original, masked text, and positions.
    """
    matches = []
    for pii_type, pattern in PII_PATTERNS.items():
        for match in pattern.finditer(text):
            original = match.group()
            masker = MASKERS.get(pii_type, _mask_generic)
            masked = masker(original)
            matches.append(PIIMatch(
                pii_type=pii_type,
                original=original,
                masked=masked,
                start=match.start(),
                end=match.end(),
            ))

    if matches:
        types_found = set(m.pii_type for m in matches)
        logger.info(f"🔍 PII detected: {types_found} ({len(matches)} matches)")

    return matches


def mask_pii(text: str) -> Tuple[str, List[PIIMatch]]:
    """
    Detect and mask all PII in text.

    Returns:
        (masked_text, list_of_matches)
    """
    matches = detect_pii(text)
    if not matches:
        return text, []

    # Sort matches by position (reverse) to replace from end to start
    sorted_matches = sorted(matches, key=lambda m: m.start, reverse=True)

    masked_text = text
    for match in sorted_matches:
        masked_text = (
            masked_text[:match.start] + match.masked + masked_text[match.end:]
        )

    return masked_text, matches


def has_pii(text: str) -> bool:
    """Quick check if text contains any PII."""
    return len(detect_pii(text)) > 0


def get_pii_summary(matches: List[PIIMatch]) -> dict:
    """Get a summary of detected PII for audit logging."""
    if not matches:
        return {"pii_found": False, "types": [], "count": 0}

    types = list(set(m.pii_type for m in matches))
    return {
        "pii_found": True,
        "types": types,
        "count": len(matches),
        "details": [
            {"type": m.pii_type, "masked": m.masked}
            for m in matches
        ],
    }
