"""
LUMI MCP Server: Document Processing
Provides PDF parsing, text extraction, and study material processing.
Runs as a standalone FastMCP server.
"""

import os
import re
import logging
from pathlib import Path
from fastmcp import FastMCP

mcp = FastMCP("LUMI-Document-Server")
logger = logging.getLogger("lumi.mcp.document")


@mcp.tool()
def parse_pdf(file_path: str) -> dict:
    """
    Extract text content from a PDF file.

    Args:
        file_path: Absolute path to the PDF file

    Returns:
        Extracted text content with metadata.
    """
    if not os.path.exists(file_path):
        return {"error": f"File not found: {file_path}"}

    if not file_path.lower().endswith(".pdf"):
        return {"error": "File must be a PDF"}

    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(file_path)
        pages = []
        full_text = []

        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            pages.append({
                "page_number": i + 1,
                "text": text.strip(),
                "char_count": len(text),
            })
            full_text.append(text)

        combined_text = "\n\n".join(full_text)

        return {
            "status": "success",
            "filename": Path(file_path).name,
            "total_pages": len(reader.pages),
            "total_characters": len(combined_text),
            "text": combined_text[:10000],  # Limit for safety
            "pages": pages[:5],  # First 5 pages detail
            "truncated": len(combined_text) > 10000,
        }

    except ImportError:
        return {"error": "PyPDF2 not installed. Install with: pip install PyPDF2"}
    except Exception as e:
        return {"error": f"Failed to parse PDF: {str(e)}"}


@mcp.tool()
def extract_key_concepts(text: str, max_concepts: int = 20) -> dict:
    """
    Extract key concepts, terms, and definitions from study material text.

    Args:
        text: The study material text to analyze
        max_concepts: Maximum number of key concepts to extract

    Returns:
        List of extracted key concepts.
    """
    if not text or len(text.strip()) < 10:
        return {"error": "Text is too short to extract concepts from."}

    # Simple keyword extraction based on patterns
    concepts = []

    # Look for definition patterns
    definition_patterns = [
        r"(?:^|\.\s+)([A-Z][^.]{5,60})\s+(?:is|are|refers to|means|defined as)\s+([^.]+\.)",
        r"\"([^\"]{3,50})\"\s*[-:]\s*([^.]+\.)",
        r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s*[-:]\s*([^.]+\.)",
    ]

    for pattern in definition_patterns:
        matches = re.findall(pattern, text[:5000], re.MULTILINE)
        for match in matches[:max_concepts]:
            if isinstance(match, tuple) and len(match) >= 2:
                concepts.append({
                    "term": match[0].strip(),
                    "definition": match[1].strip(),
                })

    # Extract capitalized terms (likely important concepts)
    cap_terms = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)\b', text[:5000])
    unique_terms = list(set(cap_terms))[:max_concepts]

    return {
        "total_concepts": len(concepts),
        "definitions": concepts[:max_concepts],
        "key_terms": unique_terms,
        "text_length": len(text),
    }


@mcp.tool()
def extract_text_from_file(file_path: str) -> dict:
    """
    Extract text from a text file (.txt, .md).

    Args:
        file_path: Path to the text file

    Returns:
        File content with metadata.
    """
    if not os.path.exists(file_path):
        return {"error": f"File not found: {file_path}"}

    ext = Path(file_path).suffix.lower()
    if ext not in [".txt", ".md"]:
        return {"error": f"Unsupported file type: {ext}. Supported: .txt, .md"}

    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        return {
            "status": "success",
            "filename": Path(file_path).name,
            "file_type": ext,
            "total_characters": len(content),
            "total_lines": content.count("\n") + 1,
            "text": content[:10000],
            "truncated": len(content) > 10000,
        }

    except Exception as e:
        return {"error": f"Failed to read file: {str(e)}"}


@mcp.tool()
def chunk_text_for_processing(text: str, chunk_size: int = 2000, overlap: int = 200) -> dict:
    """
    Split long text into manageable chunks for processing.

    Args:
        text: The text to chunk
        chunk_size: Maximum characters per chunk
        overlap: Number of overlapping characters between chunks

    Returns:
        List of text chunks.
    """
    if not text:
        return {"error": "No text provided"}

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Try to break at sentence boundary
        if end < len(text):
            last_period = text.rfind(".", start, end)
            if last_period > start + chunk_size // 2:
                end = last_period + 1

        chunk = text[start:end].strip()
        if chunk:
            chunks.append({
                "chunk_id": len(chunks) + 1,
                "text": chunk,
                "start_char": start,
                "end_char": end,
                "char_count": len(chunk),
            })

        start = end - overlap if end < len(text) else len(text)

    return {
        "total_chunks": len(chunks),
        "chunk_size": chunk_size,
        "overlap": overlap,
        "total_characters": len(text),
        "chunks": chunks,
    }


if __name__ == "__main__":
    mcp.run()
