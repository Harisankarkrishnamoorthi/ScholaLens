"""
Student Mode AI utilities:
- Document summarization (LLM with extractive fallback)
- Simple English explanations (via RAG pipeline)
- MCQ generation (LLM JSON output with honest extractive cloze fallback)
- Rule-based personalized revision suggestions (no black-box ML)
"""
from __future__ import annotations

import json
import re
from uuid import uuid4

from ai_engine.llm_service import LLMService
from ai_engine.models import DocumentChunk
from ai_engine.prompts import MCQ_PROMPT_TEMPLATE, SUMMARY_PROMPT_TEMPLATE


def _split_sentences(text: str) -> list[str]:
    return [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+", text.replace("\n", " "))
        if len(s.strip()) >= 35
    ]


def summarize_chunks(
    chunks: list[DocumentChunk],
    *,
    llm_service: LLMService,
    max_sentences: int = 4,
) -> str:
    if not chunks:
        return "No extractable text was found in this document."

    context = "\n\n".join(c.text for c in chunks[:6])[:4500]
    generated = llm_service.generate(
        system_prompt="You are an academic assistant creating concise, factual summaries.",
        user_prompt=SUMMARY_PROMPT_TEMPLATE.format(context=context),
    )
    if generated:
        return generated

    # Extractive summary: pick top distinct informative sentences.
    sentences: list[str] = []
    seen: set[str] = set()
    for chunk in chunks:
        for sent in _split_sentences(chunk.text):
            key = sent.lower()[:80]
            if key not in seen:
                seen.add(key)
                sentences.append(sent)
            if len(sentences) >= max_sentences:
                break
        if len(sentences) >= max_sentences:
            break

    if not sentences:
        return chunks[0].text[:400].strip()
    return " ".join(sentences)


def _extract_json_array(raw: str) -> list[dict] | None:
    match = re.search(r"\[.*\]", raw, flags=re.DOTALL)
    if not match:
        return None
    try:
        parsed = json.loads(match.group(0))
        return parsed if isinstance(parsed, list) else None
    except json.JSONDecodeError:
        return None


def _build_extractive_mcqs(
    chunks: list[DocumentChunk],
    *,
    question_count: int,
) -> list[dict]:
    """Generate grounded fill-in/concept MCQs strictly from extracted document terms."""
    candidates: list[tuple[str, str, str, str]] = []
    term_pool: list[str] = []

    for chunk in chunks:
        topic = chunk.section or chunk.filename.rsplit(".", 1)[0].replace("_", " ")
        for sent in _split_sentences(chunk.text):
            if len(sent) > 220:
                continue
            words = re.findall(r"\b[A-Za-z][A-Za-z0-9-]{4,}\b", sent)
            stop = {
                "which", "their", "there", "these", "those", "about", "using",
                "based", "through", "between", "because", "however", "within",
                "while", "where", "other", "first", "second", "third", "could",
                "would", "should", "during", "after", "before", "under", "across",
            }
            keywords = [w for w in words if w.lower() not in stop]
            if not keywords:
                continue
            answer_term = max(keywords, key=len)
            term_pool.extend(keywords)
            blanked = re.sub(rf"\b{re.escape(answer_term)}\b", "______", sent, count=1)
            if blanked != sent:
                candidates.append((topic, blanked, answer_term, chunk.format_citation()))

    unique_terms: list[str] = []
    for t in term_pool:
        if t.lower() not in {u.lower() for u in unique_terms}:
            unique_terms.append(t)

    questions: list[dict] = []
    used_answers: set[str] = set()
    for topic, blanked, answer_term, citation in candidates:
        if answer_term.lower() in used_answers:
            continue
        distractors = [t for t in unique_terms if t.lower() != answer_term.lower()]
        if len(distractors) < 3:
            continue
        used_answers.add(answer_term.lower())
        choices = [answer_term] + distractors[:3]
        # Rotate deterministically so the correct option isn't always "a".
        shift = len(questions) % 4
        choices = choices[shift:] + choices[:shift]
        option_ids = ["a", "b", "c", "d"]
        options = [{"id": oid, "text": text} for oid, text in zip(option_ids, choices)]
        correct_id = next(opt["id"] for opt in options if opt["text"] == answer_term)

        questions.append(
            {
                "id": f"q-{uuid4().hex[:8]}",
                "topic": topic[:120],
                "question": f"According to {citation}, complete the statement: \"{blanked}\"",
                "options": options,
                "correctOptionId": correct_id,
                "explanation": f"The exact term from {citation} is '{answer_term}'.",
            }
        )
        if len(questions) >= question_count:
            break

    return questions


def generate_mcqs(
    chunks: list[DocumentChunk],
    *,
    difficulty: str,
    question_count: int,
    llm_service: LLMService,
) -> tuple[list[dict], bool]:
    """Return (questions, used_llm). Raises ValueError if insufficient text exists."""
    if not chunks:
        raise ValueError("No processed document chunks are available to generate a quiz.")

    context = "\n\n".join(f"[{c.format_citation()}] {c.text}" for c in chunks[:8])[:5000]
    raw = llm_service.generate(
        system_prompt="You generate accurate academic MCQs strictly from the provided text.",
        user_prompt=MCQ_PROMPT_TEMPLATE.format(
            count=question_count,
            difficulty=difficulty,
            context=context,
        ),
        temperature=0.3,
    )
    if raw:
        parsed = _extract_json_array(raw)
        if parsed:
            cleaned: list[dict] = []
            for item in parsed[:question_count]:
                if not isinstance(item, dict):
                    continue
                opts = item.get("options") or []
                if len(opts) < 2 or not item.get("question") or not item.get("correctOptionId"):
                    continue
                cleaned.append(
                    {
                        "id": f"q-{uuid4().hex[:8]}",
                        "topic": str(item.get("topic") or "General"),
                        "question": str(item["question"]),
                        "options": [
                            {"id": str(o["id"]), "text": str(o["text"])}
                            for o in opts
                            if "id" in o and "text" in o
                        ],
                        "correctOptionId": str(item["correctOptionId"]),
                        "explanation": str(item.get("explanation") or ""),
                    }
                )
            if cleaned:
                return cleaned, True

    extractive_questions = _build_extractive_mcqs(chunks, question_count=question_count)
    if not extractive_questions:
        raise ValueError(
            "Uploaded documents do not contain enough distinct terminology to build MCQs."
        )
    return extractive_questions, False


def build_revision_suggestions(
    *,
    percentage: int,
    weak_topics: list[str],
) -> list[dict]:
    """Transparent rule-based revision recommendations based on quiz performance."""
    suggestions: list[dict] = []
    for topic in weak_topics:
        suggestions.append(
            {
                "topic": topic,
                "priority": "high" if percentage < 60 else "medium",
                "estimatedMinutes": 20 if percentage < 60 else 12,
                "action": f"Re-read the source section on '{topic}' and summarize key definitions in your own words.",
                "reason": "Missed in the latest quiz submission.",
            }
        )

    if not suggestions:
        suggestions.append(
            {
                "topic": "Cumulative Review",
                "priority": "low",
                "estimatedMinutes": 10,
                "action": "Try a higher-difficulty quiz or practice explaining key ideas without notes.",
                "reason": "100% score achieved on the latest quiz.",
            }
        )
    return suggestions
