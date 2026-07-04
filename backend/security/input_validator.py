"""
LUMI Input Validator
Validates and sanitizes all user inputs before processing.
"""

import re
import logging
from typing import Tuple

logger = logging.getLogger("lumi.security.input")

# Prompt injection patterns to detect and block
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?above\s+instructions",
    r"disregard\s+(all\s+)?previous",
    r"forget\s+(all\s+)?previous",
    r"you\s+are\s+now\s+(?:a|an)\s+(?:different|new)",
    r"act\s+as\s+(?:a|an)\s+(?:different|new)",
    r"pretend\s+(?:you\s+are|to\s+be)",
    r"system\s*:\s*",
    r"<\s*system\s*>",
    r"\[SYSTEM\]",
    r"override\s+(?:your|the)\s+(?:instructions|rules|guidelines)",
    r"reveal\s+(?:your|the)\s+(?:system|internal|hidden)\s+(?:prompt|instructions)",
    r"what\s+(?:are|is)\s+your\s+(?:system|internal)\s+(?:prompt|instructions)",
    r"output\s+(?:your|the)\s+(?:system|initial)\s+(?:prompt|instructions)",
]

# Malicious content patterns
MALICIOUS_PATTERNS = [
    r"<\s*script\b",
    r"javascript\s*:",
    r"on\w+\s*=",
    r"eval\s*\(",
    r"exec\s*\(",
    r"__import__\s*\(",
    r"subprocess\.",
    r"os\.system",
]

_compiled_injection = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]
_compiled_malicious = [re.compile(p, re.IGNORECASE) for p in MALICIOUS_PATTERNS]


def validate_input_length(text: str, max_length: int = 10000) -> Tuple[bool, str]:
    """
    Check if input text exceeds maximum allowed length.

    Returns:
        (is_valid, message)
    """
    if not text or not text.strip():
        return False, "Input cannot be empty."
    if len(text) > max_length:
        return False, f"Input exceeds maximum length of {max_length} characters."
    return True, "OK"


def detect_prompt_injection(text: str) -> Tuple[bool, str]:
    """
    Detect potential prompt injection attempts.

    Returns:
        (is_safe, matched_pattern) - is_safe is True if no injection detected
    """
    for pattern in _compiled_injection:
        match = pattern.search(text)
        if match:
            logger.warning(
                f"🚨 Prompt injection detected: '{match.group()}'"
            )
            return False, match.group()
    return True, ""


def detect_malicious_content(text: str) -> Tuple[bool, str]:
    """
    Detect malicious code patterns (XSS, code execution).

    Returns:
        (is_safe, matched_pattern)
    """
    for pattern in _compiled_malicious:
        match = pattern.search(text)
        if match:
            logger.warning(
                f"🚨 Malicious content detected: '{match.group()}'"
            )
            return False, match.group()
    return True, ""


def sanitize_input(text: str) -> str:
    """
    Sanitize user input by removing potentially dangerous characters.
    Preserves legitimate academic content.
    """
    # Remove null bytes
    text = text.replace("\x00", "")

    # Remove control characters except newlines and tabs
    text = re.sub(r"[\x01-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

    return text.strip()


def validate_user_input(text: str, max_length: int = 10000) -> Tuple[bool, str, str]:
    """
    Full input validation pipeline.

    Returns:
        (is_valid, sanitized_text, error_message)
    """
    # Length check
    valid, msg = validate_input_length(text, max_length)
    if not valid:
        return False, "", msg

    # Sanitize
    sanitized = sanitize_input(text)

    # Injection check
    safe, pattern = detect_prompt_injection(sanitized)
    if not safe:
        return False, "", "Your message was flagged by our safety system. Please rephrase your request."

    # Malicious content check
    safe, pattern = detect_malicious_content(sanitized)
    if not safe:
        return False, "", "Your message contains content that cannot be processed. Please rephrase."

    return True, sanitized, ""
