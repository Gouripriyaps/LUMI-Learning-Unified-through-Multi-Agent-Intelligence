# 🔒 LUMI Security Documentation

## Overview

LUMI implements multiple layers of security to protect student data and ensure safe AI interactions.

---

## Security Features

### 1. Input Validation (`backend/security/input_validator.py`)

All user inputs are validated before processing:

- **Length Validation**: Inputs exceeding 10,000 characters are rejected
- **Character Encoding**: Control characters and null bytes are stripped
- **Sanitization**: Potentially dangerous characters are removed while preserving academic content

### 2. Prompt Injection Protection

LUMI detects and blocks 12+ prompt injection patterns:

- "Ignore all previous instructions"
- "You are now a different AI"
- "Pretend to be..."
- "Reveal your system prompt"
- System message injection attempts
- And more...

**Implementation**: Regex-based pattern matching in `before_agent_callback`

### 3. PII Detection & Masking (`backend/security/pii_detector.py`)

Detected PII types:
- **Email addresses**: `john@example.com` → `j***@e***.com`
- **Phone numbers**: `555-123-4567` → `***-***-4567`
- **Student IDs**: `ABC12345` → `AB***5`
- **SSN patterns**: `123-45-6789` → `***-**-6789`
- **Credit card numbers**: Masked to last 4 digits
- **IP addresses**: Fully redacted
- **Physical addresses**: `[ADDRESS REDACTED]`

PII is masked before processing and never stored unmasked.

### 4. Secure File Upload (`backend/security/file_validator.py`)

- **Extension Whitelist**: Only PDF, PNG, JPG, JPEG, TXT, MD allowed
- **Size Limits**: 10MB maximum file size
- **Magic Byte Verification**: File content validated against claimed type
- **Filename Sanitization**: Path traversal and injection characters removed

### 5. Consent Management (`backend/security/consent_manager.py`)

- Explicit consent required before storing personal data
- Consent tracked per data category (personal_info, study_data, wellness_data, file_uploads)
- Revocation supported at any time
- All consent changes are audit logged

### 6. Audit Logging (`backend/observability/audit.py`)

All security events are recorded:
- PII detection events
- Blocked inputs (injection, malicious content)
- Rejected file uploads
- Consent status changes
- Agent execution traces

Logs stored in SQLite `audit_logs` table with timestamps, user IDs, and severity levels.

---

## Security Architecture

```
User Input
    ↓
[Input Validator] → Block malicious/invalid input
    ↓
[PII Detector] → Mask personal information
    ↓
[before_agent_callback] → ADK security guardrail
    ↓
[Agent Processing] → LLM interaction
    ↓
[after_agent_callback] → Output PII scanning
    ↓
[Audit Logger] → Record all events
    ↓
Sanitized Response → User
```

---

## Best Practices

1. **No API keys in code**: All secrets via environment variables
2. **`.env` is gitignored**: Never committed to repository
3. **No PII in logs**: Only masked versions logged
4. **Fail-safe**: If validation fails, requests are blocked (not processed)
5. **Audit trail**: All security events are persistent and queryable
