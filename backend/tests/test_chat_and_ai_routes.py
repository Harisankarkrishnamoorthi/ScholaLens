from tests.conftest import register_and_get_headers

STUDY_DOC = (
    b"Backpropagation computes gradients of the loss function using the chain rule of calculus. "
    b"Gradient descent updates neural network weights iteratively to minimize prediction error. "
    b"Activation functions like ReLU help prevent vanishing gradients during deep network training. "
    b"Database normalization decomposes relations into first normal form, second normal form, "
    b"and third normal form to remove transitive dependencies and prevent update anomalies."
)

PAPER_1 = (
    b"Title: Hybrid Retrieval Survey 2025. "
    b"Methodology: Systematic evaluation of sparse BM25 and dense vector retrieval across 94 papers. "
    b"Results: Hybrid retrieval improved citation precision by 14 percent on multi-hop questions. "
    b"Limitations: Limited evaluation on scientific PDFs containing tables and mathematical equations."
)

PAPER_2 = (
    b"Title: Citation Verification 2024. "
    b"Methodology: Fine-tuned natural language inference verifier evaluated on 4200 claim pairs. "
    b"Results: Achieved 0.87 F1 and reduced hallucinated citations substantially. "
    b"Limitations: Struggles with numerical dataset comparisons across multiple academic papers."
)


def test_student_rag_chat_citations_and_insufficient_evidence(client):
    guest_headers = {"X-Guest-Session-Id": "chat-guest-rag"}
    upload = client.post(
        "/api/documents/upload",
        data={"mode": "student"},
        files={"file": ("neural_notes.txt", STUDY_DOC, "text/plain")},
        headers=guest_headers,
    )
    assert upload.status_code == 201
    doc_id = upload.json()["id"]

    # Grounded query returns real citation pointing to neural_notes.txt.
    chat = client.post(
        "/api/chat",
        json={
            "sessionId": "sess-rag-1",
            "mode": "student",
            "message": "How does backpropagation compute gradients?",
            "documentIds": [doc_id],
        },
        headers=guest_headers,
    )
    assert chat.status_code == 200, chat.text
    body = chat.json()
    assert body["isMock"] is False
    assert "chain rule" in body["reply"]["content"].lower()
    assert body["reply"]["citations"] == ["neural_notes.txt"]

    # Unrelated query honestly reports insufficient evidence with zero fabricated citations.
    unrelated = client.post(
        "/api/chat",
        json={
            "sessionId": "sess-rag-1",
            "mode": "student",
            "message": "What is the recipe for chocolate sourdough croissants in Paris?",
            "documentIds": [doc_id],
        },
        headers=guest_headers,
    )
    assert unrelated.status_code == 200
    ub = unrelated.json()
    assert "do not contain sufficient evidence" in ub["reply"]["content"].lower()
    assert ub["reply"]["citations"] is None

    # History contains 2 user messages + 2 assistant messages.
    msgs = client.get("/api/chat/sessions/sess-rag-1/messages", headers=guest_headers)
    assert msgs.status_code == 200
    assert len(msgs.json()) == 4


def test_student_quiz_generate_and_submit_end_to_end(client):
    guest_headers = {"X-Guest-Session-Id": "quiz-guest-rag"}
    upload = client.post(
        "/api/documents/upload",
        data={"mode": "student"},
        files={"file": ("study_guide.txt", STUDY_DOC, "text/plain")},
        headers=guest_headers,
    )
    assert upload.status_code == 201
    doc_id = upload.json()["id"]

    gen = client.post(
        "/api/student/quizzes/generate",
        json={"documentIds": [doc_id], "difficulty": "intermediate", "questionCount": 3},
        headers=guest_headers,
    )
    assert gen.status_code == 200, gen.text
    quiz = gen.json()
    assert quiz["isMock"] is False
    assert len(quiz["questions"]) >= 1

    answers = {q["id"]: q["correctOptionId"] for q in quiz["questions"]}
    submit = client.post(
        "/api/student/quizzes/submit",
        json={"quizId": quiz["quizId"], "answers": answers},
        headers=guest_headers,
    )
    assert submit.status_code == 200
    result = submit.json()
    assert result["score"] == len(quiz["questions"])
    assert result["percentage"] == 100
    assert result["weakTopics"] == []


def test_researcher_compare_and_gaps_end_to_end(client):
    assert client.get("/api/chat/sessions?mode=researcher").status_code == 401
    assert client.post("/api/research/compare", json={"documentIds": []}).status_code == 401
    assert client.post("/api/research/gaps", json={"documentIds": []}).status_code == 401

    headers, _ = register_and_get_headers(client, "researcher@uni.edu")
    d1 = client.post(
        "/api/documents/upload",
        data={"mode": "researcher"},
        files={"file": ("hybrid_retrieval_2025.txt", PAPER_1, "text/plain")},
        headers=headers,
    ).json()
    d2 = client.post(
        "/api/documents/upload",
        data={"mode": "researcher"},
        files={"file": ("citation_verification_2024.txt", PAPER_2, "text/plain")},
        headers=headers,
    ).json()

    comp = client.post(
        "/api/research/compare",
        json={"documentIds": [d1["id"], d2["id"]]},
        headers=headers,
    )
    assert comp.status_code == 200, comp.text
    cb = comp.json()
    assert cb["isMock"] is False
    assert len(cb["literatureSurvey"]) == 2
    assert "BM25" in cb["methodologyComparison"] or "inference" in cb["methodologyComparison"]

    gaps = client.post(
        "/api/research/gaps",
        json={"documentIds": [d1["id"], d2["id"]]},
        headers=headers,
    )
    assert gaps.status_code == 200, gaps.text
    gb = gaps.json()
    assert gb["isMock"] is False
    assert len(gb["gaps"]) >= 1
    assert "potential" in gb["summary"].lower()
