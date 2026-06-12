import pytest
from session import SessionStore


def test_create_new_session():
    store = SessionStore()
    session = store.get_or_create("abc", "max")
    assert session["session_id"] == "abc"
    assert session["character_id"] == "max"
    assert session["conviction_score"] == 50
    assert session["history"] == []


def test_same_session_id_returns_same_session():
    store = SessionStore()
    s1 = store.get_or_create("abc", "max")
    s2 = store.get_or_create("abc", "max")
    assert s1 is s2


def test_update_conviction_adds_delta():
    store = SessionStore()
    store.get_or_create("abc", "max")
    new_score = store.update_conviction("abc", 10)
    assert new_score == 60


def test_conviction_can_go_below_zero():
    store = SessionStore()
    store.get_or_create("abc", "max")
    new_score = store.update_conviction("abc", -60)
    assert new_score == -10


def test_conviction_can_reach_100():
    store = SessionStore()
    store.get_or_create("abc", "max")
    new_score = store.update_conviction("abc", 60)
    assert new_score == 110


def test_add_message_appends_to_history():
    store = SessionStore()
    store.get_or_create("abc", "max")
    store.add_message("abc", "user", "Hallo!")
    session = store.get_or_create("abc", "max")
    assert session["history"] == [{"role": "user", "content": "Hallo!"}]


def test_add_multiple_messages():
    store = SessionStore()
    store.get_or_create("abc", "max")
    store.add_message("abc", "user", "Hi")
    store.add_message("abc", "assistant", "Hallo!")
    session = store.get_or_create("abc", "max")
    assert len(session["history"]) == 2
    assert session["history"][1]["role"] == "assistant"
