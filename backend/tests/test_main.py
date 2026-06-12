import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from main import app

client = TestClient(app)


def test_get_characters_returns_list():
    response = client.get("/characters")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_get_characters_includes_max():
    response = client.get("/characters")
    ids = [c["id"] for c in response.json()]
    assert "max" in ids


def test_post_chat_returns_required_fields():
    with patch("main.llm.chat", return_value={
        "text": "Interessant!", "mood": "neutral", "conviction_delta": 3
    }):
        response = client.post("/chat", json={
            "session_id": "test-session-1",
            "character_id": "max",
            "message": "Hallo Max!"
        })
    assert response.status_code == 200
    data = response.json()
    assert "text" in data
    assert "mood" in data
    assert "conviction_score" in data
    assert "persuasion_strategy" in data
    assert "game_over" in data


def test_post_chat_game_over_none_at_start():
    with patch("main.llm.chat", return_value={
        "text": "Hm.", "mood": "neutral", "conviction_delta": 1
    }):
        response = client.post("/chat", json={
            "session_id": "test-session-2",
            "character_id": "max",
            "message": "Hi"
        })
    assert response.json()["game_over"] is None


def test_post_chat_game_won_when_score_reaches_100():
    with patch("main.llm.chat", return_value={
        "text": "Ja!", "mood": "begeistert", "conviction_delta": 100
    }):
        response = client.post("/chat", json={
            "session_id": "win-test",
            "character_id": "max",
            "message": "Du bist toll!"
        })
    assert response.json()["game_over"] == "won"


def test_post_chat_game_lost_when_score_below_zero():
    with patch("main.llm.chat", return_value={
        "text": "Geh weg.", "mood": "genervt", "conviction_delta": -100
    }):
        response = client.post("/chat", json={
            "session_id": "lose-test",
            "character_id": "max",
            "message": "Hey"
        })
    assert response.json()["game_over"] == "lost"


def test_post_chat_unknown_character_returns_404():
    response = client.post("/chat", json={
        "session_id": "any",
        "character_id": "nichtexistent",
        "message": "Hallo"
    })
    assert response.status_code == 404


def test_unknown_session_id_creates_new_session():
    with patch("main.llm.chat", return_value={
        "text": "Hi", "mood": "neutral", "conviction_delta": 0
    }):
        response = client.post("/chat", json={
            "session_id": "brand-new-session-xyz",
            "character_id": "max",
            "message": "Hallo"
        })
    assert response.status_code == 200
    assert response.json()["conviction_score"] == 50
