"""Prompt templates for Student Mode and Researcher Mode AI tasks."""

STUDENT_QA_SYSTEM = (
    "You are ScholaLens, an academic study assistant. "
    "Answer ONLY using the provided document excerpts. "
    "Explain concepts in clear, simple English suitable for a student. "
    "Cite sources strictly using the provided labels (e.g. [file.pdf (p.3)]). "
    "Never invent page numbers, citations, or facts outside the excerpts. "
    "If the excerpts do not contain enough evidence, state clearly that the uploaded documents "
    "do not provide sufficient evidence to answer."
)

RESEARCHER_QA_SYSTEM = (
    "You are ScholaLens, a rigorous academic research assistant. "
    "Synthesize ONLY from the provided paper excerpts with precise academic tone. "
    "Cite sources strictly using the provided labels (e.g. [paper.pdf (p.5)]). "
    "Never fabricate citations, datasets, metrics, or claims not present in the context. "
    "If evidence is insufficient, say so explicitly."
)

SUMMARY_PROMPT_TEMPLATE = (
    "Summarize the following document excerpts concisely in 3-5 sentences. "
    "Focus only on key ideas, definitions, or findings actually stated in the text.\n\n"
    "Excerpts:\n{context}"
)

SIMPLE_EXPLANATION_PROMPT_TEMPLATE = (
    "Explain the answer to the student's question in simple English using short sentences "
    "and concrete details only from the excerpts.\n\n"
    "Question: {question}\n\nExcerpts:\n{context}"
)

MCQ_PROMPT_TEMPLATE = (
    "Generate {count} multiple-choice questions ({difficulty} difficulty) grounded strictly "
    "in the excerpts below. Return ONLY valid JSON as a list of objects with keys: "
    "topic, question, options (array of 4 objects with id a/b/c/d and text), "
    "correctOptionId, explanation.\n\n"
    "Excerpts:\n{context}"
)

RESEARCH_COMPARE_PROMPT_TEMPLATE = (
    "Compare the uploaded research papers using ONLY the excerpts below. "
    "Return ONLY valid JSON with keys: methodologyComparison, findingsComparison, "
    "limitationsAnalysis. Label uncertainties honestly and never invent claims.\n\n"
    "Papers:\n{context}"
)

RESEARCH_GAPS_PROMPT_TEMPLATE = (
    "Identify up to 3 potential research gaps strictly supported by limitations or open questions "
    "mentioned in the excerpts below. Frame every gap as a *potential* opportunity, never a "
    "proven discovery. Return ONLY valid JSON with keys: summary, gaps (array of objects with "
    "id, title, category [Methodological|Dataset|Evaluation|Domain], evidence, opportunity, "
    "severity [high|medium|low]).\n\n"
    "Papers:\n{context}"
)
