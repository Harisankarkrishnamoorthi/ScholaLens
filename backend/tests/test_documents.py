from pathlib import Path

from tests.conftest import register_and_get_headers

VALID_PDF_BYTES = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
VALID_DOCX_BYTES = b"PK\x03\x04\x14\x00\x00\x00mock-docx-content"
VALID_TXT_BYTES = b"Lecture notes on normalization and functional dependencies."


def test_student_upload_list_and_delete_pdf_docx_txt(client):
    guest_headers = {"X-Guest-Session-Id": "student-session-alpha"}

    for filename, content, mime in [
        ("notes.pdf", VALID_PDF_BYTES, "application/pdf"),
        ("slides.docx", VALID_DOCX_BYTES, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        ("summary.txt", VALID_TXT_BYTES, "text/plain"),
    ]:
        upload = client.post(
            "/api/documents/upload",
            data={"mode": "student"},
            files={"file": (filename, content, mime)},
            headers=guest_headers,
        )
        assert upload.status_code == 201, upload.text
        doc = upload.json()
        assert doc["name"] == filename
        assert doc["status"] == "processing"  # AI extraction deferred to Member 3
        assert doc["summary"] is None

    listing = client.get("/api/documents?mode=student", headers=guest_headers)
    assert listing.status_code == 200
    assert len(listing.json()) == 3

    # Different guest session cannot see or delete alpha's documents.
    other_headers = {"X-Guest-Session-Id": "student-session-beta"}
    assert client.get("/api/documents?mode=student", headers=other_headers).json() == []
    first_id = listing.json()[0]["id"]
    assert client.delete(f"/api/documents/{first_id}", headers=other_headers).status_code == 403

    # Owner can delete cleanly.
    deleted = client.delete(f"/api/documents/{first_id}", headers=guest_headers)
    assert deleted.status_code == 200
    assert deleted.json()["deleted"] is True
    assert client.delete(f"/api/documents/{first_id}", headers=guest_headers).status_code == 404


def test_reject_invalid_file_types_and_fake_pdf(client):
    headers = {"X-Guest-Session-Id": "student-session-val"}

    exe = client.post(
        "/api/documents/upload",
        data={"mode": "student"},
        files={"file": ("malware.exe", b"MZ\x90\x00", "application/octet-stream")},
        headers=headers,
    )
    assert exe.status_code == 400

    fake_pdf = client.post(
        "/api/documents/upload",
        data={"mode": "student"},
        files={"file": ("fake.pdf", b"not actually a pdf", "application/pdf")},
        headers=headers,
    )
    assert fake_pdf.status_code == 400

    empty_txt = client.post(
        "/api/documents/upload",
        data={"mode": "student"},
        files={"file": ("empty.txt", b"", "text/plain")},
        headers=headers,
    )
    assert empty_txt.status_code == 400


def test_researcher_documents_require_auth_and_enforce_ownership(client, db_session):
    # Unauthenticated researcher upload/list rejected with 401.
    unauth = client.get("/api/documents?mode=researcher")
    assert unauth.status_code == 401

    headers_a, _ = register_and_get_headers(client, "alice@uni.edu")
    headers_b, _ = register_and_get_headers(client, "bob@uni.edu")

    upload = client.post(
        "/api/documents/upload",
        data={"mode": "researcher"},
        files={"file": ("paper.pdf", VALID_PDF_BYTES, "application/pdf")},
        headers=headers_a,
    )
    assert upload.status_code == 201
    doc_id = upload.json()["id"]

    # Bob cannot see or delete Alice's paper.
    assert client.get("/api/documents?mode=researcher", headers=headers_b).json() == []
    assert client.delete(f"/api/documents/{doc_id}", headers=headers_b).status_code == 403

    # Alice sees her paper and can delete it (including physical file).
    from app.models.document import Document

    storage_path = Path(db_session.get(Document, doc_id).storage_path)
    assert storage_path.exists()
    assert client.delete(f"/api/documents/{doc_id}", headers=headers_a).status_code == 200
    assert not storage_path.exists()
