def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "SupportAI API"}


def test_password_question_is_resolved_and_stored(client):
    response = client.post("/api/chat", json={"message": "I forgot my password. How do I reset it?"})
    assert response.status_code == 200
    data = response.json()
    assert data["category"] == "account_access"
    assert data["status"] == "resolved"
    assert data["source"] == "account_access.md"

    conversations = client.get("/api/conversations").json()
    assert len(conversations) == 1
    assert conversations[0]["user_message"].startswith("I forgot")


def test_required_scenarios(client):
    cases = [
        ("Why was I charged twice this month?", "billing", "resolved"),
        ("The application is showing a blank screen.", "technical", "resolved"),
        ("Can you negotiate my enterprise contract price?", "out_of_scope", "escalated"),
        ("Tell me about quantum computing.", "out_of_scope", "escalated"),
    ]
    for message, category, status in cases:
        data = client.post("/api/chat", json={"message": message}).json()
        assert data["category"] == category
        assert data["status"] == status


def test_stats(client):
    client.post("/api/chat", json={"message": "How do I update my payment method?"})
    client.post("/api/chat", json={"message": "Tell me about quantum computing."})
    data = client.get("/api/stats").json()
    assert data["total"] == 2
    assert data["resolved"] == 1
    assert data["escalated"] == 1
    assert data["categories"]["billing"] == 1
    assert data["categories"]["out_of_scope"] == 1


def test_empty_message_rejected(client):
    assert client.post("/api/chat", json={"message": ""}).status_code == 422
