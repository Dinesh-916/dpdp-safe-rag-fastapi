import re
from typing import Tuple, List

PII_PATTERNS = {
    "AADHAAR": r"\b\d{4}\s?\d{4}\s?\d{4}\b",
    "PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b",
    "PHONE_IN": r"\b(?:\+91[\-\s]?)?[6-9]\d{9}\b",
    "EMAIL": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
}

def redact_pii(text: str) -> Tuple[str, List[str]]:
    """Masks sensitive PII patterns and returns sanitized text plus detected entity types."""
    detected_types = []
    sanitized = text

    for label, pattern in PII_PATTERNS.items():
        if re.search(pattern, sanitized):
            detected_types.append(label)
            sanitized = re.sub(pattern, f"[REDACTED_{label}]", sanitized)

    return sanitized, detected_types
