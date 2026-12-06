from tests.conftest import make_pdf


def test_upload_lists_and_deletes(client, auth, upload):
    r = upload(["Python is a programming language used for backend work.", "FastAPI builds APIs."])
    assert r.status_code == 201
    body = r.json()
    assert body["filename"] == "doc.pdf" and body["page_count"] == 2 and body["chunk_count"] >= 2

    assert len(client.get("/documents", headers=auth).json()) == 1
    assert client.delete(f"/documents/{body['id']}", headers=auth).status_code == 204
    assert client.get("/documents", headers=auth).json() == []


def test_rejects_non_pdf_extension(client, auth):
    r = client.post("/documents", files={"file": ("notes.txt", b"hello", "text/plain")}, headers=auth)
    assert r.status_code == 400


def test_rejects_fake_pdf(client, auth):
    r = client.post("/documents", files={"file": ("fake.pdf", b"not really a pdf", "application/pdf")}, headers=auth)
    assert r.status_code == 400


def test_rejects_corrupt_pdf(client, auth):
    r = client.post("/documents", files={"file": ("bad.pdf", b"%PDF-1.4 corrupt data", "application/pdf")}, headers=auth)
    assert r.status_code == 400


def test_rejects_pdf_without_text(client, auth):
    from reportlab.pdfgen import canvas
    import io

    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.showPage()
    c.save()
    r = client.post("/documents", files={"file": ("blank.pdf", buf.getvalue(), "application/pdf")}, headers=auth)
    assert r.status_code == 400
    assert "No readable text" in r.json()["detail"]


def test_documents_are_private_per_user(client, auth, upload):
    doc = upload(["Secret content about project phoenix."]).json()
    other = {"email": "other@example.com", "password": "password123"}
    client.post("/auth/register", json=other)
    token = client.post("/auth/login", json=other).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/documents", headers=headers).json() == []
    assert client.delete(f"/documents/{doc['id']}", headers=headers).status_code == 404
