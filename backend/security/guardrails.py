"""
LUMI Security Guardrails
ADK callback-based security layer for input/output validation.
Integrates with the orchestrator via before_agent_callback and after_agent_callback.
"""

import logging
from typing import Optional
from google.genai import types as genai_types

from backend.security.input_validator import validate_user_input
from backend.security.pii_detector import mask_pii, get_pii_summary

logger = logging.getLogger("lumi.security.guardrails")


def _extract_user_message(invocation_context) -> str:
    """Extract the last user message from the invocation context."""
    try:
        # Access the user's input from the session events
        session = invocation_context.session
        if session and session.events:
            for event in reversed(session.events):
                if event.content and event.content.role == "user":
                    for part in event.content.parts:
                        if part.text:
                            return part.text
    except Exception as e:
        logger.error(f"Error extracting user message: {e}")
    return ""


def _create_blocked_response(message: str) -> genai_types.Content:
    """Create a blocked response Content object."""
    return genai_types.Content(
        role="model",
        parts=[genai_types.Part(text=message)]
    )


async def security_before_callback(callback_context, **kwargs) -> Optional[genai_types.Content]:
    """
    Pre-processing security guardrail.
    Called before the agent processes any request.

    Checks:
    1. Input validation (length, encoding)
    2. Prompt injection detection
    3. Malicious content detection
    4. PII detection & masking
    """
    user_message = _extract_user_message(callback_context)

    if not user_message:
        return None  # No user message to validate

    # --- Step 1 & 2 & 3: Full input validation ---
    is_valid, sanitized, error = validate_user_input(user_message)

    if not is_valid:
        logger.warning(f"🚨 Input blocked: {error}")

        # Store audit info in state
        state = callback_context.state
        state["temp:last_security_event"] = {
            "type": "input_blocked",
            "reason": error,
        }

        return _create_blocked_response(
            f"⚠️ I wasn't able to process that message. {error}\n\n"
            "Please try rephrasing your question. I'm here to help with your studies! 📚"
        )

    # --- Step 4: PII Detection ---
    masked_text, pii_matches = mask_pii(sanitized)

    if pii_matches:
        pii_summary = get_pii_summary(pii_matches)
        logger.info(f"🔍 PII detected and masked: {pii_summary['types']}")

        # Store PII event for audit
        state = callback_context.state
        state["temp:pii_detected"] = pii_summary
        state["temp:masked_input"] = masked_text

    return None  # Allow processing to continue


async def security_after_callback(callback_context, **kwargs) -> Optional[genai_types.Content]:
    """
    Post-processing security guardrail.
    Called after the agent produces its response.

    Checks:
    1. Output PII scanning (ensure no PII leakage)
    2. Audit logging
    """
    try:
        # Check for PII in the agent's response
        session = callback_context.session
        if session and session.events:
            last_event = session.events[-1]
            if last_event.content and last_event.content.role == "model" and last_event.content.parts:
                for part in last_event.content.parts:
                    if part.text:
                        masked_output, pii_matches = mask_pii(part.text)
                        if pii_matches:
                            logger.warning(
                                f"🚨 PII detected in agent output, masking: "
                                f"{[m.pii_type for m in pii_matches]}"
                            )
                            # Return masked version
                            return _create_blocked_response(masked_output)
    except Exception as e:
        logger.error(f"Error in after_agent_callback: {e}")

    return None  # Allow original response


async def document_security_check(text: str) -> tuple[bool, str, str]:
    """
    Security check for uploaded document content.
    Checks for prompt injection within documents.

    Returns:
        (is_safe, cleaned_text, warning_message)
    """
    is_valid, sanitized, error = validate_user_input(text, max_length=100000)

    if not is_valid:
        logger.warning(f"🚨 Document content blocked: {error}")
        return False, "", "This document contains content that could not be safely processed."

    # Mask any PII in document content
    masked, pii_matches = mask_pii(sanitized)
    if pii_matches:
        types = set(m.pii_type for m in pii_matches)
        logger.info(f"🔍 PII in document masked: {types}")
        return True, masked, f"Note: Some personal information ({', '.join(types)}) was detected and masked."

    return True, sanitized, ""
