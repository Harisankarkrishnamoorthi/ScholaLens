import re


def clean_text(raw_text: str) -> str:
    """Normalize extracted academic text while keeping paragraph structure."""
    if not raw_text:
        return ""

    # Normalize line endings and remove non-printable control chars (except newline/tab).
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)

    # Re-join words split across PDF line breaks (e.g., "trans-\nformer" -> "transformer").
    text = re.sub(r"([A-Za-z])-\n([A-Za-z])", r"\1\2", text)

    # Collapse repeated spaces/tabs inside lines and limit excessive blank lines.
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def detect_section_heading(text: str) -> str | None:
    """Best-effort academic section detection from short heading-like lines."""
    known_sections = (
        "abstract",
        "introduction",
        "background",
        "related work",
        "literature review",
        "methodology",
        "methods",
        "materials and methods",
        "experimental setup",
        "experiments",
        "results",
        "findings",
        "discussion",
        "limitations",
        "future work",
        "conclusion",
        "conclusions",
        "references",
    )
    for line in text.split("\n")[:4]:
        candidate = re.sub(r"^\d+(\.\d+)*\.?\s*", "", line.strip()).lower().rstrip(":")
        if candidate in known_sections:
            return candidate.title()
    return None
