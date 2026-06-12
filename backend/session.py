from typing import Dict


class SessionStore:
    def __init__(self):
        self._sessions: Dict[str, dict] = {}

    def get_or_create(self, session_id: str, character_id: str) -> dict:
        if session_id not in self._sessions:
            self._sessions[session_id] = {
                "session_id": session_id,
                "character_id": character_id,
                "history": [],
                "conviction_score": 50,
            }
        return self._sessions[session_id]

    def update_conviction(self, session_id: str, delta: int) -> int:
        self._sessions[session_id]["conviction_score"] += delta
        return self._sessions[session_id]["conviction_score"]

    def add_message(self, session_id: str, role: str, content: str) -> None:
        self._sessions[session_id]["history"].append({"role": role, "content": content})
