from io import BytesIO
from pathlib import Path

from docx import Document as DocxDocument

from tests.conftest import register_and_get_headers

VALID_TXT_BYTES = (
    b"Normalization in relational databases reduces redundancy and prevents update anomalies. "
    b"Third normal form removes transitive dependencies between non-key attributes."
)


def _make_docx_bytes(text: str) -> bytes:
    doc = DocxDocument()
    doc.add_heading("CPU Scheduling", level=1)
    doc.add_paragraph(text)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _make_pdf_bytes(text: str) -> bytes:
    # Minimal valid single-page PDF with real extractable text.
    stream = f"BT /F1 12 Tf 50 720 Td ({text}) Tj ET".encode("latin-1")
    objects = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >> endobj\n",
        f"4 0 obj << /Length {len(stream)} >> stream\n".encode("ascii") + stream + b"\nendstream endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        f"trailer << /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(out)


def test_student_upload_list_and_delete_pdf_docx_txt(client):
    guest_headers = {"X-Guest-Session-Id": "student-session-alpha"}

    pdf_bytes = _make_pdf_bytes("Backpropagation uses the chain rule to compute gradients across neural network layers.")
    docx_bytes = _make_docx_bytes(
        "Round Robin scheduling assigns fixed time quanta so interactive processes remain responsive."
    )

    for filename, content, mime in [
        ("notes.pdf", pdf_bytes, "application/pdf"),
        ("slides.docx", docx_bytes, "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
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
        assert doc["status"] == "indexed"
        assert doc["summary"]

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
    unauth = client.get("/api/documents?mode=researcher")
    assert unauth.status_code == 401

    headers_a, _ = register_and_get_headers(client, "alice@uni.edu")
    headers_b, _ = register_and_get_headers(client, "bob@uni.edu")

    paper_bytes = _make_pdf_bytes(
        "Methodology: We evaluated hybrid retrieval across academic benchmarks. "
        "Results show improved citation precision. Limitation: high GPU inference cost."
    )
    upload = client.post(
        "/api/documents/upload",
        data={"mode": "researcher"},
        files={"file": ("paper.pdf", paper_bytes, "application/pdf")},
        headers=headers_a,
    )
    assert upload.status_code == 201
    doc = upload.json()
    assert doc["status"] == "indexed"
    assert doc["methodology"]
    assert doc["findings"]
    assert doc["limitations"]
    doc_id = doc["id"]

    # Bob cannot see or delete Alice's paper.
    assert client.get("/api/documents?mode=researcher", headers=headers_b).json() == []
    assert client.delete(f"/api/documents/{doc_id}", headers=headers_b).status_code == 403

    from app.models.document import Document

    storage_path = Path(db_session.get(Document, doc_id).storage_path)
    assert storage_path.exists()
    assert client.delete(f"/api/documents/{doc_id}", headers=headers_a).status_code == 200
    assert not storage_path.exists()
