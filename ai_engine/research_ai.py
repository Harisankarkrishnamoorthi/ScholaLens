"""
Researcher Mode AI utilities:
- Extractive / LLM-assisted metadata extraction (methodology, findings, limitations)
- Multi-paper comparison & literature survey table generation
- Potential research gap suggestions (strictly framed as *potential* gaps supported
  by uploaded text evidence, never proven discoveries)
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass

from ai_engine.llm_service import LLMService
from ai_engine.models import DocumentChunk
from ai_engine.prompts import (
    RESEARCH_COMPARE_PROMPT_TEMPLATE,
    RESEARCH_GAPS_PROMPT_TEMPLATE,
)
from ai_engine.student_ai import summarize_chunks


@dataclass
class ExtractedPaperMetadata:
    summary: str
    methodology: str
    findings: str
    limitations: str
    year: int | None
    authors: str | None


def _extract_by_keywords(
    chunks: list[DocumentChunk],
    keywords: tuple[str, ...],
    section_names: tuple[str, ...],
    fallback: str,
) -> str:
    matches: list[str] = []
    seen: set[str] = set()

    for chunk in chunks:
        sec_lower = (chunk.section or "").lower()
        section_hit = any(name in sec_lower for name in section_names)
        for sent in re.split(r"(?<=[.!?])\s+", chunk.text.replace("\n", " ")):
            s = sent.strip()
            if len(s) < 30 or s in seen:
                continue
            low = s.lower()
            if section_hit or any(kw in low for kw in keywords):
                seen.add(s)
                matches.append(f"{s} [{chunk.format_citation()}]")
                if len(matches) >= 2:
                    return " ".join(matches)

    if matches:
        return " ".join(matches)
    return fallback


def extract_paper_metadata(
    chunks: list[DocumentChunk],
    *,
    filename: str,
    llm_service: LLMService,
) -> ExtractedPaperMetadata:
    summary = summarize_chunks(chunks, llm_service=llm_service, max_sentences=3)
    full_head = " ".join(c.text for c in chunks[:2])

    year_match = re.search(r"\b(199\d|20[0-2]\d)\b", filename + " " + full_head[:600])
    year = int(year_match.group(1)) if year_match else None

    methodology = _extract_by_keywords(
        chunks,
        keywords=("method", "approach", "dataset", "trained", "evaluated", "architecture", "experiment"),
        section_names=("method", "experimental"),
        fallback="No explicit methodology statement detected in extracted text.",
    )
    findings = _extract_by_keywords(
        chunks,
        keywords=("result", "achiev", "improv", "outperform", "finding", "demonstrat", "accuracy", "f1"),
        section_names=("result", "finding", "conclusion"),
        fallback="No explicit findings statement detected in extracted text.",
    )
    limitations = _extract_by_keywords(
        chunks,
        keywords=("limit", "struggl", "constraint", "challenge", "future work", "cannot", "lack", "weak"),
        section_names=("limitation", "future work"),
        fallback="No explicit limitation statement detected in extracted text.",
    )

    return ExtractedPaperMetadata(
        summary=summary,
        methodology=methodology,
        findings=findings,
        limitations=limitations,
        year=year,
        authors=None,
    )


def _extract_json_object(raw: str) -> dict | None:
    match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
    if not match:
        return None
    try:
        parsed = json.loads(match.group(0))
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


def compare_papers(
    papers: list[dict],
    *,
    llm_service: LLMService,
) -> dict:
    """Build narrative comparison + literature survey rows from stored document metadata."""
    survey_rows = [
        {
            "documentId": p["id"],
            "title": p["name"].rsplit(".", 1)[0].replace("_", " "),
            "authors": p.get("authors") or "Not extracted",
            "year": p.get("year"),
            "methodology": p.get("methodology") or "No methodology extracted yet.",
            "datasetOrSample": p.get("venue") or "See source document",
            "keyFindings": p.get("findings") or "No key findings extracted yet.",
            "limitations": p.get("limitations") or "No limitations extracted yet.",
        }
        for p in papers
    ]

    if not papers:
        return {
            "methodologyComparison": "No papers selected. Upload and select at least one research paper.",
            "findingsComparison": "No papers selected for findings comparison.",
            "limitationsAnalysis": "No papers selected for limitations analysis.",
            "literatureSurvey": [],
        }

    context = "\n\n".join(
        f"Paper: {p['name']}\n"
        f"- Methodology: {p.get('methodology') or 'Not extracted'}\n"
        f"- Findings: {p.get('findings') or 'Not extracted'}\n"
        f"- Limitations: {p.get('limitations') or 'Not extracted'}"
        for p in papers
    )[:5500]

    raw_llm = llm_service.generate(
        system_prompt="You are a rigorous academic research synthesizer. Never invent facts.",
        user_prompt=RESEARCH_COMPARE_PROMPT_TEMPLATE.format(context=context),
    )
    if raw_llm:
        parsed = _extract_json_object(raw_llm)
        if parsed and all(
            k in parsed for k in ("methodologyComparison", "findingsComparison", "limitationsAnalysis")
        ):
            return {
                "methodologyComparison": str(parsed["methodologyComparison"]),
                "findingsComparison": str(parsed["findingsComparison"]),
                "limitationsAnalysis": str(parsed["limitationsAnalysis"]),
                "literatureSurvey": survey_rows,
            }

    # Extractive structured synthesis grounded strictly in each paper's extracted fields.
    method_lines = [f"• {p['name']}: {p.get('methodology') or 'Not extracted.'}" for p in papers]
    finding_lines = [f"• {p['name']}: {p.get('findings') or 'Not extracted.'}" for p in papers]
    limit_lines = [f"• {p['name']}: {p.get('limitations') or 'Not extracted.'}" for p in papers]

    return {
        "methodologyComparison": "\n".join(method_lines),
        "findingsComparison": "\n".join(finding_lines),
        "limitationsAnalysis": "\n".join(limit_lines),
        "literatureSurvey": survey_rows,
    }


def suggest_research_gaps(
    papers: list[dict],
    *,
    llm_service: LLMService,
) -> dict:
    """Identify *potential* research gaps grounded strictly in uploaded limitations."""
    if not papers:
        return {
            "summary": "Upload and select research papers to inspect potential evidence-backed gaps.",
            "gaps": [],
        }

    context = "\n\n".join(
        f"Paper: {p['name']}\n- Limitations: {p.get('limitations') or 'Not extracted'}\n"
        f"- Methodology: {p.get('methodology') or 'Not extracted'}"
        for p in papers
    )[:5500]

    raw_llm = llm_service.generate(
        system_prompt="Identify only potential research gaps strictly supported by uploaded evidence.",
        user_prompt=RESEARCH_GAPS_PROMPT_TEMPLATE.format(context=context),
    )
    if raw_llm:
        parsed = _extract_json_object(raw_llm)
        if parsed and isinstance(parsed.get("gaps"), list):
            return {
                "summary": str(
                    parsed.get("summary")
                    or "Potential gaps synthesized from the selected papers (verify independently)."
                ),
                "gaps": parsed["gaps"][:5],
            }

    gaps: list[dict] = []
    for idx, p in enumerate(papers, start=1):
        lim = p.get("limitations") or ""
        if not lim or "No explicit limitation" in lim:
            continue
        low = lim.lower()
        if any(k in low for k in ("dataset", "corpus", "language", "domain", "benchmark")):
            category = "Dataset"
        elif any(k in low for k in ("cost", "latency", "gpu", "evaluat", "metric")):
            category = "Evaluation"
        elif any(k in low for k in ("table", "equation", "model", "verif", "pars")):
            category = "Methodological"
        else:
            category = "Domain"

        gaps.append(
            {
                "id": f"gap-{idx}",
                "title": f"Potential {category} Gap Noted in {p['name'].rsplit('.', 1)[0].replace('_', ' ')}",
                "category": category,
                "evidence": lim,
                "opportunity": (
                    "Further investigation could test whether addressing this reported limitation "
                    "improves generalization across additional documents or domains."
                ),
                "severity": "medium",
            }
        )

    if not gaps:
        return {
            "summary": (
                "No explicit limitation statements were detected in the uploaded papers. "
                "Upload full-text papers containing Limitations or Future Work sections to "
                "surface potential evidence-backed gaps."
            ),
            "gaps": [],
        }

    return {
        "summary": (
            f"Identified {len(gaps)} potential research gap candidate(s) extracted directly from "
            "limitations stated in the selected papers. These are assistive suggestions, not "
            "proven discoveries."
        ),
        "gaps": gaps,
    }
