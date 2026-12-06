from app.rag.prompts import NOT_FOUND


def _chat(client, auth, doc_ids):
    return client.post("/chats", json={"document_ids": doc_ids}, headers=auth).json()


def test_answer_has_page_citations(client, auth, upload):
    doc = upload(
        ["Introduction page about the company history.", "The refund policy allows returns within thirty days of purchase."],
        name="policy.pdf",
    ).json()
    chat = _chat(client, auth, [doc["id"]])

    r = client.post(f"/chats/{chat['id']}/ask", json={"question": "What is the refund policy for returns?"}, headers=auth)
    assert r.status_code == 200
    msg = r.json()
    assert msg["role"] == "assistant" and msg["sources"]
    top = msg["sources"][0]
    assert top["filename"] == "policy.pdf" and top["page"] == 2
    assert "refund" in top["snippet"].lower()


def test_not_found_answer_returns_no_sources(client, auth, upload, llm):
    doc = upload(["Notes about gardening and tomato plants."]).json()
    chat = _chat(client, auth, [doc["id"]])
    llm.answer = NOT_FOUND
    msg = client.post(f"/chats/{chat['id']}/ask", json={"question": "What is ML?"}, headers=auth).json()
    assert NOT_FOUND in msg["content"] and msg["sources"] == []


def test_answer_prompt_is_grounded_with_general_knowledge_label(client, auth, upload, llm):
    doc = upload(["Some content about databases."]).json()
    chat = _chat(client, auth, [doc["id"]])
    client.post(f"/chats/{chat['id']}/ask", json={"question": "What is a database?"}, headers=auth)
    system, user = llm.calls[-1][0]["content"], llm.calls[-1][1]["content"]
    assert "Never invent facts" in system
    assert "I couldn't find that in the provided PDFs." in system
    assert "General knowledge" in system
    assert "CONTEXT:" in user and "page 1" in user


def test_multi_pdf_retrieves_from_the_right_document(client, auth, upload):
    a = upload(["Cooking pasta requires boiling water and salt for ten minutes."], name="cooking.pdf").json()
    b = upload(["Kubernetes schedules containers across a cluster of worker nodes."], name="devops.pdf").json()
    chat = _chat(client, auth, [a["id"], b["id"]])
    msg = client.post(f"/chats/{chat['id']}/ask", json={"question": "How does Kubernetes schedule containers?"}, headers=auth).json()
    assert msg["sources"][0]["filename"] == "devops.pdf"


def test_followup_is_rewritten_using_history(client, auth, upload, llm):
    doc = upload(["The internship lasted two months and used Scikit-learn."]).json()
    chat = _chat(client, auth, [doc["id"]])
    client.post(f"/chats/{chat['id']}/ask", json={"question": "Tell me about the internship"}, headers=auth)
    llm.calls.clear()
    client.post(f"/chats/{chat['id']}/ask", json={"question": "how long was it?"}, headers=auth)
    assert "standalone question" in llm.calls[0][0]["content"]  # condense step ran
    assert "Tell me about the internship" in llm.calls[0][1]["content"]  # history was passed


def test_history_is_saved_and_title_set(client, auth, upload):
    doc = upload(["Some text about networking and TCP."]).json()
    chat = _chat(client, auth, [doc["id"]])
    client.post(f"/chats/{chat['id']}/ask", json={"question": "What is TCP?"}, headers=auth)
    detail = client.get(f"/chats/{chat['id']}", headers=auth).json()
    assert [m["role"] for m in detail["messages"]] == ["user", "assistant"]
    assert detail["title"] == "What is TCP?"
    assert len(client.get("/chats", headers=auth).json()) == 1


def test_llm_failure_returns_502_and_saves_nothing(client, auth, upload, llm):
    doc = upload(["Text about operating systems."]).json()
    chat = _chat(client, auth, [doc["id"]])
    llm.fail = True
    r = client.post(f"/chats/{chat['id']}/ask", json={"question": "What is an OS?"}, headers=auth)
    assert r.status_code == 502
    assert client.get(f"/chats/{chat['id']}", headers=auth).json()["messages"] == []


def test_cannot_use_another_users_document_or_chat(client, auth, upload):
    doc = upload(["Private text."]).json()
    other = {"email": "other@example.com", "password": "password123"}
    client.post("/auth/register", json=other)
    token = client.post("/auth/login", json=other).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.post("/chats", json={"document_ids": [doc["id"]]}, headers=headers).status_code == 404
    chat = _chat(client, auth, [doc["id"]])
    assert client.get(f"/chats/{chat['id']}", headers=headers).status_code == 404


def test_chat_requires_at_least_one_document(client, auth):
    assert client.post("/chats", json={"document_ids": []}, headers=auth).status_code == 422
