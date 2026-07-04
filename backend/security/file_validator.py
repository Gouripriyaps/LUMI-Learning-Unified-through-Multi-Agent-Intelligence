"""
LUMI File Validator
Validates uploaded files for security (type, size, content).
"""

import os
import logging
from pathlib import Path
from typing import Tuple

logger = logging.getLogger("lumi.security.file")

# Magic bytes for file type verification
MAGIC_BYTES = {
    "pdf": [b"%PDF"],
    "png": [b"\x89PNG"],
    "jpg": [b"\xff\xd8\xff"],
    "jpeg": [b"\xff\xd8\xff"],
    "txt": [],  # No magic bytes for text
    "md": [],   # No magic bytes for markdown
}

# MIME type mapping
MIME_TYPES = {
    "pdf": "application/pdf",
    "png": "image/png",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "txt": "text/plain",
    "md": "text/markdown",
}


def validate_file_extension(
    filename: str,
    allowed_extensions: set[str]
) -> Tuple[bool, str]:
    """
    Check if file extension is in the allowed list.

    Returns:
        (is_valid, message)
    """
    if not filename:
        return False, "Filename cannot be empty."

    ext = Path(filename).suffix.lower().lstrip(".")
    if not ext:
        return False, "File has no extension."

    if ext not in allowed_extensions:
        return False, f"File type '.{ext}' is not allowed. Allowed: {', '.join(sorted(allowed_extensions))}"

    return True, ext


def validate_file_size(
    file_size: int,
    max_size_bytes: int
) -> Tuple[bool, str]:
    """
    Check if file size is within limits.

    Returns:
        (is_valid, message)
    """
    if file_size <= 0:
        return False, "File is empty."

    max_mb = max_size_bytes / (1024 * 1024)
    if file_size > max_size_bytes:
        actual_mb = file_size / (1024 * 1024)
        return False, f"File size ({actual_mb:.1f}MB) exceeds maximum ({max_mb:.0f}MB)."

    return True, "OK"


def validate_magic_bytes(
    file_content: bytes,
    expected_extension: str
) -> Tuple[bool, str]:
    """
    Verify file content matches its claimed type via magic bytes.

    Returns:
        (is_valid, message)
    """
    expected_magic = MAGIC_BYTES.get(expected_extension.lower(), [])

    # Text files and markdown don't have magic bytes
    if not expected_magic:
        return True, "OK"

    for magic in expected_magic:
        if file_content[:len(magic)] == magic:
            return True, "OK"

    return False, f"File content does not match its claimed type '.{expected_extension}'."


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal and injection.
    """
    # Remove path components
    name = Path(filename).name

    # Remove potentially dangerous characters
    import re
    name = re.sub(r'[^\w\s\-.]', '_', name)

    # Prevent hidden files
    name = name.lstrip(".")

    # Limit length
    if len(name) > 200:
        ext = Path(name).suffix
        name = name[:200 - len(ext)] + ext

    return name or "unnamed_file"


def validate_uploaded_file(
    filename: str,
    file_content: bytes,
    allowed_extensions: set[str],
    max_size_bytes: int,
) -> Tuple[bool, str, str]:
    """
    Complete file validation pipeline.

    Returns:
        (is_valid, sanitized_filename, error_message)
    """
    # Extension check
    valid, result = validate_file_extension(filename, allowed_extensions)
    if not valid:
        logger.warning(f"🚫 File rejected (extension): {filename} - {result}")
        return False, "", result
    extension = result

    # Size check
    valid, msg = validate_file_size(len(file_content), max_size_bytes)
    if not valid:
        logger.warning(f"🚫 File rejected (size): {filename} - {msg}")
        return False, "", msg

    # Magic bytes check
    valid, msg = validate_magic_bytes(file_content, extension)
    if not valid:
        logger.warning(f"🚫 File rejected (magic bytes): {filename} - {msg}")
        return False, "", msg

    # Sanitize filename
    safe_name = sanitize_filename(filename)

    logger.info(f"✅ File validated: {safe_name} ({len(file_content)} bytes)")
    return True, safe_name, ""
