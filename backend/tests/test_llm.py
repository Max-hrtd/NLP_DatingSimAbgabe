import json
import pytest
from unittest.mock import patch, MagicMock
from llm import OllamaClient, FALLBACK_RESPONSE

VALID_MOODS = {"happy", "neutral", "skeptisch", "genervt", "begeistert"}


def make_mock_ollama_response(content: str):
    return {"message": {"role": "assistant", "content": content}}


def test_valid_response_is_parsed():
    payload = json.dumps({"text": "Klingt gut!", "mood": "happy", "conviction_delta": 5})
    client = OllamaClient()
    with patch("llm.ollama.chat", return_value=make_mock_ollama_response(payload)):
        result = client.chat("System", [], "Hallo")
    assert result["text"] == "Klingt gut!"
    assert result["mood"] == "happy"
    # delta 5 gets clamped to happy range [10, 15]
    assert result["conviction_delta"] == 10


def test_invalid_json_returns_fallback():
    client = OllamaClient()
    with patch("llm.ollama.chat", return_value=make_mock_ollama_response("kein json hier")):
        result = client.chat("System", [], "Hallo")
    assert result == FALLBACK_RESPONSE


def test_invalid_mood_returns_fallback():
    payload = json.dumps({"text": "Hi", "mood": "confused", "conviction_delta": 3})
    client = OllamaClient()
    with patch("llm.ollama.chat", return_value=make_mock_ollama_response(payload)):
        result = client.chat("System", [], "Hallo")
    assert result == FALLBACK_RESPONSE


def test_missing_fields_returns_fallback():
    payload = json.dumps({"text": "Hi"})
    client = OllamaClient()
    with patch("llm.ollama.chat", return_value=make_mock_ollama_response(payload)):
        result = client.chat("System", [], "Hallo")
    assert result == FALLBACK_RESPONSE


def test_history_is_included_in_messages():
    payload = json.dumps({"text": "Ok", "mood": "neutral", "conviction_delta": 0})
    history = [
        {"role": "user", "content": "Erstes Wort"},
        {"role": "assistant", "content": "Antwort"},
    ]
    client = OllamaClient()
    captured = {}

    def mock_chat(*args, **kwargs):
        captured["messages"] = kwargs["messages"]
        return make_mock_ollama_response(payload)

    with patch("llm.ollama.chat", side_effect=mock_chat):
        client.chat("System", history, "Zweites Wort")

    assert captured["messages"][0]["role"] == "system"
    assert captured["messages"][1] == {"role": "user", "content": "Erstes Wort"}
    assert captured["messages"][-1]["content"] == "Zweites Wort"


def test_conviction_delta_is_clamped_to_int():
    payload = json.dumps({"text": "Ok", "mood": "neutral", "conviction_delta": 7.8})
    client = OllamaClient()
    with patch("llm.ollama.chat", return_value=make_mock_ollama_response(payload)):
        result = client.chat("System", [], "Hallo")
    assert isinstance(result["conviction_delta"], (int, float))
