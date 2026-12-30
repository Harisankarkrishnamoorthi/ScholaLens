from app.models.quiz import Quiz, QuizQuestion
from tests.conftest import register_and_get_headers


def test_chat_persists_user_message_and_returns_501_for_ai(client):
    guest_headers = {"X-Guest-Session-Id": "chat-guest-1"}
    resp = client.post(
        "/api/chat",
        json={
            "sessionId": "sess-test-1",
            "mode": "student",
            "message": "Summarize my notes on neural networks",
            "documentIds": [],
        },
        headers=guest_headers,
    )
    assert resp.status_code == 501
    assert "Member 3" in resp.json()["detail"]

    sessions = client.get("/api/chat/sessions?mode=student", headers=guest_headers)
    assert sessions.status_code == 200
    assert len(sessions.json()) == 1
    assert sessions.json()[0]["id"] == "sess-test-1"

    msgs = client.get("/api/chat/sessions/sess-test-1/messages", headers=guest_headers)
    assert msgs.status_code == 200
    assert len(msgs.json()) == 1
    assert msgs.json()[0]["role"] == "user"


def test_researcher_chat_and_analysis_require_auth_and_return_501(client):
    assert client.get("/api/chat/sessions?mode=researcher").status_code == 401
    assert client.post("/api/research/compare", json={"documentIds": []}).status_code == 401
    assert client.post("/api/research/gaps", json={"documentIds": []}).status_code == 401

    headers, _ = register_and_get_headers(client, "researcher@uni.edu")
    assert client.post("/api/research/compare", json={"documentIds": []}, headers=headers).status_code == 501
    assert client.post("/api/research/gaps", json={"documentIds": []}, headers=headers).status_code == 501


def test_quiz_generate_returns_501_and_submit_grades_real_db_quiz(client, db_session):
    guest_headers = {"X-Guest-Session-Id": "quiz-guest-1"}

    gen = client.post(
        "/api/student/quizzes/generate",
        json={"documentIds": [], "difficulty": "intermediate", "questionCount": 4},
        headers=guest_headers,
    )
    assert gen.status_code == 501

    missing = client.post(
        "/api/student/quizzes/submit",
        json={"quizId": "quiz-does-not-exist", "answers": {}},
        headers=guest_headers,
    )
    assert missing.status_code == 404

    # Seed a persisted quiz directly to verify real DB grading logic.
    quiz = Quiz(
        id="quiz-seeded-1",
        title="DB Grading Test Quiz",
        difficulty="intermediate",
        document_ids=[],
        guest_session_id="quiz-guest-1",
    )
    q1 = QuizQuestion(
        id="qq-1",
        quiz_id=quiz.id,
        topic="Databases",
        question="3NF removes which dependency?",
        options=[{"id": "a", "text": "Transitive"}, {"id": "b", "text": "Primary"}],
        correct_option_id="a",
        explanation="3NF eliminates transitive dependencies.",
        order_index=0,
    )
    q2 = QuizQuestion(
        id="qq-2",
        quiz_id=quiz.id,
        topic="OS",
        question="Which algorithm can starve long jobs?",
        options=[{"id": "a", "text": "RR"}, {"id": "b", "text": "SJF"}],
        correct_option_id="b",
        explanation="SJF prioritizes short jobs continuously.",
        order_index=1,
    )
    db_session.add_all([quiz, q1, q2])
    db_session.commit()

    submit = client.post(
        "/api/student/quizzes/submit",
        json={"quizId": "quiz-seeded-1", "answers": {"qq-1": "a", "qq-2": "a"}},
        headers=guest_headers,
    )
    assert submit.status_code == 200
    result = submit.json()
    assert result["score"] == 1
    assert result["total"] == 2
    assert result["percentage"] == 50
    assert result["weakTopics"] == ["OS"]
    assert result["isMock"] is False
